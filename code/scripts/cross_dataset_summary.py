"""Generate cross-dataset comparison CSV, RQ5 rank correlation, CO2e conversion, and plot.

    python code/scripts/cross_dataset_summary.py
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

BANGLADESH_G_CO2_PER_KWH = 620.0  # IEA / Ember Bangladesh electricity grid emission factor
MJ_TO_KWH = 1.0 / 3.6e6
ORDER = ["B", "U50", "S20", "S40", "S60", "Q", "S20+Q", "S40+Q", "S60+Q"]


def main() -> None:
    root = Path("D:/NNFS_Lab_Proposal")
    c_path = root / "results" / "analysis_cifar10" / "summary.csv"
    x_path = root / "results" / "analysis_xray" / "summary.csv"
    c_df = pd.read_csv(c_path)
    x_df = pd.read_csv(x_path)

    merged = c_df.merge(x_df, on=["model", "variant"], suffixes=("_cifar10", "_xray"))
    merged["co2_g_per_1m_cifar10"] = merged["energy_mj_mean_cifar10"] * 1e6 * MJ_TO_KWH * BANGLADESH_G_CO2_PER_KWH
    merged["co2_g_per_1m_xray"] = merged["energy_mj_mean_xray"] * 1e6 * MJ_TO_KWH * BANGLADESH_G_CO2_PER_KWH

    cols = [
        "model", "variant",
        "n_seeds_cifar10", "acc_mean_cifar10", "acc_drop_pp_cifar10", "lat_ms_mean_cifar10",
        "energy_mj_mean_cifar10", "energy_mj_saving_pct_cifar10", "lat_ms_saving_pct_cifar10",
        "break_even_n_cifar10", "co2_g_per_1m_cifar10",
        "n_seeds_xray", "acc_mean_xray", "acc_drop_pp_xray", "macro_f1_mean_xray", "f1_drop_pp_xray",
        "lat_ms_mean_xray", "energy_mj_mean_xray", "energy_mj_saving_pct_xray",
        "lat_ms_saving_pct_xray", "break_even_n_xray", "co2_g_per_1m_xray",
    ]
    out_csv = root / "results" / "cross_dataset_comparison.csv"
    merged[cols].to_csv(out_csv, index=False)

    # RQ5: Spearman rank correlation of energy_mj_saving_pct across datasets per model
    rq5_rows = []
    for model, g in merged.groupby("model"):
        non_b = g[g["variant"] != "B"]
        rho, p_rho = stats.spearmanr(non_b["energy_mj_saving_pct_cifar10"], non_b["energy_mj_saving_pct_xray"])
        r_p, p_r = stats.pearsonr(non_b["energy_mj_saving_pct_cifar10"], non_b["energy_mj_saving_pct_xray"])
        rq5_rows.append({"model": model, "n": len(non_b), "spearman": rho, "p_spearman": p_rho, "pearson": r_p, "p_pearson": p_r})
    pd.DataFrame(rq5_rows).to_csv(root / "results" / "cross_dataset_rq5_corr.csv", index=False)
    print("RQ5 cross-dataset correlations:")
    print(pd.DataFrame(rq5_rows).round(4).to_string(index=False))

    # Plot: CIFAR-10 vs Chest X-Ray net energy saving (%) across variants
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": "#CBD5E1",
        "axes.linewidth": 0.9,
        "grid.color": "#CBD5E1",
        "grid.linestyle": "--",
        "grid.linewidth": 0.6,
    })
    display_names = {"mobilenetv2": "MobileNetV2 (Spearman ρ = 0.952)", "resnet18": "ResNet-18 (Spearman ρ = 1.000)"}
    models = ["resnet18", "mobilenetv2"]
    fig, axes = plt.subplots(1, len(models), figsize=(11.4, 4.3), sharey=True)
    variants = [v for v in ORDER if v != "B"]
    x = np.arange(len(variants))
    w = 0.36
    for ax, model in zip(axes, models):
        sub = merged[merged["model"] == model].set_index("variant").reindex(variants)
        b1 = ax.bar(x - w / 2, sub["energy_mj_saving_pct_cifar10"], width=w, label="CIFAR-10 (32×32)", color="#0284C7", alpha=0.92)
        b2 = ax.bar(x + w / 2, sub["energy_mj_saving_pct_xray"], width=w, label="Chest X-Ray (224×224)", color="#EA580C", alpha=0.92)
        ax.axhline(0, color="#334155", lw=0.8)
        for idx, var in enumerate(variants):
            if var in ("U50", "Q", "S60+Q"):
                y1 = sub.loc[var, "energy_mj_saving_pct_cifar10"]
                y2 = sub.loc[var, "energy_mj_saving_pct_xray"]
                ax.text(idx - w / 2, y1 + 1.6, f"{y1:.0f}%", ha="center", va="bottom", fontsize=7.2, fontweight="bold", color="#0369A1")
                ax.text(idx + w / 2, y2 + 1.6, f"{y2:.0f}%", ha="center", va="bottom", fontsize=7.2, fontweight="bold", color="#C2410C")
        ax.set_xticks(x)
        ax.set_xticklabels(variants, rotation=24, ha="right", fontsize=8.5)
        ax.set_title(display_names.get(model, model), fontsize=10.5, fontweight="bold", color="#0F172A", pad=8)
        ax.set_ylim(0, 100)
        ax.grid(axis="y", alpha=0.55)
    axes[0].set_ylabel("Net Energy Saving vs. FP32 Baseline (%)", fontsize=9.5, fontweight="bold", color="#1E293B")
    handles, leg_labels = axes[0].get_legend_handles_labels()
    fig.suptitle("Cross-Task Transfer (RQ5): Energy Savings on CIFAR-10 vs. Chest X-Ray",
                 fontsize=12, fontweight="bold", color="#0F172A", y=0.98)
    fig.legend(handles, leg_labels, loc="upper center", bbox_to_anchor=(0.5, 0.915),
               ncol=2, frameon=True, facecolor="white", edgecolor="#E2E8F0", fontsize=9)
    fig.tight_layout(rect=[0, 0, 1, 0.86])
    fig.savefig(root / "results" / "cross_dataset_energy_saving.png", dpi=300)
    fig.savefig(root / "results" / "cross_dataset_energy_saving.pdf")
    plt.close(fig)
    print(f"Wrote {out_csv} and cross_dataset_energy_saving.png")


if __name__ == "__main__":
    main()
