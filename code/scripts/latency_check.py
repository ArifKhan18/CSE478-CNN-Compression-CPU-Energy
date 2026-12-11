"""Quick latency diagnostic (no energy): median ms per image for every variant of one run folder,
under every quantized engine this PyTorch build offers.

    python code/scripts/latency_check.py runs/cifar10/mobilenetv2/seed42 [n_images] [threads]

Use it before a long measurement session to spot anomalies (e.g. an INT8 model that is slower
than its FP32 parent under one engine). Takes about a minute. Its output is a diagnostic, not a result.
"""
import sys
import time
from pathlib import Path

import numpy as np
import torch

ORDER = ["B", "U50", "S20", "S40", "S60", "Q", "S20+Q", "S40+Q", "S60+Q"]


def median_ms(net, x, n):
    with torch.inference_mode():
        for _ in range(30):
            net(x)
        t = np.empty(n)
        for i in range(n):
            t0 = time.perf_counter()
            net(x)
            t[i] = time.perf_counter() - t0
    return float(np.median(t) * 1e3)


def main():
    run = Path(sys.argv[1])
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 300
    torch.set_num_threads(int(sys.argv[3]) if len(sys.argv) > 3 else 4)
    size = 224 if "xray" in run.parts else 32
    x = torch.randn(1, 3, size, size)
    engines = [e for e in ("x86", "fbgemm", "onednn", "qnnpack") if e in torch.backends.quantized.supported_engines]
    print(f"torch {torch.__version__}  threads {torch.get_num_threads()}  engines {engines}  run {run}")
    print(f"{'variant':8}" + "".join(f"{e:>10}" for e in engines) + "   (median ms; FP32 rows do not depend on the engine)")
    for v in ORDER:
        row = f"{v:8}"
        for e in engines:
            torch.backends.quantized.engine = e
            try:
                net = torch.jit.load(str(run / f"{v}.pt"), map_location="cpu").eval()
                row += f"{median_ms(net, x, n):10.2f}"
            except Exception as err:
                row += f"{'ERR':>10}"
                print(f"   {v} under {e}: {repr(err)[:120]}")
        print(row)


if __name__ == "__main__":
    main()
