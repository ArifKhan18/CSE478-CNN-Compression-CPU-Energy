"""Kaggle runner (script kernel, GPU + Internet): stages 1+2 for the listed models and one seed.

The code comes from the private Kaggle dataset arifkhan118/gcb-code (a zip of code/).
To launch: copy this file to an empty folder as run.py, set DATASET / MODELS / SEED below, add a
kernel-metadata.json with enable_gpu, enable_internet and
  dataset_sources: ["arifkhan118/gcb-code"]                                            (cifar10)
  dataset_sources: ["arifkhan118/gcb-code", "paultimothymooney/chest-xray-pneumonia"]  (xray)
then run `kaggle kernels push -p <folder>`. Output: /kaggle/working/runs
(download with `kaggle kernels output <kernel> -p <dir>`).
"""
import glob, os, shutil, subprocess, sys, zipfile

DATASET, MODELS, SEED = "cifar10", ["resnet18", "mobilenetv2"], 42
W = "/kaggle/working"
hits = glob.glob("/kaggle/input/**/pyproject.toml", recursive=True)
if hits:
    shutil.copytree(os.path.dirname(hits[0]), f"{W}/code", dirs_exist_ok=True)
else:
    zips = [z for z in glob.glob("/kaggle/input/**/*.zip", recursive=True) if "gcb" in z.lower() or "code" in z.lower()]
    zipfile.ZipFile(zips[0]).extractall(f"{W}/code")
    inner = os.path.dirname(glob.glob(f"{W}/code/**/pyproject.toml", recursive=True)[0])
    if inner != f"{W}/code":
        shutil.copytree(inner, f"{W}/code", dirs_exist_ok=True)
pip = [sys.executable, "-m", "pip", "install", "-q"]
subprocess.run(pip + ["torch-pruning==1.6.1", "codecarbon==3.3.2", "fvcore", "thop"], check=True)
subprocess.run(pip + ["-e", f"{W}/code", "--no-deps"], check=True)
os.chdir(W)
os.makedirs("data", exist_ok=True)
if DATASET == "xray":  # link data/chest_xray -> the folder that holds train/ val/ test/
    cands = sorted((p for p in glob.glob("/kaggle/input/**/train/NORMAL", recursive=True) if "__MACOSX" not in p), key=len)
    src = os.path.dirname(os.path.dirname(cands[0]))
    print("chest x-ray source:", src, "| splits:", sorted(os.listdir(src)))
    if not os.path.exists("data/chest_xray"):
        os.symlink(src, "data/chest_xray")
subprocess.run(["nvidia-smi"])
rc = 0
for model in MODELS:
    rc |= subprocess.run([sys.executable, "-m", "gcb.pipeline", "--dataset", DATASET, "--model", model,
                          "--seed", str(SEED), "--out", f"{W}/runs"]).returncode
shutil.rmtree(f"{W}/data", ignore_errors=True)
shutil.rmtree(f"{W}/code", ignore_errors=True)
sys.exit(rc)
