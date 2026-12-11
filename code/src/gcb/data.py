"""Datasets held fully in memory as uint8 tensors, with batched (GPU-capable) augmentation.

Splits (fixed by cfg.data.split_seed, independent of the training seed):
  cifar10 : 45k train / 5k val (stratified) / official 10k test
  xray    : official train+val merged, re-split 90/10 by PATIENT (no patient in both), official 624 test
  fake    : random data for smoke tests only
The test split is never used for training, model selection or PTQ calibration.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F

CIFAR_MEAN, CIFAR_STD = (0.4914, 0.4822, 0.4465), (0.2470, 0.2435, 0.2616)
IMAGENET_MEAN, IMAGENET_STD = (0.485, 0.456, 0.406), (0.229, 0.224, 0.225)


@dataclass
class Data:
    name: str
    x_train: torch.Tensor  # uint8, N x C x H x W (C may be 1 for X-ray; expanded to 3 in prep)
    y_train: torch.Tensor
    x_val: torch.Tensor
    y_val: torch.Tensor
    x_test: torch.Tensor
    y_test: torch.Tensor
    mean: tuple
    std: tuple
    num_classes: int
    augment: str  # "cifar" | "xray" | "none"

    def prep(self, x: torch.Tensor, train: bool = False) -> torch.Tensor:
        """uint8 batch -> normalised float batch (3 channels), with augmentation if train."""
        x = x.float().div_(255.0)
        if x.size(1) == 1:
            x = x.expand(-1, 3, -1, -1)
        if train and self.augment == "cifar":
            x = _crop_flip(x, pad=4)
        elif train and self.augment == "xray":
            x = _small_affine(x, max_deg=10.0, max_shift=0.05)
        mean = torch.tensor(self.mean, device=x.device).view(1, 3, 1, 1)
        std = torch.tensor(self.std, device=x.device).view(1, 3, 1, 1)
        return (x - mean) / std

    def class_weights(self) -> torch.Tensor:
        """w_c = N / (K * N_c); all ones for balanced data."""
        counts = torch.bincount(self.y_train, minlength=self.num_classes).float()
        return counts.sum() / (self.num_classes * counts)

    def calibration(self, n: int) -> torch.Tensor:
        """First n images of a fixed permutation of the TRAIN split (prepared, no augmentation)."""
        g = torch.Generator().manual_seed(0)
        idx = torch.randperm(len(self.x_train), generator=g)[:n]
        return self.prep(self.x_train[idx])


def _crop_flip(x: torch.Tensor, pad: int) -> torch.Tensor:
    """Per-sample RandomCrop(H, padding=pad) + horizontal flip, vectorised."""
    n, _, h, w = x.shape
    xp = F.pad(x, (pad, pad, pad, pad))
    dev = x.device
    i = torch.randint(0, 2 * pad + 1, (n,), device=dev)
    j = torch.randint(0, 2 * pad + 1, (n,), device=dev)
    rows = (i[:, None] + torch.arange(h, device=dev))[:, :, None].expand(n, h, w)
    cols = (j[:, None] + torch.arange(w, device=dev))[:, None, :].expand(n, h, w)
    out = xp[torch.arange(n, device=dev)[:, None, None], :, rows, cols].permute(0, 3, 1, 2)
    flip = torch.rand(n, device=dev) < 0.5
    out[flip] = out[flip].flip(-1)
    return out.contiguous()


def _small_affine(x: torch.Tensor, max_deg: float, max_shift: float) -> torch.Tensor:
    """Small random rotation + translation. No horizontal flip: laterality matters in chest X-rays."""
    n, dev = x.size(0), x.device
    ang = (torch.rand(n, device=dev) * 2 - 1) * math.radians(max_deg)
    theta = torch.zeros(n, 2, 3, device=dev)
    theta[:, 0, 0], theta[:, 0, 1] = ang.cos(), -ang.sin()
    theta[:, 1, 0], theta[:, 1, 1] = ang.sin(), ang.cos()
    theta[:, :, 2] = (torch.rand(n, 2, device=dev) * 2 - 1) * 2 * max_shift
    grid = F.affine_grid(theta, list(x.shape), align_corners=False)
    return F.grid_sample(x, grid, padding_mode="border", align_corners=False)


def _stratified_split(y: np.ndarray, val_fraction: float, seed: int):
    rng = np.random.default_rng(seed)
    val = []
    for c in np.unique(y):
        idx = rng.permutation(np.flatnonzero(y == c))
        val.extend(idx[: int(round(len(idx) * val_fraction))])
    val = np.sort(np.array(val))
    train = np.setdiff1d(np.arange(len(y)), val)
    return train, val


def load_cifar10(cfg: dict) -> Data:
    from torchvision.datasets import CIFAR10

    root = cfg["data"]["root"]
    tr, te = CIFAR10(root, train=True, download=True), CIFAR10(root, train=False, download=True)
    x = torch.from_numpy(tr.data).permute(0, 3, 1, 2).contiguous()
    y = np.array(tr.targets)
    i_tr, i_va = _stratified_split(y, cfg["data"]["val_fraction"], cfg["data"]["split_seed"])
    y = torch.from_numpy(y)
    return Data(
        "cifar10", x[i_tr], y[i_tr], x[i_va], y[i_va],
        torch.from_numpy(te.data).permute(0, 3, 1, 2).contiguous(), torch.tensor(te.targets),
        CIFAR_MEAN, CIFAR_STD, 10, "cifar",
    )


def xray_patient_id(filename: str, label: int) -> str:
    """Patient key for the Kermany chest X-ray files.

    PNEUMONIA: 'person1_bacteria_1.jpeg' -> 'p_person1'
    NORMAL   : 'IM-0115-0001.jpeg', 'NORMAL2-IM-0927-0001.jpeg' -> 'n_IM-0115', 'n_NORMAL2-IM-0927'
    """
    stem = Path(filename).stem
    if label == 1:
        return "p_" + stem.split("_")[0]
    return "n_" + re.sub(r"-\d+$", "", stem)


def load_xray(cfg: dict) -> Data:
    """Expects <root>/chest_xray/{train,val,test}/{NORMAL,PNEUMONIA}/*.jpeg (Kaggle layout).

    Resized grayscale tensors are cached in <root>/xray_<size>.pt.
    """
    from PIL import Image

    root, size = Path(cfg["data"]["root"]), int(cfg["data"]["xray_size"])
    cache = root / f"xray_{size}.pt"
    if cache.exists():
        blob = torch.load(cache, weights_only=False)
    else:
        base = root / "chest_xray"
        if not base.exists():
            raise FileNotFoundError(f"{base} not found - download 'paultimothymooney/chest-xray-pneumonia'")
        blob = {}
        for part in ("trainval", "test"):
            xs, ys, pids = [], [], []
            for split in (("train", "val") if part == "trainval" else ("test",)):
                for label, cls in enumerate(("NORMAL", "PNEUMONIA")):
                    files = [
                        f for f in sorted((base / split / cls).iterdir())
                        if f.is_file() and f.suffix.lower() in (".jpeg", ".jpg", ".png")
                    ]
                    for f in files:
                        img = Image.open(f).convert("L").resize((size, size), Image.BILINEAR)
                        xs.append(torch.from_numpy(np.array(img, dtype=np.uint8))[None])
                        ys.append(label)
                        pids.append(xray_patient_id(f.name, label))
            blob[part] = {"x": torch.stack(xs), "y": torch.tensor(ys), "pid": pids}
        torch.save(blob, cache)

    tv = blob["trainval"]
    # patient-grouped, class-stratified split: every image of a patient goes to the same side
    patients = sorted(set(tv["pid"]))
    p_label = np.array([int(p.startswith("p_")) for p in patients])
    _, p_val = _stratified_split(p_label, cfg["data"]["val_fraction"], cfg["data"]["split_seed"])
    val_patients = {patients[i] for i in p_val}
    is_val = torch.tensor([p in val_patients for p in tv["pid"]])
    te = blob["test"]
    cnt = lambda y: f"normal {int((y == 0).sum())}, pneumonia {int((y == 1).sum())}"
    print(f"[xray] patients: {len(patients)} total, {len(val_patients)} in validation "
          f"({int(p_label[p_val].sum())} pneumonia) | train images: {cnt(tv['y'][~is_val])} | "
          f"val images: {cnt(tv['y'][is_val])} | test images: {cnt(te['y'])} | "
          f"patients in both train and val: {len({p for p, v in zip(tv['pid'], is_val.tolist()) if v} & {p for p, v in zip(tv['pid'], is_val.tolist()) if not v})}")
    return Data(
        "xray", tv["x"][~is_val], tv["y"][~is_val], tv["x"][is_val], tv["y"][is_val],
        te["x"], te["y"], IMAGENET_MEAN, IMAGENET_STD, 2, "xray",
    )


def load_fake(cfg: dict) -> Data:
    """Random 10-class 32x32 data with a learnable signal; for smoke tests only."""
    g = torch.Generator().manual_seed(0)

    def make(n):
        y = torch.randint(0, 10, (n,), generator=g)
        x = torch.randint(0, 160, (n, 3, 32, 32), generator=g)
        x[torch.arange(n), :, y, :] += 90  # one bright row encodes the class
        return x.to(torch.uint8), y

    (xt, yt), (xv, yv), (xs, ys) = make(512), make(128), make(128)
    return Data("fake", xt, yt, xv, yv, xs, ys, CIFAR_MEAN, CIFAR_STD, 10, "cifar")


def load(name: str, cfg: dict) -> Data:
    return {"cifar10": load_cifar10, "xray": load_xray, "fake": load_fake}[name](cfg)
