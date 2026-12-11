"""Stage a Kaggle kernel folder from code/kaggle/run_template.py.
usage (from the repository root): python code/kaggle/make_kernel.py <out_dir> <dataset> <seed>"""
import json
import sys
from pathlib import Path

out, dataset, seed = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3])
out.mkdir(parents=True, exist_ok=True)
src = Path("code/kaggle/run_template.py").read_text(encoding="utf-8")
line = 'DATASET, MODELS, SEED = "cifar10", ["resnet18", "mobilenetv2"], 42'
assert line in src
(out / "run.py").write_text(src.replace(line, f'DATASET, MODELS, SEED = "{dataset}", ["resnet18", "mobilenetv2"], {seed}'), encoding="utf-8")
name = f"gcb-{dataset}-both-s{seed}"
sources = ["arifkhan118/gcb-code"] + (["paultimothymooney/chest-xray-pneumonia"] if dataset == "xray" else [])
(out / "kernel-metadata.json").write_text(json.dumps({
    "id": f"arifkhan118/{name}", "title": name, "code_file": "run.py", "language": "python",
    "kernel_type": "script", "is_private": True, "enable_gpu": True, "enable_internet": True,
    "dataset_sources": sources, "competition_sources": [], "kernel_sources": []}), encoding="utf-8")
print(name)
