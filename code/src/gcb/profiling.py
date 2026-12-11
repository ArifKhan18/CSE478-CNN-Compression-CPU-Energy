"""Static (hardware-independent) complexity metrics and model serialisation."""
from __future__ import annotations

import gzip
import io
import warnings
from pathlib import Path

import torch
import torch.nn as nn


def count_params(model: nn.Module) -> dict:
    total = sum(p.numel() for p in model.parameters())
    nonzero = sum(int((p != 0).sum()) for p in model.parameters())
    return {"params": total, "params_nonzero": nonzero}


def count_macs(model: nn.Module, example: torch.Tensor) -> dict:
    """Multiply-accumulates of one forward pass (dense count: zeros are NOT skipped).

    fvcore is the primary counter, thop the cross-check. Both count one MAC per multiply-add, so
    FLOPs ~= 2 x MACs. Only valid for FP32 nn.Modules: for INT8 variants reuse the FP32 parent's
    MACs and scale by bit-width (see bitops).
    """
    import copy

    out = {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            from fvcore.nn import FlopCountAnalysis

            fa = FlopCountAnalysis(copy.deepcopy(model).eval(), example)
            fa.unsupported_ops_warnings(False)
            fa.uncalled_modules_warnings(False)
            out["macs_fvcore"] = int(fa.total())
        except Exception as e:
            out["macs_fvcore_error"] = repr(e)[:200]
        try:
            import thop

            macs, _ = thop.profile(copy.deepcopy(model).eval(), inputs=(example,), verbose=False)
            out["macs_thop"] = int(macs)
        except Exception as e:
            out["macs_thop_error"] = repr(e)[:200]
    out["macs"] = out.get("macs_fvcore", out.get("macs_thop"))
    return out


def bitops(macs: int | None, bits: int) -> int | None:
    """Uniform-precision BitOPs = MACs x b_w x b_a."""
    return None if macs is None else macs * bits * bits


def save_torchscript(model: nn.Module, example: torch.Tensor, path: Path) -> dict:
    """Trace + save; returns on-disk size and gzip-compressed size (the latter matters for sparse models)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    model = model.cpu().eval()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        with torch.no_grad():
            ts = torch.jit.trace(model, example.cpu(), check_trace=False)
        buf = io.BytesIO()
        torch.jit.save(ts, buf)
    raw = buf.getvalue()
    path.write_bytes(raw)
    return {"size_bytes": len(raw), "size_gzip_bytes": len(gzip.compress(raw, compresslevel=6))}
