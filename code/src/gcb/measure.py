"""Stage 3 - accuracy, latency and energy of every saved variant on THIS machine's CPU.

    python -m gcb.measure --runs runs --dataset cifar10 --out results/inference_cifar10.csv --meter rapl

Protocol (documents/04_methodology/v2, section 6.2): fixed thread count, batch size 1, images pre-loaded in RAM,
warm-up, N images per run, R repetitions per variant in a RANDOMISED global order with a cool-down
between runs, idle power measured at the start and subtracted. One CSV row per (variant, repetition);
the file is appended to, so an interrupted session can be resumed with the same command.
"""
from __future__ import annotations

import argparse
import csv
import random
import time
from pathlib import Path

import numpy as np
import torch

from .common import env_info, load_config, read_json
from .data import load
from .energy import best_meter, idle_power_watts
from .train import metrics

FIELDS = [
    "dataset", "model", "seed", "variant", "rep", "n_images", "threads",
    "acc", "macro_recall", "macro_f1", "sensitivity", "specificity", "auc",
    "lat_median_ms", "lat_mean_ms", "lat_p95_ms", "throughput_ips",
    "run_seconds", "energy_j", "idle_w", "net_energy_j", "energy_per_inf_mj", "net_energy_per_inf_mj",
    "energy_mode", "engine", "cpu", "torch", "time_utc",
]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs", default="runs")
    ap.add_argument("--dataset", required=True, choices=["cifar10", "xray", "fake"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--config", default=None)
    ap.add_argument("--meter", default="auto", choices=["auto", "rapl", "codecarbon", "none"])
    ap.add_argument("--engine", default="auto", choices=["auto", "x86", "onednn", "fbgemm", "qnnpack"],
                    help="quantized backend for INT8 models; auto = best available (see compress.pick_engine)")
    ap.add_argument("--require-hw", action="store_true",
                    help="abort before writing if hardware energy counter (rapl/windows_emi) is not active")
    a = ap.parse_args()
    cfg = load_config(a.config)
    mc = cfg["measure"]
    torch.set_num_threads(cfg["num_threads"])
    from .compress import pick_engine

    torch.backends.quantized.engine = pick_engine() if a.engine == "auto" else a.engine

    data = load(a.dataset, cfg)
    x_all = data.prep(data.x_test)  # normalised float32, in RAM
    base_n = mc["n_images"]  # minimum images per run; fast models get more (see min_run_seconds)

    # job list: every variant of every (model, seed), R repetitions each, globally shuffled
    jobs = []
    for man_path in sorted(Path(a.runs, a.dataset).glob("*/seed*/manifest.json")):
        man = read_json(man_path)
        for variant in man["variants"]:
            for rep in range(mc["repetitions"]):
                jobs.append((man["model"], man["seed"], variant, rep, man_path.parent / f"{variant}.pt"))
    random.Random(mc["order_seed"]).shuffle(jobs)

    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists():
        with out.open() as f:
            done = {(r["model"], int(r["seed"]), r["variant"], int(r["rep"])) for r in csv.DictReader(f)}
    jobs = [j for j in jobs if j[:4] not in done]
    if not jobs:
        print("nothing to do")
        return

    meter = best_meter(a.meter)
    if a.require_hw:
        meter.start()
        time.sleep(1.0)
        probe_mode = meter.stop()["mode"]
        if "rapl" not in probe_mode.lower() and "windows_emi" not in probe_mode.lower():
            raise RuntimeError(f"Hardware energy counter required (rapl/windows_emi), got {probe_mode}")
    env = env_info()
    print(f"[measure] meter={meter.mode} threads={cfg['num_threads']} engine={env['quantized_engine']} jobs={len(jobs)}")
    if not meter.mode.startswith("rapl"):
        print("[measure] NOTE: not using the Linux RAPL meter. The energy_mode column records what CodeCarbon "
              "used for the CPU; only hardware counters (rapl / windows_emi) are measurements - a TDP or "
              "constant-load estimate must not be reported as measured energy.")
    idle_w = idle_power_watts(meter, mc["idle_seconds"])
    print(f"[measure] idle power {idle_w:.2f} W")

    acc_cache: dict = {}
    new_file = not out.exists()
    with out.open("a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new_file:
            w.writeheader()
        for k, (model_name, seed, variant, rep, path) in enumerate(jobs):
            net = torch.jit.load(str(path), map_location="cpu").eval()
            with torch.inference_mode():
                key = (model_name, seed, variant)
                if key not in acc_cache:  # full test-set pass (untimed) -> predictive metrics
                    try:
                        logits = torch.cat([net(x_all[i : i + 128]) for i in range(0, len(x_all), 128)]).float()
                    except Exception:
                        logits = torch.cat([net(x_all[i : i + 1]) for i in range(len(x_all))]).float()
                    acc_cache[key] = metrics(logits, data.y_test)
                t_w = time.perf_counter()
                for i in range(mc["warmup"]):
                    net(x_all[i % len(x_all)][None])
                # every run must last at least min_run_seconds so that fast models are not judged on a
                # 15 s reading: N = max(n_images, min_run_seconds / warm-up latency), cycling the test set
                per_img = (time.perf_counter() - t_w) / max(mc["warmup"], 1)
                n_run = max(base_n, int(np.ceil(mc.get("min_run_seconds", 0) / max(per_img, 1e-9))))
                reps_idx = np.resize(np.arange(len(x_all)), n_run)
                lat = np.empty(len(reps_idx))
                meter.start()
                for n, i in enumerate(reps_idx):
                    t0 = time.perf_counter()
                    net(x_all[i : i + 1])
                    lat[n] = time.perf_counter() - t0
                e = meter.stop()
            n_img = len(reps_idx)
            net_j = e["joules"] - idle_w * e["seconds"]
            row = {
                "dataset": a.dataset, "model": model_name, "seed": seed, "variant": variant, "rep": rep,
                "n_images": n_img, "threads": cfg["num_threads"], **acc_cache[key],
                "lat_median_ms": float(np.median(lat) * 1e3), "lat_mean_ms": float(lat.mean() * 1e3),
                "lat_p95_ms": float(np.percentile(lat, 95) * 1e3), "throughput_ips": n_img / e["seconds"],
                "run_seconds": e["seconds"], "energy_j": e["joules"], "idle_w": idle_w, "net_energy_j": net_j,
                "energy_per_inf_mj": e["joules"] / n_img * 1e3, "net_energy_per_inf_mj": net_j / n_img * 1e3,
                "energy_mode": e["mode"], "engine": env["quantized_engine"], "cpu": env["cpu"],
                "torch": env["torch"], "time_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            }
            w.writerow({k2: row.get(k2, "") for k2 in FIELDS})
            f.flush()
            print(f"[{k + 1}/{len(jobs)}] {model_name} s{seed} {variant} rep{rep}: "
                  f"{row['lat_median_ms']:.2f} ms  {row['energy_per_inf_mj']:.1f} mJ/inf  acc {row['acc']:.2f}")
            del net
            time.sleep(mc["cooldown_seconds"])


if __name__ == "__main__":
    main()
