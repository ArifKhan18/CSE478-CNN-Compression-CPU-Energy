"""Stages 1+2 for one (dataset, model, seed): train the FP32 baseline, then build all 9 variants.

    python -m gcb.pipeline --dataset cifar10 --model resnet18 --seed 42 --out runs

Output: runs/<dataset>/<model>/seed<seed>/{B,Q,U50,S20,S40,S60,S20+Q,S40+Q,S60+Q}.pt  (TorchScript)
        runs/<dataset>/<model>/seed<seed>/manifest.json   (metrics + energy cost of every step)
Resumable: variants already in the manifest are skipped. Runs on GPU if available (training) -
PTQ always runs on CPU. Inference time/energy is NOT measured here; see gcb.measure.
"""
from __future__ import annotations

import argparse
import time
from pathlib import Path

import torch

from . import compress, profiling
from .common import device, env_info, load_config, read_json, set_seed, write_json
from .data import load
from .energy import NullMeter, best_meter
from .models import build
from .train import fit, metrics, predict


def run(dataset: str, model_name: str, seed: int, out: Path, cfg: dict, meter_kind: str = "codecarbon") -> dict:
    dev = device()
    torch.set_num_threads(cfg["num_threads"])
    data = load(dataset, cfg)
    small = data.x_train.shape[-1] <= 64
    tcfg, fcfg = cfg["train"][dataset], cfg["finetune"][dataset]
    run_dir = out / dataset / model_name / f"seed{seed}"
    man_path = run_dir / "manifest.json"
    man = read_json(man_path, {"dataset": dataset, "model": model_name, "seed": seed, "variants": {}})
    man["config"], man["env"] = cfg, env_info()
    example = data.prep(data.x_val[:1])
    calib = data.calibration(cfg["data"]["calib_images"][dataset])
    select_on = "macro_f1" if data.num_classes == 2 else "acc"
    try:
        meter = best_meter(meter_kind)
    except Exception:
        meter = NullMeter()

    def record(name: str, model, parent_macs, bits: int, energy: dict, val: dict, extra: dict | None = None):
        """Evaluate on the test split, export, and append to the manifest."""
        model = model.cpu().eval()
        test = metrics(predict(model, data, data.x_test, torch.device("cpu")), data.y_test)
        entry = {"val": val, "test": test, "bits": bits, "compress_energy": energy, **(extra or {})}
        entry.update(profiling.count_params(model))
        if parent_macs is None:  # FP32 model: count directly
            entry.update(profiling.count_macs(model, example))
        else:  # INT8 model: same graph as its FP32 parent
            entry["macs"] = parent_macs
        entry["bitops"] = profiling.bitops(entry.get("macs"), bits)
        entry.update(profiling.save_torchscript(model, example, run_dir / f"{name}.pt"))
        man["variants"][name] = entry
        write_json(man_path, man)
        print(f"[{dataset}/{model_name}/s{seed}] {name}: test acc {test['acc']:.2f}  "
              f"params {entry['params']/1e6:.2f}M  macs {(entry.get('macs') or 0)/1e6:.1f}M  "
              f"size {entry['size_bytes']/1e6:.2f}MB  E_comp {energy.get('joules', float('nan')):.0f}J")

    def measured(fn):
        """Run fn under the energy meter; a meter failure must never kill a long training run."""
        import time as _t

        t0, started = _t.perf_counter(), True
        try:
            meter.start()
        except Exception as e:
            print(f"[energy] meter.start failed: {e!r}")
            started = False
        result = fn()
        energy = {"joules": float("nan"), "seconds": _t.perf_counter() - t0, "mode": "meter_error"}
        if started:
            try:
                energy = meter.stop()
            except Exception as e:
                print(f"[energy] meter.stop failed: {e!r}")
        energy["wall_seconds"] = _t.perf_counter() - t0
        return result, energy

    def train_fp32(model, epochs, lr, hook=None):
        return fit(model, data, dev, epochs=epochs, lr=lr, batch_size=tcfg["batch_size"],
                   weight_decay=tcfg["weight_decay"], momentum=cfg["train"]["momentum"],
                   amp=cfg["train"]["amp"], select_on=select_on, step_hook=hook)

    # ---- Stage 1: baseline B (the FP32 weights are also kept as a state_dict for the later steps)
    base_sd = run_dir / "B_state.pth"
    base = build(model_name, data.num_classes, small, pretrained=tcfg["pretrained"])
    if "B" in man["variants"] and base_sd.exists():
        base.load_state_dict(torch.load(base_sd))
    else:
        set_seed(seed)
        base = build(model_name, data.num_classes, small, pretrained=tcfg["pretrained"])
        (base, val), e = measured(lambda: train_fp32(base, tcfg["epochs"], tcfg["lr"]))
        run_dir.mkdir(parents=True, exist_ok=True)
        torch.save(base.state_dict(), base_sd)
        record("B", base, None, 32, e, val)
    base = base.cpu().eval()
    base_macs = man["variants"]["B"].get("macs")

    def val_of(m):
        return metrics(predict(m, data, data.x_val, torch.device("cpu")), data.y_val)

    # ---- 2A: Q = static INT8 PTQ of the baseline
    if "Q" not in man["variants"]:
        q, e = measured(lambda: compress.static_ptq(base, calib))
        record("Q", q, base_macs, 8, e, val_of(q), {"engine": compress.pick_engine()})

    # ---- 2B-i: U50 = gradual unstructured magnitude pruning (base-paper replication)
    ucfg = cfg["compress"]["unstructured"]
    tag = f"U{int(round(ucfg['sparsity'] * 100))}"
    if tag not in man["variants"]:
        set_seed(seed)
        import copy

        m = copy.deepcopy(base)
        hook = compress.GradualMagnitudePruner(m, ucfg["sparsity"], ucfg["ramp_fraction"], ucfg["every_steps"])
        (m, val), e = measured(lambda: train_fp32(m, fcfg["epochs"], fcfg["lr"], hook))
        hook(0, 1)  # re-apply final masks to the returned weights
        record(tag, m, None, 32, e, val, {"sparsity": compress.sparsity_of(m)})

    # ---- 2B-ii and 2C: S<p> = structured pruning + fine-tune;  S<p>+Q = then INT8 PTQ
    for ratio in cfg["compress"]["structured_ratios"]:
        s_tag = f"S{int(round(ratio * 100))}"
        s_sd = run_dir / f"{s_tag}_model.pth"
        if s_tag not in man["variants"] or not s_sd.exists():
            set_seed(seed)

            def make():
                pruned = compress.structured_prune(base, example, ratio)
                return train_fp32(pruned, fcfg["epochs"], fcfg["lr"])

            (m, val), e = measured(make)
            torch.save(m.cpu(), s_sd)  # whole module: its architecture differs from build()
            record(s_tag, m, None, 32, e, val, {"prune_ratio": ratio})
        if f"{s_tag}+Q" not in man["variants"]:
            m = torch.load(s_sd, weights_only=False).cpu().eval()
            q, e = measured(lambda: compress.static_ptq(m, calib))
            record(f"{s_tag}+Q", q, man["variants"][s_tag].get("macs"), 8, e, val_of(q),
                   {"prune_ratio": ratio, "engine": compress.pick_engine()})

    man["finished_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    write_json(man_path, man)
    return man


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dataset", required=True, choices=["cifar10", "xray", "fake"])
    ap.add_argument("--model", required=True, choices=["resnet18", "mobilenetv2"])
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--out", default="runs")
    ap.add_argument("--config", default=None, help="YAML merged over configs/default.yaml")
    ap.add_argument("--meter", default="codecarbon", choices=["auto", "rapl", "codecarbon", "none"])
    a = ap.parse_args()
    run(a.dataset, a.model, a.seed, Path(a.out), load_config(a.config), a.meter)


if __name__ == "__main__":
    main()
