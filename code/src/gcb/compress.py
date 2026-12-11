"""Stage 2 - the three compression operators.

  unstructured_prune : gradual layer-wise magnitude pruning to a target sparsity (Zhu & Gupta 2017).
                       Weights are ZEROED, tensor shapes are unchanged (the base paper's technique).
  structured_prune   : L1-norm filter pruning with PHYSICAL channel removal (Li et al. 2017 criterion,
                       DepGraph dependency handling by Torch-Pruning).
  static_ptq         : static INT8 post-training quantization of weights AND activations (FX graph mode).
"""
from __future__ import annotations

import copy
import warnings

import torch
import torch.nn as nn

from .models import classifier_layer


# --------------------------------------------------------------------------- unstructured (U50)
class GradualMagnitudePruner:
    """s_t = s_f * (1 - (1 - t/T_ramp)^3), applied layer-wise to Conv2d/Linear weights every `every` steps."""

    def __init__(self, model: nn.Module, sparsity: float, ramp_fraction: float, every: int):
        self.layers = [m for m in model.modules() if isinstance(m, (nn.Conv2d, nn.Linear))]
        self.masks = [torch.ones_like(m.weight, dtype=torch.bool) for m in self.layers]
        self.sf, self.ramp, self.every = sparsity, ramp_fraction, every

    def target(self, step: int, total: int) -> float:
        frac = min(1.0, step / max(1.0, self.ramp * total))
        return self.sf * (1.0 - (1.0 - frac) ** 3)

    @torch.no_grad()
    def __call__(self, step: int, total: int) -> None:
        ramp_end = int(self.ramp * total)
        if step % self.every == 0 and step <= ramp_end or step == ramp_end or step == total:
            s = self.sf if step >= ramp_end else self.target(step, total)
            for i, m in enumerate(self.layers):
                k = int(s * m.weight.numel())
                if k > 0:
                    thresh = m.weight.abs().flatten().kthvalue(k).values
                    self.masks[i] = m.weight.abs() > thresh
        for m, mask in zip(self.layers, self.masks):  # keep pruned weights at exactly zero
            m.weight.mul_(mask.to(m.weight.device))


def sparsity_of(model: nn.Module) -> float:
    """Fraction of exactly-zero weights over Conv2d/Linear layers."""
    z = n = 0
    for m in model.modules():
        if isinstance(m, (nn.Conv2d, nn.Linear)):
            z += int((m.weight == 0).sum())
            n += m.weight.numel()
    return z / max(n, 1)


# --------------------------------------------------------------------------- structured (S20/40/60)
def structured_prune(model: nn.Module, example: torch.Tensor, ratio: float) -> nn.Module:
    """Remove `ratio` of the filters of every prunable layer (uniform, local ranking by L1 norm)."""
    import torch_pruning as tp

    model = copy.deepcopy(model).cpu().eval()
    pruner = tp.pruner.MagnitudePruner(
        model,
        example.cpu(),
        importance=tp.importance.MagnitudeImportance(p=1),
        pruning_ratio=ratio,
        global_pruning=False,
        ignored_layers=[classifier_layer(model)],
    )
    pruner.step()
    return model


# --------------------------------------------------------------------------- INT8 PTQ (Q)
def pick_engine() -> str:
    """Best available quantized backend on this machine (x86 on Linux/Intel; onednn on some Windows builds)."""
    for e in ("x86", "fbgemm", "onednn", "qnnpack"):
        if e in torch.backends.quantized.supported_engines:
            return e
    raise RuntimeError("no quantized engine available in this PyTorch build")


def static_ptq(model: nn.Module, calib: torch.Tensor, batch: int = 32) -> nn.Module:
    """FP32 -> INT8 (weights per-channel, activations per-tensor, histogram observers). CPU only.

    Conv-BN(-ReLU) fusion is done by prepare_fx. No gradient step is taken (post-training).
    """
    from torch.ao.quantization import get_default_qconfig_mapping
    from torch.ao.quantization.quantize_fx import convert_fx, prepare_fx

    engine = pick_engine()
    torch.backends.quantized.engine = engine
    model = copy.deepcopy(model).cpu().eval()
    calib = calib.cpu()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        prepared = prepare_fx(model, get_default_qconfig_mapping(engine), example_inputs=(calib[:1],))
        with torch.no_grad():
            for i in range(0, len(calib), batch):
                prepared(calib[i : i + batch])
        return convert_fx(prepared)
