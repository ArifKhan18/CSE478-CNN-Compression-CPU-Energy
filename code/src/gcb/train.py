"""Training / fine-tuning loop and evaluation metrics."""
from __future__ import annotations

import copy
import math
from typing import Callable

import numpy as np
import torch
import torch.nn as nn

from .data import Data


@torch.no_grad()
def predict(model: nn.Module, data: Data, x: torch.Tensor, dev: torch.device, bs: int = 256) -> torch.Tensor:
    """Logits (on CPU) for a uint8 image tensor."""
    model.eval()
    out = []
    for i in range(0, len(x), bs):
        out.append(model(data.prep(x[i : i + bs].to(dev))).float().cpu())
    return torch.cat(out)


def metrics(logits: torch.Tensor, y: torch.Tensor) -> dict:
    """Accuracy, macro recall, macro F1; plus sensitivity/specificity/AUC for binary tasks (class 1 = positive)."""
    from sklearn.metrics import f1_score, recall_score, roc_auc_score

    pred, yt = logits.argmax(1).numpy(), y.numpy()
    m = {
        "acc": float((pred == yt).mean() * 100),
        "macro_recall": float(recall_score(yt, pred, average="macro", zero_division=0) * 100),
        "macro_f1": float(f1_score(yt, pred, average="macro", zero_division=0) * 100),
    }
    if logits.size(1) == 2:
        m["sensitivity"] = float(recall_score(yt, pred, pos_label=1, zero_division=0) * 100)
        m["specificity"] = float(recall_score(yt, pred, pos_label=0, zero_division=0) * 100)
        if len(np.unique(yt)) == 2:
            m["auc"] = float(roc_auc_score(yt, torch.softmax(logits, 1)[:, 1].numpy()))
    return m


def fit(
    model: nn.Module,
    data: Data,
    dev: torch.device,
    epochs: int,
    lr: float,
    batch_size: int,
    weight_decay: float,
    momentum: float = 0.9,
    amp: bool = True,
    select_on: str = "acc",
    step_hook: Callable[[int, int], None] | None = None,
    log: Callable[[str], None] = print,
) -> tuple[nn.Module, dict]:
    """SGD + cosine LR. Returns the weights with the best VALIDATION `select_on` and that validation record.

    step_hook(step, total_steps) runs after every optimizer step (used to apply pruning masks).
    If a step_hook is given, the LAST epoch is returned instead of the best one, because earlier
    epochs have a lower sparsity than the target.
    """
    model.to(dev)
    opt = torch.optim.SGD(model.parameters(), lr=lr, momentum=momentum, weight_decay=weight_decay, nesterov=True)
    steps_per_epoch = math.ceil(len(data.x_train) / batch_size)
    total = epochs * steps_per_epoch
    sched = torch.optim.lr_scheduler.OneCycleLR(  # pure cosine decay from lr (no warm-up phase)
        opt, max_lr=lr, total_steps=total, pct_start=1e-8, anneal_strategy="cos", div_factor=1.0, final_div_factor=1e3,
    )
    loss_fn = nn.CrossEntropyLoss(weight=data.class_weights().to(dev))
    use_amp = amp and dev.type == "cuda"
    scaler = torch.amp.GradScaler(enabled=use_amp)
    best, best_state, step = None, None, 0
    for ep in range(epochs):
        model.train()
        perm = torch.randperm(len(data.x_train))
        run_loss = 0.0
        for b in range(steps_per_epoch):
            idx = perm[b * batch_size : (b + 1) * batch_size]
            if len(idx) < 2:  # BatchNorm cannot train on a single sample
                continue
            x = data.prep(data.x_train[idx].to(dev), train=True)
            y = data.y_train[idx].to(dev)
            with torch.autocast(dev.type, enabled=use_amp):
                loss = loss_fn(model(x), y)
            opt.zero_grad(set_to_none=True)
            scaler.scale(loss).backward()
            scaler.step(opt)
            scaler.update()
            sched.step()
            step += 1
            if step_hook:
                step_hook(step, total)
            run_loss += loss.item()
        val = metrics(predict(model, data, data.x_val, dev), data.y_val)
        val["epoch"], val["train_loss"] = ep + 1, run_loss / steps_per_epoch
        log(f"  epoch {ep + 1:3d}/{epochs}  loss {val['train_loss']:.4f}  val_acc {val['acc']:.2f}  val_f1 {val['macro_f1']:.2f}")
        if step_hook or best is None or val[select_on] > best[select_on]:
            best, best_state = val, copy.deepcopy(model.state_dict())
    if best_state is not None:
        model.load_state_dict(best_state)
    return model, best or {}
