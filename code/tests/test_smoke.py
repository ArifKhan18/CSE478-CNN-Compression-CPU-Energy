"""Fast correctness checks (CPU, random data). Run:  pytest -q"""
import math

import torch

from gcb import compress, profiling
from gcb.common import load_config
from gcb.data import _crop_flip, load_fake, xray_patient_id
from gcb.models import build
from gcb.analyze import holm, pareto


def _example():
    return torch.randn(1, 3, 32, 32)


def test_model_sizes_match_literature():
    r = profiling.count_params(build("resnet18", 10, small_input=True))["params"]
    m = profiling.count_params(build("mobilenetv2", 10, small_input=True))["params"]
    assert abs(r - 11.17e6) < 0.02e6      # ResNet-18 (CIFAR stem): 11.17 M
    assert abs(m - 2.24e6) < 0.02e6       # MobileNetV2, 10 classes: 2.24 M


def test_resnet18_macs():
    macs = profiling.count_macs(build("resnet18", 10, True), _example())
    assert abs(macs["macs"] - 0.556e9) < 0.01e9
    if "macs_thop" in macs and "macs_fvcore" in macs:
        assert abs(macs["macs_thop"] - macs["macs_fvcore"]) / macs["macs_fvcore"] < 0.02


def test_structured_pruning_physically_shrinks_both_models():
    for name in ("resnet18", "mobilenetv2"):
        base = build(name, 10, True)
        pruned = compress.structured_prune(base, _example(), 0.4)
        assert pruned(_example()).shape == (1, 10)
        p0, p1 = (profiling.count_params(m)["params"] for m in (base, pruned))
        m0, m1 = (profiling.count_macs(m, _example())["macs"] for m in (base, pruned))
        assert p1 < 0.75 * p0 and m1 < 0.75 * m0, (name, p1 / p0, m1 / m0)


def test_unstructured_pruner_reaches_target_and_keeps_shape():
    model = build("resnet18", 10, True)
    pruner = compress.GradualMagnitudePruner(model, sparsity=0.5, ramp_fraction=0.667, every=1)
    assert pruner.target(0, 100) == 0 and math.isclose(pruner.target(67, 100), 0.5, abs_tol=1e-3)
    for step in range(1, 11):
        pruner(step, 10)
    assert abs(compress.sparsity_of(model) - 0.5) < 0.01
    assert profiling.count_params(model)["params"] == profiling.count_params(build("resnet18", 10, True))["params"]


def test_static_ptq_runs_and_shrinks_file(tmp_path):
    for name in ("resnet18", "mobilenetv2"):
        model = build(name, 10, True).eval()
        q = compress.static_ptq(model, torch.randn(16, 3, 32, 32))
        assert q(_example()).shape == (1, 10)
        s32 = profiling.save_torchscript(model, _example(), tmp_path / "a.pt")["size_bytes"]
        s8 = profiling.save_torchscript(q, _example(), tmp_path / "b.pt")["size_bytes"]
        assert s8 < 0.35 * s32, (name, s8 / s32)
        assert torch.jit.load(str(tmp_path / "b.pt"))(_example()).shape == (1, 10)


def test_augmentation_and_split_helpers():
    x = torch.rand(8, 3, 32, 32)
    assert _crop_flip(x, 4).shape == x.shape
    d = load_fake(load_config(None))
    assert d.prep(d.x_train[:4], train=True).shape == (4, 3, 32, 32)
    assert xray_patient_id("person12_bacteria_3.jpeg", 1) == "p_person12"
    assert xray_patient_id("NORMAL2-IM-0927-0001.jpeg", 0) == "n_NORMAL2-IM-0927"
    assert xray_patient_id("IM-0115-0001.jpeg", 0) == "n_IM-0115"


def test_stats_helpers():
    import numpy as np
    import pandas as pd

    assert np.allclose(holm(np.array([0.01, 0.04, 0.03])), [0.03, 0.06, 0.06])
    df = pd.DataFrame({"c": [1, 2, 3], "g": [1, 3, 2]})
    assert pareto(df, "c", "g").tolist() == [True, True, False]
