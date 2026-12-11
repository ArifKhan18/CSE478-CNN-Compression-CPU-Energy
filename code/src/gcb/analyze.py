"""Stage 4 - statistics, proxy-validity analysis, break-even points, Pareto fronts, Recipe Card.

    python -m gcb.analyze --runs runs --inference results/inference_cifar10.csv --out results/analysis_cifar10

Writes (CSV + Markdown + PNG) into --out:
  summary.csv        one row per (model, variant): mean / std / 95% CI over seeds, relative savings,
                     Welch t-test vs. baseline with Holm correction, break-even N*
  proxy.csv          Spearman / Pearson correlation of each cheap proxy with measured energy (RQ3)
  recipe_card.md     for each accuracy budget, the lowest-energy variant that respects it
  *.png              accuracy-energy Pareto plot, proxy scatter plot
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from .common import read_json

BUDGETS_PP = (0.5, 1.0, 2.0, 5.0)


def load_static(runs: Path, dataset: str) -> pd.DataFrame:
    rows = []
    for mp in sorted((runs / dataset).glob("*/seed*/manifest.json")):
        man = read_json(mp)
        for name, v in man["variants"].items():
            compress_j = v["compress_energy"].get("joules", np.nan)
            if v.get("bits") == 8:  # quantized modules expose no nn.Parameters: use the FP32 parent's count
                parent = man["variants"]["B" if name == "Q" else name[: -len("+Q")]]
                v = {**v, "params": parent["params"], "params_nonzero": parent["params_nonzero"]}
                if name != "Q" and name.endswith("+Q"):
                    compress_j = parent["compress_energy"].get("joules", np.nan) + compress_j
            rows.append({
                "model": man["model"], "seed": man["seed"], "variant": name,
                "params": v["params"], "params_nonzero": v["params_nonzero"], "macs": v.get("macs"),
                "bitops": v.get("bitops"), "size_mb": v["size_bytes"] / 1e6,
                "size_gzip_mb": v["size_gzip_bytes"] / 1e6,
                "compress_j": compress_j,
                "compress_mode": v["compress_energy"].get("mode", ""),
            })
    return pd.DataFrame(rows)


def ci95(x: pd.Series) -> float:
    x = x.dropna()
    return float(stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 1 else np.nan


def holm(p: np.ndarray) -> np.ndarray:
    """Holm-Bonferroni adjusted p-values."""
    order = np.argsort(p)
    adj = np.empty_like(p)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, (len(p) - rank) * p[i])
        adj[i] = min(1.0, running)
    return adj


def pareto(df: pd.DataFrame, cost: str, gain: str) -> pd.Series:
    """True for rows not dominated (lower-or-equal cost AND higher-or-equal gain, one strictly)."""
    c, g = df[cost].to_numpy(), df[gain].to_numpy()
    keep = [not np.any((c <= c[i]) & (g >= g[i]) & ((c < c[i]) | (g > g[i]))) for i in range(len(df))]
    return pd.Series(keep, index=df.index)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs", default="runs")
    ap.add_argument("--inference", required=True, help="CSV written by gcb.measure")
    ap.add_argument("--out", required=True)
    ap.add_argument("--energy-col", default="net_energy_per_inf_mj")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    inf = pd.read_csv(a.inference)
    dataset = inf["dataset"].iloc[0]
    static = load_static(Path(a.runs), dataset)
    E = a.energy_col

    # one value per (model, seed, variant): average the repetitions first (they are not independent seeds)
    agg_spec = {
        "acc": ("acc", "first"),
        "macro_f1": ("macro_f1", "first"),
        "lat_ms": ("lat_median_ms", "mean"),
        "energy_mj": (E, "mean"),
        "energy_rep_std": (E, "std"),
        "energy_mode": ("energy_mode", "first"),
    }
    extra_med_cols = [c for c in ("sensitivity", "specificity", "auc") if c in inf.columns and inf[c].notna().any()]
    for c in extra_med_cols:
        agg_spec[c] = (c, "first")
    per_seed = (inf.groupby(["model", "seed", "variant"], as_index=False)
                .agg(**agg_spec)
                .merge(static, on=["model", "seed", "variant"], how="left"))
    per_seed.to_csv(out / "per_seed.csv", index=False)

    stat_cols = ("acc", "macro_f1", *extra_med_cols, "lat_ms", "energy_mj", "params", "macs", "bitops", "size_mb",
                 "size_gzip_mb", "compress_j")
    rows = []
    for model, g in per_seed.groupby("model"):
        base = g[g.variant == "B"].set_index("seed")
        pvals, idx0 = [], len(rows)
        for variant, v in g.groupby("variant"):
            v = v.set_index("seed")
            r = {"model": model, "variant": variant, "n_seeds": len(v)}
            for col in stat_cols:
                r[f"{col}_mean"], r[f"{col}_std"], r[f"{col}_ci95"] = v[col].mean(), v[col].std(ddof=1), ci95(v[col])
            r["acc_drop_pp"] = base["acc"].mean() - v["acc"].mean()
            r["f1_drop_pp"] = base["macro_f1"].mean() - v["macro_f1"].mean()
            for col in ("energy_mj", "lat_ms", "macs", "size_mb", "params", "bitops"):
                r[f"{col}_saving_pct"] = 100 * (1 - v[col].mean() / base[col].mean()) if base[col].mean() else np.nan
            # break-even: inferences needed before the one-off compression energy is repaid
            saved_j = (base["energy_mj"].mean() - v["energy_mj"].mean()) / 1e3
            r["break_even_n"] = v["compress_j"].mean() / saved_j if variant != "B" and saved_j > 0 else np.inf
            p = np.nan
            if variant != "B" and len(v) > 1 and len(base) > 1:
                p = stats.ttest_ind(v["energy_mj"], base["energy_mj"], equal_var=False).pvalue
                r["p_acc_welch"] = stats.ttest_ind(v["acc"], base["acc"], equal_var=False).pvalue
            r["p_energy_welch"] = p
            pvals.append(p)
            rows.append(r)
        pv = np.array(pvals, dtype=float)
        ok = ~np.isnan(pv)
        adj = np.full_like(pv, np.nan)
        if ok.any():
            adj[ok] = holm(pv[ok])
        for k, r in enumerate(rows[idx0:]):
            r["p_energy_holm"] = adj[k]
    summary = pd.DataFrame(rows)
    summary["pareto_acc_energy"] = False
    for model, g in summary.groupby("model"):
        summary.loc[g.index, "pareto_acc_energy"] = pareto(g, "energy_mj_mean", "acc_mean")
    summary.to_csv(out / "summary.csv", index=False)

    # RQ3: which cheap proxy tracks measured energy? computed within each model (variants share a family)
    prox = []
    for model, g in summary.groupby("model"):
        for proxy in ("macs_mean", "bitops_mean", "params_mean", "size_mb_mean", "lat_ms_mean"):
            d = g[[proxy, "energy_mj_mean"]].dropna()
            if len(d) >= 4 and d[proxy].nunique() > 1:
                rho, p_rho = stats.spearmanr(d[proxy], d["energy_mj_mean"])
                r_p, p_r = stats.pearsonr(d[proxy], d["energy_mj_mean"])
                prox.append({"model": model, "proxy": proxy.removesuffix("_mean"), "n": len(d),
                             "spearman": rho, "p_spearman": p_rho, "pearson": r_p, "p_pearson": p_r})
    pd.DataFrame(prox).to_csv(out / "proxy.csv", index=False)

    # Recipe Card
    lines = [f"# Compression Recipe Card - {dataset}", "",
             f"Energy column: `{E}`; energy mode(s): {sorted(inf['energy_mode'].unique())}", ""]
    for model, g in summary.groupby("model"):
        lines += [f"## {model}", "",
                  "| Accuracy budget | Best config | Acc. drop (pp) | Size saving | MACs saving | Latency saving | Energy saving | Break-even N* |",
                  "|---|---|---|---|---|---|---|---|"]
        for b in BUDGETS_PP:
            ok = g[(g.variant != "B") & (g.acc_drop_pp <= b) & (g.energy_mj_saving_pct > 0)]
            if ok.empty:
                lines.append(f"| <= {b} pp | keep baseline | - | - | - | - | - | - |")
                continue
            r = ok.loc[ok.energy_mj_mean.idxmin()]
            lines.append(f"| <= {b} pp | {r.variant} | {r.acc_drop_pp:.2f} | {r.size_mb_saving_pct:.1f}% | "
                         f"{r.macs_saving_pct:.1f}% | {r.lat_ms_saving_pct:.1f}% | {r.energy_mj_saving_pct:.1f}% | "
                         f"{r.break_even_n:,.0f} |")
        lines.append("")
    (out / "recipe_card.md").write_text("\n".join(lines), encoding="utf-8")

    _plots(summary, out, dataset)
    print(summary[["model", "variant", "acc_mean", "acc_drop_pp", "energy_mj_mean", "energy_mj_saving_pct",
                   "lat_ms_mean", "macs_saving_pct", "break_even_n"]].round(3).to_string(index=False))
    print(f"\nwritten to {out}")


def _plots(summary: pd.DataFrame, out: Path, dataset: str) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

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

    colors = {"resnet18": "#0284C7", "mobilenetv2": "#EA580C"}
    labels = {"resnet18": "ResNet-18", "mobilenetv2": "MobileNetV2"}
    ds_title = {"cifar10": "CIFAR-10", "xray": "Chest X-Ray Pneumonia"}.get(dataset, dataset.upper())

    pareto_offsets = {
        "cifar10": {
            ("resnet18", "S60+Q"): (-28, -14),
            ("resnet18", "S40+Q"): (-32, 6),
            ("resnet18", "S20+Q"): (-26, 14),
            ("resnet18", "Q"): (10, 12),
            ("resnet18", "S60"): (10, -4),
            ("resnet18", "S40"): (8, 10),
            ("resnet18", "S20"): (-22, -14),
            ("resnet18", "U50"): (0, 12),
            ("resnet18", "B"): (10, -13),
            ("mobilenetv2", "S60+Q"): (8, -6),
            ("mobilenetv2", "S20+Q"): (-36, 9),
            ("mobilenetv2", "S40+Q"): (-36, -12),
            ("mobilenetv2", "Q"): (10, -10),
            ("mobilenetv2", "S60"): (10, 6),
            ("mobilenetv2", "S40"): (8, -11),
            ("mobilenetv2", "S20"): (-28, -14),
            ("mobilenetv2", "U50"): (12, -11),
            ("mobilenetv2", "B"): (10, 10),
        },
        "xray": {
            ("resnet18", "S60+Q"): (-30, 13),
            ("resnet18", "S40+Q"): (-32, -15),
            ("resnet18", "S20+Q"): (8, 14),
            ("resnet18", "Q"): (14, -8),
            ("resnet18", "S60"): (8, 11),
            ("resnet18", "S40"): (16, 12),
            ("resnet18", "S20"): (-10, 14),
            ("resnet18", "U50"): (-10, 14),
            ("resnet18", "B"): (10, -13),
            ("mobilenetv2", "S60+Q"): (-38, -2),
            ("mobilenetv2", "S40+Q"): (10, -12),
            ("mobilenetv2", "S20+Q"): (12, 4),
            ("mobilenetv2", "Q"): (10, -10),
            ("mobilenetv2", "S60"): (10, 8),
            ("mobilenetv2", "S40"): (-28, -12),
            ("mobilenetv2", "S20"): (-26, 16),
            ("mobilenetv2", "U50"): (-32, -7),
            ("mobilenetv2", "B"): (14, -14),
        },
    }

    fig, ax = plt.subplots(figsize=(6.8, 4.4))
    for model, g in summary.groupby("model"):
        c = colors.get(model, "#0F172A")
        ax.errorbar(
            g.energy_mj_mean, g.acc_mean,
            xerr=g.energy_mj_ci95.fillna(0), yerr=g.acc_ci95.fillna(0),
            fmt="o", color=c, ms=5.5, elinewidth=1.0, capsize=2.5, alpha=0.85,
            label=labels.get(model, model), zorder=3,
        )
        front = g[g.pareto_acc_energy].sort_values("energy_mj_mean")
        ax.plot(front.energy_mj_mean, front.acc_mean, "-", color=c, lw=1.8, alpha=0.85, zorder=2)
        for _, r in g.iterrows():
            dx, dy = pareto_offsets.get(dataset, {}).get((model, r.variant), (5, 5))
            ax.annotate(
                r.variant, (r.energy_mj_mean, r.acc_mean),
                fontsize=7.5, fontweight="bold" if "+Q" in r.variant or r.variant == "Q" else "normal",
                color="#0F172A", xytext=(dx, dy), textcoords="offset points",
                arrowprops=dict(arrowstyle="-", color="#94A3B8", lw=0.65, shrinkA=0, shrinkB=3),
                zorder=5,
            )
    ax.set_xlabel("Net CPU Energy per Inference (mJ)", fontsize=9.5, fontweight="bold", color="#1E293B")
    ax.set_ylabel("Test Accuracy (%)", fontsize=9.5, fontweight="bold", color="#1E293B")
    ax.set_title(f"Accuracy vs. Net CPU Energy ({ds_title})", fontsize=11, fontweight="bold", color="#0F172A", pad=8)
    ax.grid(alpha=0.55)
    ax.legend(frameon=True, facecolor="white", edgecolor="#E2E8F0", fontsize=8.5, loc="lower right")
    fig.tight_layout()
    fig.savefig(out / "pareto_acc_energy.png", dpi=300)
    fig.savefig(out / "pareto_acc_energy.pdf")
    plt.close(fig)

    proxy_offsets = {
        ("resnet18", "B"): (9, -15),
        ("resnet18", "U50"): (8, 9),
        ("resnet18", "S20"): (7, 6),
        ("resnet18", "S40"): (7, 5),
        ("resnet18", "S60"): (7, -9),
        ("resnet18", "Q"): (7, 5),
        ("resnet18", "S20+Q"): (7, 5),
        ("resnet18", "S40+Q"): (7, 5),
        ("resnet18", "S60+Q"): (-38, 6),
        ("mobilenetv2", "B"): (-18, -14),
        ("mobilenetv2", "U50"): (10, 1),
        ("mobilenetv2", "S20"): (7, -8),
        ("mobilenetv2", "S40"): (-28, 7),
        ("mobilenetv2", "S60"): (7, 5),
        ("mobilenetv2", "Q"): (7, 5),
        ("mobilenetv2", "S20+Q"): (7, 5),
        ("mobilenetv2", "S40+Q"): (7, -9),
        ("mobilenetv2", "S60+Q"): (-38, 5),
    }

    fig, ax = plt.subplots(figsize=(5.0, 4.4))
    for model, g in summary.groupby("model"):
        c = colors.get(model, "#0F172A")
        ax.scatter(
            g.macs_saving_pct, g.energy_mj_saving_pct,
            color=c, s=55, edgecolors="white", linewidths=0.8,
            label=labels.get(model, model), zorder=3,
        )
        for _, r in g.iterrows():
            dx, dy = proxy_offsets.get((model, r.variant), (5, 5))
            ax.annotate(
                r.variant, (r.macs_saving_pct, r.energy_mj_saving_pct),
                fontsize=7.5, color="#0F172A", xytext=(dx, dy), textcoords="offset points",
                arrowprops=dict(arrowstyle="-", color="#94A3B8", lw=0.6, shrinkA=0, shrinkB=3),
                zorder=5,
            )
    lim = [-5, 95]
    ax.plot(lim, lim, "--", color="#64748B", lw=1.0, label="Energy saving = MACs saving", zorder=1)
    ax.set_xlim(-6, 96)
    ax.set_ylim(-8, 96)
    ax.text(3, 86, "INT8 outperforms MACs\n(0% MACs cut -> 49-76% energy cut)", fontsize=7.2, color="#047857",
            bbox=dict(boxstyle="round,pad=0.3", facecolor="#ECFDF5", edgecolor="#A7F3D0", lw=0.7))
    ax.text(44, 6, "FP32 pruning lags MACs", fontsize=7.2, color="#B45309",
            bbox=dict(boxstyle="round,pad=0.25", facecolor="#FFFBEB", edgecolor="#FDE68A", lw=0.7))
    ax.set_xlabel("MACs Reduction (%)", fontsize=9.5, fontweight="bold", color="#1E293B")
    ax.set_ylabel("Measured Net Energy Reduction (%)", fontsize=9.5, fontweight="bold", color="#1E293B")
    ax.set_title(f"Is MACs a Valid Proxy? ({ds_title})", fontsize=11, fontweight="bold", color="#0F172A", pad=8)
    ax.grid(alpha=0.55)
    ax.legend(frameon=True, facecolor="white", edgecolor="#E2E8F0", fontsize=7.8, loc="lower right", bbox_to_anchor=(0.99, 0.16))
    fig.tight_layout()
    fig.savefig(out / "proxy_macs_vs_energy.png", dpi=300)
    fig.savefig(out / "proxy_macs_vs_energy.pdf")
    plt.close(fig)

    # 2x2 summary bar chart across all 9 variants
    order = ["B", "U50", "S20", "S40", "S60", "Q", "S20+Q", "S40+Q", "S60+Q"]
    models = sorted(summary["model"].unique())
    fig, axes = plt.subplots(2, 2, figsize=(11.5, 7.6))
    panels = [
        ("acc_mean", "Test Accuracy (%)", axes[0, 0]),
        ("size_mb_mean", "Model File Size (MB)", axes[0, 1]),
        ("lat_ms_mean", "Median Latency (ms / inf)", axes[1, 0]),
        ("energy_mj_mean", "Net Energy (mJ / inf)", axes[1, 1]),
    ]
    x = np.arange(len(order))
    width = 0.36
    for col, ylabel, ax in panels:
        for idx, model in enumerate(models):
            sub = summary[summary.model == model].set_index("variant").reindex(order)
            offset = (idx - (len(models) - 1) / 2) * width
            err = sub.get(col.replace("_mean", "_ci95"), pd.Series(0, index=sub.index)).fillna(0)
            ax.bar(x + offset, sub[col], width=width, yerr=err, capsize=2.5,
                   color=colors.get(model, "#0F172A"), label=labels.get(model, model), alpha=0.92,
                   error_kw=dict(elinewidth=0.9, ecolor="#334155"))
        ax.set_xticks(x)
        ax.set_xticklabels(order, rotation=22, ha="right", fontsize=8.5)
        ax.set_ylabel(ylabel, fontsize=9.5, fontweight="bold", color="#1E293B")
        ax.grid(axis="y", alpha=0.55)
    axes[0, 0].set_ylim((89.5, 96.2) if dataset == "cifar10" else (68.0, 96.0))
    handles, leg_labels = axes[0, 0].get_legend_handles_labels()
    fig.suptitle(f"Compression Trade-offs Across All 9 Configurations ({ds_title})",
                 fontsize=12.5, fontweight="bold", color="#0F172A", y=0.98)
    fig.legend(handles, leg_labels, loc="upper center", bbox_to_anchor=(0.5, 0.945),
               ncol=2, frameon=True, facecolor="white", edgecolor="#E2E8F0", fontsize=9.5)
    fig.tight_layout(rect=[0, 0, 1, 0.905])
    fig.savefig(out / "compression_bars.png", dpi=300)
    fig.savefig(out / "compression_bars.pdf")
    plt.close(fig)


if __name__ == "__main__":
    main()
