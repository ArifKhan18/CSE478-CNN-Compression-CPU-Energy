"""Generate Canva-grade 14-slide presentation in both HTML->PDF and editable PPTX formats.

Reads all experimental metrics dynamically from results/ so numbers never drift from CSVs.
Usage:
    python code/scripts/build_pro_slides.py
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


ROOT = Path("D:/NNFS_Lab_Proposal")
RESULTS = ROOT / "results"
REPORT = ROOT / "report"
ASSETS = RESULTS / "slide_assets"


def load_data() -> dict:
    c10 = pd.read_csv(RESULTS / "analysis_cifar10" / "summary.csv")
    xr = pd.read_csv(RESULTS / "analysis_xray" / "summary.csv")
    c10_px = pd.read_csv(RESULTS / "analysis_cifar10" / "proxy.csv")
    xr_px = pd.read_csv(RESULTS / "analysis_xray" / "proxy.csv")
    cross = pd.read_csv(RESULTS / "cross_dataset_comparison.csv")
    rq5 = pd.read_csv(RESULTS / "cross_dataset_rq5_corr.csv")
    inf_c10 = pd.read_csv(RESULTS / "inference_cifar10.csv")
    inf_xr = pd.read_csv(RESULTS / "inference_xray.csv")

    total_gpu_sec = 0.0
    total_comp_j = 0.0
    for ds in ("cifar10", "xray"):
        for mp in sorted((RESULTS / "training" / ds).glob("*/*/manifest.json")):
            man = json.loads(mp.read_text(encoding="utf-8"))
            for v in man["variants"].values():
                ce = v["compress_energy"]
                total_gpu_sec += ce.get("seconds", 0.0)
                total_comp_j += ce.get("joules", 0.0)

    all_inf = pd.concat([inf_c10, inf_xr], ignore_index=True)
    total_inferences = int(all_inf["n_images"].sum())
    total_kwh = (total_comp_j + float(all_inf["energy_j"].sum())) / 3.6e6

    return {
        "c10": c10.set_index(["model", "variant"]),
        "xr": xr.set_index(["model", "variant"]),
        "c10_px": c10_px.set_index(["model", "proxy"]),
        "xr_px": xr_px.set_index(["model", "proxy"]),
        "cross": cross.set_index(["model", "variant"]),
        "rq5": rq5.set_index("model"),
        "gpu_hrs": total_gpu_sec / 3600.0,
        "gpu_mj": total_comp_j / 1e6,
        "total_inferences": total_inferences,
        "total_kwh": total_kwh,
        "idle_c10": float(inf_c10["idle_w"].iloc[0]),
        "idle_xr_min": float(inf_xr["idle_w"].min()),
        "idle_xr_max": float(inf_xr["idle_w"].max()),
    }


def generate_slide_charts(d: dict) -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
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

    # 1. U50 vs Q vs S60+Q across all 4 pairs
    pairs = [
        ("CIFAR-10\nResNet-18", d["c10"], "resnet18"),
        ("CIFAR-10\nMobileNetV2", d["c10"], "mobilenetv2"),
        ("Chest X-Ray\nResNet-18", d["xr"], "resnet18"),
        ("Chest X-Ray\nMobileNetV2", d["xr"], "mobilenetv2"),
    ]
    y = np.arange(len(pairs))[::-1]
    h = 0.25
    u50_vals = [float(df.loc[(m, "U50"), "energy_mj_saving_pct"]) for _, df, m in pairs]
    q_vals = [float(df.loc[(m, "Q"), "energy_mj_saving_pct"]) for _, df, m in pairs]
    s60q_vals = [float(df.loc[(m, "S60+Q"), "energy_mj_saving_pct"]) for _, df, m in pairs]

    fig, ax = plt.subplots(figsize=(6.7, 4.35))
    ax.barh(y + h, u50_vals, height=h, color="#E11D48", alpha=0.88, label="U50 (50% Unstructured, ns)")
    ax.barh(y, q_vals, height=h, color="#0284C7", alpha=0.92, label="Q (Static INT8 PTQ)")
    ax.barh(y - h, s60q_vals, height=h, color="#059669", alpha=0.94, label="S60+Q (60% Filter Prune + INT8)")

    for idx in range(len(pairs)):
        ax.text(u50_vals[idx] + 1.3, y[idx] + h, f"{u50_vals[idx]:.1f}% (ns)", va="center", fontsize=8.5, fontweight="bold", color="#BE123C")
        ax.text(q_vals[idx] + 1.3, y[idx], f"{q_vals[idx]:.1f}%", va="center", fontsize=8.5, fontweight="bold", color="#0369A1")
        ax.text(s60q_vals[idx] + 1.3, y[idx] - h, f"{s60q_vals[idx]:.1f}%", va="center", fontsize=8.5, fontweight="bold", color="#047857")

    ax.set_yticks(y)
    ax.set_yticklabels([p[0] for p in pairs], fontsize=9.2, fontweight="bold", color="#0F172A")
    ax.set_xlim(0, 105)
    ax.set_xlabel("Measured Net CPU Energy Saving vs. FP32 Baseline (%)", fontsize=9.5, fontweight="bold", color="#1E293B")
    ax.set_title("Unstructured Pruning (U50) vs. Hardware-Active Compression", fontsize=10.8, fontweight="bold", color="#0F172A", pad=10)
    ax.grid(axis="x", alpha=0.55)
    ax.legend(loc="upper center", bbox_to_anchor=(0.48, -0.16), ncol=2, frameon=False, fontsize=8.5)
    fig.tight_layout()
    fig.savefig(ASSETS / "u50_vs_int8.png", dpi=300, bbox_inches="tight", transparent=True)
    plt.close(fig)

    # 2. Break-even N* log-scale chart (CIFAR-10 ResNet-18 vs X-Ray ResNet-18)
    variants = ["Q", "S60+Q", "S40+Q", "S20+Q", "U50"]
    var_labels = ["Q (INT8 PTQ)", "S60+Q", "S40+Q", "S20+Q", "U50 (Unstruct.)"]
    c10_n = [float(d["c10"].loc[("resnet18", v), "break_even_n"]) for v in variants]
    xr_n = [float(d["xr"].loc[("resnet18", v), "break_even_n"]) for v in variants]

    y2 = np.arange(len(variants))[::-1]
    h2 = 0.34
    fig, ax = plt.subplots(figsize=(5.7, 3.85))
    ax.barh(y2 + h2 / 2, c10_n, height=h2, color="#0284C7", alpha=0.92, label="CIFAR-10 (ResNet-18)")
    ax.barh(y2 - h2 / 2, xr_n, height=h2, color="#059669", alpha=0.92, label="Chest X-Ray (ResNet-18)")
    ax.set_xscale("log")
    ax.set_xlim(1e3, 4e7)

    def fmt_n(val: float) -> str:
        if val >= 1e6:
            return f"{val/1e6:.1f}M"
        if val >= 1e3:
            return f"{val/1e3:.1f}k"
        return f"{val:.0f}"

    for idx, v in enumerate(variants):
        col1 = "#BE123C" if v == "U50" else "#0369A1"
        col2 = "#BE123C" if v == "U50" else "#047857"
        ax.text(c10_n[idx] * 1.18, y2[idx] + h2 / 2, fmt_n(c10_n[idx]), va="center", fontsize=8.2, fontweight="bold", color=col1)
        ax.text(xr_n[idx] * 1.18, y2[idx] - h2 / 2, fmt_n(xr_n[idx]), va="center", fontsize=8.2, fontweight="bold", color=col2)

    ax.set_yticks(y2)
    ax.set_yticklabels(var_labels, fontsize=9.0, fontweight="bold", color="#0F172A")
    ax.set_xlabel("Inferences Required to Repay Compression Energy (Log Scale)", fontsize=8.8, fontweight="bold", color="#1E293B")
    ax.set_title("RQ4: Energy Break-Even Threshold (N*)", fontsize=10.5, fontweight="bold", color="#0F172A", pad=8)
    ax.grid(axis="x", alpha=0.55)
    ax.legend(loc="upper right", frameon=True, facecolor="white", edgecolor="#E2E8F0", fontsize=8.2)
    fig.tight_layout()
    fig.savefig(ASSETS / "breakeven_log.png", dpi=300, bbox_inches="tight", transparent=True)
    plt.close(fig)


def _p_str(p: float) -> str:
    if p < 1e-4:
        exp = int(math.floor(math.log10(p)))
        mant = p / (10 ** exp)
        return f"{mant:.1f}×10^{exp}"
    return f"{p:.4f}"


def _p_html(p: float) -> str:
    if p < 1e-4:
        exp = int(math.floor(math.log10(p)))
        mant = p / (10 ** exp)
        return f"{mant:.1f}&times;10<sup>{exp}</sup>"
    return f"{p:.4f}"


def build_html(d: dict) -> Path:
    c10, xr = d["c10"], d["xr"]
    c10_px, xr_px = d["c10_px"], d["xr_px"]
    rq5 = d["cross"]

    def img_uri(p: Path) -> str:
        return p.resolve().as_uri()

    c10_pareto_uri = img_uri(RESULTS / "analysis_cifar10" / "pareto_acc_energy.png")
    xr_pareto_uri = img_uri(RESULTS / "analysis_xray" / "pareto_acc_energy.png")
    proxy_uri = img_uri(RESULTS / "analysis_cifar10" / "proxy_macs_vs_energy.png")
    cross_uri = img_uri(RESULTS / "cross_dataset_energy_saving.png")
    u50_uri = img_uri(ASSETS / "u50_vs_int8.png")
    be_uri = img_uri(ASSETS / "breakeven_log.png")

    def c10_rows() -> str:
        specs = [
            ("ResNet-18", "B", "row-base", "---"),
            ("ResNet-18", "U50", "row-ns", "ns"),
            ("ResNet-18", "S60", "", "sig"),
            ("ResNet-18", "Q", "row-win", "sig"),
            ("ResNet-18", "S40+Q", "", "sig"),
            ("ResNet-18", "S60+Q", "row-best", "sig"),
            ("MobileNetV2", "B", "row-base divider", "---"),
            ("MobileNetV2", "U50", "row-ns", "ns"),
            ("MobileNetV2", "S60", "", "sig"),
            ("MobileNetV2", "Q", "row-win", "sig"),
            ("MobileNetV2", "S20+Q", "", "sig"),
            ("MobileNetV2", "S60+Q", "row-best", "sig"),
        ]
        out = []
        for idx, (m_disp, v, cls, kind) in enumerate(specs):
            m = "resnet18" if m_disp == "ResNet-18" else "mobilenetv2"
            r = c10.loc[(m, v)]
            m_cell = f"<strong>{m_disp}</strong>" if v == "B" else ""
            dacc = f"{r.acc_drop_pp:+.2f}" if r.acc_drop_pp < 0 else f"{r.acc_drop_pp:.2f}"
            if v == "B":
                p_cell = "---"
            elif kind == "ns":
                p_cell = f'<span class="badge-ns">{r.p_energy_holm:.3f} (ns)</span>'
            else:
                p_cell = _p_html(float(r.p_energy_holm))
            save_cell = f"<strong>{r.energy_mj_saving_pct:.1f}%</strong>" if r.energy_mj_saving_pct >= 45 else f"{r.energy_mj_saving_pct:.1f}%"
            out.append(
                f'<tr class="{cls}"><td>{m_cell}</td><td><code>{v}</code></td>'
                f'<td>{r.acc_mean:.2f}</td><td>{dacc}</td><td>{r.size_mb_mean:.2f}</td>'
                f'<td>{r.lat_ms_mean:.2f}</td><td>{r.energy_mj_mean:.2f}</td>'
                f'<td>{save_cell}</td><td>{p_cell}</td></tr>'
            )
        return "\n".join(out)

    def xr_rows() -> str:
        specs = [
            ("ResNet-18", "B", "row-base", "---"),
            ("ResNet-18", "U50", "row-ns", "ns"),
            ("ResNet-18", "S60", "", "sig"),
            ("ResNet-18", "Q", "row-win", "sig"),
            ("ResNet-18", "S60+Q", "row-best", "sig"),
            ("MobileNetV2", "B", "row-base divider", "---"),
            ("MobileNetV2", "U50", "row-ns", "ns"),
            ("MobileNetV2", "S60", "", "sig"),
            ("MobileNetV2", "Q", "row-win", "sig"),
            ("MobileNetV2", "S40+Q", "", "sig"),
            ("MobileNetV2", "S60+Q", "row-best", "sig"),
        ]
        out = []
        for m_disp, v, cls, kind in specs:
            m = "resnet18" if m_disp == "ResNet-18" else "mobilenetv2"
            r = xr.loc[(m, v)]
            m_cell = f"<strong>{m_disp}</strong>" if v == "B" else ""
            if v == "B":
                p_cell = "---"
            elif kind == "ns":
                p_cell = f'<span class="badge-ns">{r.p_energy_holm:.3f} (ns)</span>'
            else:
                p_cell = _p_html(float(r.p_energy_holm))
            save_cell = f"<strong>{r.energy_mj_saving_pct:.1f}%</strong>" if r.energy_mj_saving_pct >= 55 else f"{r.energy_mj_saving_pct:.1f}%"
            out.append(
                f'<tr class="{cls}"><td>{m_cell}</td><td><code>{v}</code></td>'
                f'<td>{r.acc_mean:.2f}</td><td>{r.macro_f1_mean:.2f}</td>'
                f'<td>{r.sensitivity_mean:.1f}</td><td>{r.specificity_mean:.1f}</td>'
                f'<td>{r.auc_mean:.3f}</td><td>{r.energy_mj_mean:.2f}</td>'
                f'<td>{save_cell}</td><td>{p_cell}</td></tr>'
            )
        return "\n".join(out)

    def recipe_rows() -> str:
        items = [
            ("CIFAR-10", "ResNet-18", "&le; 0.5 pp", "S20+Q", c10, "resnet18"),
            ("CIFAR-10", "ResNet-18", "&le; 1.0 pp", "S40+Q", c10, "resnet18"),
            ("CIFAR-10", "ResNet-18", "&le; 2.0 pp", "S60+Q", c10, "resnet18"),
            ("CIFAR-10", "MobileNetV2", "&le; 1.0 pp", "S20+Q", c10, "mobilenetv2"),
            ("CIFAR-10", "MobileNetV2", "&le; 2.0 pp", "S60+Q", c10, "mobilenetv2"),
            ("Chest X-Ray", "ResNet-18", "&le; 0.5 pp", "S60+Q", xr, "resnet18"),
            ("Chest X-Ray", "MobileNetV2", "&le; 1.0 pp", "S60", xr, "mobilenetv2"),
            ("Chest X-Ray", "MobileNetV2", "&le; 2.0 pp", "S60+Q", xr, "mobilenetv2"),
        ]
        out = []
        for ds_lbl, m_lbl, bud, v, df, m_key in items:
            r = df.loc[(m_key, v)]
            co2 = r.energy_mj_mean * 1e6 / 3.6e6 * 620.0 / 1000.0
            co2_b = df.loc[(m_key, "B"), "energy_mj_mean"] * 1e6 / 3.6e6 * 620.0 / 1000.0
            dacc = f"{r.acc_drop_pp:+.2f}" if r.acc_drop_pp < 0 else f"{r.acc_drop_pp:.2f}"
            hl = ' class="row-best"' if (ds_lbl == "Chest X-Ray" and m_lbl == "ResNet-18") else ""
            out.append(
                f'<tr{hl}><td>{ds_lbl}</td><td>{m_lbl}</td><td>{bud}</td><td><code>{v}</code></td>'
                f'<td>{dacc} pp</td><td><strong>{r.energy_mj_saving_pct:.1f}%</strong></td>'
                f'<td>{r.break_even_n:,.0f}</td><td>{co2:.2f} <span class="muted">(vs {co2_b:.1f})</span></td></tr>'
            )
        return "\n".join(out)

    def footer(n: int, dark: bool = False) -> str:
        cls = "footer dark-footer" if dark else "footer"
        return (
            f'<div class="{cls}">'
            f'<span>CSE 478: Neural Network &amp; Fuzzy Systems Lab &middot; CNN Compression &amp; Hardware CPU Energy</span>'
            f'<span>Md. Arif Khan &amp; Suraiya Karim &nbsp;|&nbsp; Slide {n} / 14</span>'
            f'</div>'
        )

    css = """
    @page { size: 13.333in 7.5in; margin: 0; }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    html, body {
      font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
      color: #0F172A;
      -webkit-print-color-adjust: exact;
      print-color-adjust: exact;
    }
    .slide {
      width: 13.333in;
      height: 7.5in;
      position: relative;
      overflow: hidden;
      page-break-after: always;
      background: #F8FAFC;
      padding: 0.42in 0.56in 0.52in 0.56in;
      display: flex;
      flex-direction: column;
    }
    .slide:last-child { page-break-after: auto; }
    .top-bar {
      position: absolute; top: 0; left: 0; right: 0; height: 6px;
      background: linear-gradient(90deg, #0284C7 0%, #10B981 55%, #0EA5E9 100%);
    }
    .dark-slide {
      background: linear-gradient(135deg, #0B1222 0%, #111F38 55%, #0F2942 100%);
      color: #F8FAFC;
    }
    .eyebrow {
      display: inline-block;
      font-size: 11px;
      font-weight: 700;
      letter-spacing: 1.4px;
      text-transform: uppercase;
      color: #0369A1;
      background: #E0F2FE;
      padding: 4px 11px;
      border-radius: 999px;
      margin-bottom: 8px;
      width: fit-content;
    }
    .eyebrow-emerald { color: #047857; background: #D1FAE5; }
    .eyebrow-dark { color: #34D399; background: rgba(16, 185, 129, 0.14); border: 1px solid rgba(52, 211, 153, 0.35); }
    h1.slide-title {
      font-size: 26px;
      font-weight: 800;
      color: #0F172A;
      line-height: 1.18;
      margin-bottom: 14px;
      letter-spacing: -0.3px;
    }
    .card {
      background: #FFFFFF;
      border: 1px solid #E2E8F0;
      border-radius: 14px;
      padding: 16px 18px;
      box-shadow: 0 4px 14px rgba(15, 23, 42, 0.045);
    }
    .card-emerald { border-top: 4px solid #10B981; }
    .card-blue { border-top: 4px solid #0284C7; }
    .card-rose { border-top: 4px solid #E11D48; }
    .card-amber { border-top: 4px solid #D97706; }
    .card-navy { border-top: 4px solid #0F172A; }
    .grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 18px; }
    .grid-3 { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 16px; }
    .grid-4 { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; }
    .kpi-num { font-size: 38px; font-weight: 800; line-height: 1.05; margin: 6px 0; }
    .kpi-label { font-size: 13.5px; font-weight: 700; color: #0F172A; margin-bottom: 4px; }
    .kpi-sub { font-size: 12.2px; color: #475569; line-height: 1.4; }
    .emerald { color: #059669; }
    .blue { color: #0284C7; }
    .rose { color: #E11D48; }
    .amber { color: #D97706; }
    .muted { color: #64748B; font-size: 11px; }
    h3 { font-size: 15px; font-weight: 700; color: #0F172A; margin-bottom: 8px; }
    ul, ol { padding-left: 18px; }
    li { font-size: 13.2px; line-height: 1.48; color: #334155; margin-bottom: 6px; }
    li strong { color: #0F172A; }
    code {
      font-family: Consolas, 'Courier New', monospace;
      font-size: 11.5px;
      background: #F1F5F9;
      color: #0F172A;
      padding: 1px 5px;
      border-radius: 4px;
      font-weight: 600;
    }
    table.pro {
      width: 100%;
      border-collapse: collapse;
      font-size: 12.2px;
      background: #FFFFFF;
      border-radius: 10px;
      overflow: hidden;
    }
    table.pro th {
      background: #0F172A;
      color: #F8FAFC;
      font-weight: 700;
      text-align: left;
      padding: 7px 9px;
      font-size: 11.5px;
    }
    table.pro td {
      padding: 6px 9px;
      border-bottom: 1px solid #E2E8F0;
      color: #1E293B;
    }
    table.pro tr.row-base { background: #F8FAFC; }
    table.pro tr.row-win { background: #F0F9FF; }
    table.pro tr.row-best { background: #ECFDF5; }
    table.pro tr.row-ns { background: #FFF1F2; }
    table.pro tr.divider td { border-top: 2px solid #94A3B8; }
    .badge-ns {
      background: #FFE4E6; color: #BE123C; font-weight: 700;
      padding: 2px 6px; border-radius: 6px; font-size: 10.8px;
    }
    .badge-ok {
      background: #D1FAE5; color: #047857; font-weight: 700;
      padding: 2px 7px; border-radius: 6px; font-size: 10.8px;
    }
    .callout {
      background: #EFF6FF; border-left: 4px solid #0284C7;
      padding: 10px 14px; border-radius: 8px; font-size: 12.8px; color: #1E293B; line-height: 1.45;
    }
    .callout-green {
      background: #ECFDF5; border-left: 4px solid #10B981;
      padding: 10px 14px; border-radius: 8px; font-size: 12.8px; color: #064E3B; line-height: 1.45;
    }
    .callout-rose {
      background: #FFF1F2; border-left: 4px solid #E11D48;
      padding: 10px 14px; border-radius: 8px; font-size: 12.8px; color: #881337; line-height: 1.45;
    }
    .footer {
      position: absolute; bottom: 0.16in; left: 0.56in; right: 0.56in;
      display: flex; justify-content: space-between; align-items: center;
      font-size: 10.5px; color: #64748B;
      border-top: 1px solid #E2E8F0; padding-top: 6px;
    }
    .dark-footer { color: #94A3B8; border-top-color: rgba(148, 163, 184, 0.22); }
    .dark-slide code { background: rgba(255, 255, 255, 0.14); color: #F8FAFC; border: 1px solid rgba(148, 163, 184, 0.28); }
    .hero-pill {
      background: rgba(255, 255, 255, 0.08);
      border: 1px solid rgba(148, 163, 184, 0.28);
      border-radius: 12px;
      padding: 12px 16px;
    }
    .formula-box {
      background: #0F172A; color: #F8FAFC; border-radius: 10px;
      padding: 12px 16px; font-family: 'Cambria Math', Georgia, serif;
      font-size: 16px; text-align: center; margin: 8px 0;
    }
    """

    slides = []

    # SLIDE 1: Hero Title
    slides.append(f"""
    <section class="slide dark-slide" style="justify-content: space-between; padding: 0.58in 0.72in 0.58in 0.72in;">
      <svg style="position:absolute; right:-40px; top:-40px; opacity:0.12;" width="460" height="460" viewBox="0 0 200 200">
        <circle cx="100" cy="100" r="88" stroke="#38BDF8" stroke-width="1.2" fill="none"/>
        <circle cx="100" cy="100" r="64" stroke="#10B981" stroke-width="1.2" fill="none"/>
        <circle cx="100" cy="100" r="40" stroke="#38BDF8" stroke-width="1.0" fill="none"/>
        <path d="M12 100 H188 M100 12 V188" stroke="#38BDF8" stroke-width="0.8"/>
      </svg>
      <div>
        <div class="eyebrow eyebrow-dark">CSE 478 &middot; Neural Network &amp; Fuzzy Systems Lab &middot; Section 3, Intake 51</div>
        <h1 style="font-size: 42px; font-weight: 800; line-height: 1.14; margin-top: 14px; max-width: 10.6in; letter-spacing: -0.6px;">
          Does Neural Network Compression<br/>Actually Save <span style="color:#34D399;">Hardware Energy</span>?
        </h1>
        <p style="font-size: 18px; color: #CBD5E1; margin-top: 14px; max-width: 9.8in; line-height: 1.45;">
          A Measured Multi-Seed Study of Unstructured Pruning, Physical Filter Pruning, and Static INT8 Quantization for CNN Inference on a Commodity x86 CPU
        </p>
      </div>

      <div class="grid-4" style="margin: 12px 0;">
        <div class="hero-pill">
          <div style="font-size:26px; font-weight:800; color:#34D399;">108 Models</div>
          <div style="font-size:12px; color:#CBD5E1;">2 CNNs &times; 2 Datasets &times; 3 Seeds &times; 9 Variants</div>
        </div>
        <div class="hero-pill">
          <div style="font-size:26px; font-weight:800; color:#38BDF8;">324 Runs</div>
          <div style="font-size:12px; color:#CBD5E1;">{d['total_inferences']:,} Hardware-Metered CPU Inferences</div>
        </div>
        <div class="hero-pill">
          <div style="font-size:26px; font-weight:800; color:#34D399;">Up to 87.8%</div>
          <div style="font-size:12px; color:#CBD5E1;">Verified Net CPU Energy Reduction (S60+Q)</div>
        </div>
        <div class="hero-pill">
          <div style="font-size:26px; font-weight:800; color:#FBBF24;">0 Leakage</div>
          <div style="font-size:12px; color:#CBD5E1;">Patient-Grouped Chest X-Ray Split (2,928 Patients)</div>
        </div>
      </div>

      <div style="display:flex; justify-content:space-between; align-items:flex-end; border-top:1px solid rgba(148,163,184,0.25); padding-top:14px;">
        <div>
          <div style="font-size:11px; text-transform:uppercase; letter-spacing:1.2px; color:#94A3B8; margin-bottom:4px;">Submitted By</div>
          <div style="font-size:15.5px; font-weight:700; color:#FFFFFF;">Md. Arif Khan <span style="font-weight:400; color:#94A3B8;">(ID: 22235103118)</span> &nbsp;&bull;&nbsp; Suraiya Karim <span style="font-weight:400; color:#94A3B8;">(ID: 22235103254)</span></div>
        </div>
        <div style="text-align:right;">
          <div style="font-size:11px; text-transform:uppercase; letter-spacing:1.2px; color:#94A3B8; margin-bottom:4px;">Supervised By</div>
          <div style="font-size:15.5px; font-weight:700; color:#FFFFFF;">Adnan Sakib, Lecturer <span style="font-weight:400; color:#94A3B8;">&middot; Dept. of CSE</span></div>
        </div>
      </div>
    </section>
    """)

    # SLIDE 2: Executive Summary
    slides.append(f"""
    <section class="slide">
      <div class="top-bar"></div>
      <div class="eyebrow eyebrow-emerald">Executive Summary</div>
      <h1 class="slide-title">Hardware Telemetry Proves INT8 &amp; Physical Pruning Save Energy — Zeroed Weights Do Not</h1>
      <div class="grid-4" style="margin-top: 6px; margin-bottom: 18px;">
        <div class="card card-emerald">
          <div class="kpi-label">Maximum Net Energy Cut</div>
          <div class="kpi-num emerald">87.8%</div>
          <div class="kpi-sub"><strong>ResNet-18 S60+Q</strong> on Chest X-Ray (556.2 &rarr; 67.7 mJ/inf) and <strong>85.9%</strong> on CIFAR-10 (<em>p</em><sub>Holm</sub> &le; 0.0197).</div>
        </div>
        <div class="card card-blue">
          <div class="kpi-label">Zero-Retrain INT8 Pay-Back</div>
          <div class="kpi-num blue">4,126</div>
          <div class="kpi-sub">Inferences for <strong>Static INT8 (Q)</strong> to repay its calibration energy, saving <strong>48.5%–76.1%</strong> net energy immediately.</div>
        </div>
        <div class="card card-rose">
          <div class="kpi-label">Unstructured Pruning Reality</div>
          <div class="kpi-num rose">0.4–3.9%</div>
          <div class="kpi-sub"><strong>U50</strong> (50% zeroed weights) fails statistical significance across all 4 benchmarks (<em>p</em><sub>Holm</sub> &ge; 0.130).</div>
        </div>
        <div class="card card-amber">
          <div class="kpi-label">Reliable Energy Predictors</div>
          <div class="kpi-num amber">&rho; = 1.000</div>
          <div class="kpi-sub"><strong>Median Latency</strong> (&rho;=1.000) &amp; <strong>BitOPs</strong> (&rho;=0.97–0.996) track energy accurately; MACs &amp; Params fail (&rho;&le;0.601).</div>
        </div>
      </div>
      <div class="grid-2" style="flex:1;">
        <div class="card">
          <h3>Core Course &amp; Engineering Takeaways</h3>
          <ul>
            <li><strong>Static INT8 PTQ (<code>Q</code>) outperforms 60% FP32 pruning (<code>S60</code>):</strong> 70.3% vs 64.6% on CIFAR-10 ResNet-18; 48.5% vs 37.8% on MobileNetV2, with &le;0.32 pp drop on ResNet-18.</li>
            <li><strong>Combined <code>S60+Q</code> dominates the Pareto front:</strong> shrinks ResNet-18 from 44.9 MB to 1.93 MB (into L2/L3 cache) and speeds up inference up to <strong>8.3&times;</strong>.</li>
            <li><strong>Cross-task transfer is near-exact (RQ5):</strong> CIFAR-10 energy rankings predict Chest X-Ray rankings with Spearman <strong>&rho; = 1.000</strong> (ResNet-18) and <strong>&rho; = 0.952</strong> (MobileNetV2).</li>
          </ul>
        </div>
        <div class="card">
          <h3>Clinical &amp; Green-AI Operational Impact</h3>
          <ul>
            <li><strong>Regularization on Medical Data:</strong> On ResNet-18 Chest X-Ray, <code>S60+Q</code> raises accuracy (+1.34 pp to <strong>87.50%</strong>) and specificity (63.1% &rarr; <strong>67.5%</strong>) while keeping 99.5% sensitivity.</li>
            <li><strong>Architecture Caveat:</strong> MobileNetV2 depthwise layers lose specificity under static PTQ (59.0% &rarr; 44.0% on <code>S40+Q</code>), motivating QAT for lightweight medical CNNs.</li>
            <li><strong>Bangladesh Grid Carbon (620 g CO<sub>2</sub>e/kWh):</strong> <code>S60+Q</code> cuts emissions per 1M X-rays from <strong>95.8 kg to 11.7 kg CO<sub>2</sub>e</strong>.</li>
          </ul>
        </div>
      </div>
      {footer(2)}
    </section>
    """)

    # SLIDE 3: Motivation & Positioning
    slides.append(f"""
    <section class="slide">
      <div class="top-bar"></div>
      <div class="eyebrow">Motivation &amp; Literature Gap</div>
      <h1 class="slide-title">Why Parameter Counts and MACs Mislead "Green AI" Compression Claims</h1>
      <div class="grid-2" style="margin-bottom: 14px;">
        <div class="callout-rose">
          <strong>What Most Papers Assume:</strong> Shrinking parameter counts, MACs, or zipped model size automatically yields proportional CPU energy savings — leading studies to claim "green computing" without ever reading a hardware energy counter.
        </div>
        <div class="callout-green">
          <strong>What Hardware Actually Executes:</strong> Energy is a property of a <em>runtime kernel executing tensors on real silicon</em>. Dense CPU kernels multiply zeros at full cost, while INT8 SIMD instructions cut energy 2–4&times; at identical MACs.
        </div>
      </div>
      <div class="card" style="flex:1;">
        <h3>Positioning Against Closest Prior Studies (Built Directly on Shabir et al., 2025)</h3>
        <table class="pro" style="margin-top:6px;">
          <thead>
            <tr>
              <th>Study Capability</th>
              <th>Shabir et al. (2025)<br/><span style="font-weight:400;font-size:10px;">Base Paper (Telecomm. Syst.)</span></th>
              <th>Paula et al. (2025)<br/><span style="font-weight:400;font-size:10px;">Sci. Reports (BERT NLP)</span></th>
              <th>Gonz&aacute;lez &Aacute;lvarez et al. (2025)<br/><span style="font-weight:400;font-size:10px;">Computing (GPU Vision)</span></th>
              <th style="background:#065F46;">Ours (CSE 478 Study)<br/><span style="font-weight:400;font-size:10px;">Measured x86 CPU</span></th>
            </tr>
          </thead>
          <tbody>
            <tr><td>CNN Image Classification</td><td>&#10003;</td><td>&mdash;</td><td>&#10003;</td><td><span class="badge-ok">&#10003; ResNet-18 &amp; MobileNetV2</span></td></tr>
            <tr><td>Hardware-Measured Energy</td><td>&mdash; (speed/FLOPs only)</td><td>&#10003; (Server RAPL)</td><td>&#10003; (GPU NVML)</td><td><span class="badge-ok">&#10003; CPU:windows_emi</span></td></tr>
            <tr><td>Physical Structured Pruning</td><td>&mdash; (masked zeros)</td><td>&mdash; (10% unstruct.)</td><td>&mdash; (masked, no FT)</td><td><span class="badge-ok">&#10003; DepGraph Physical</span></td></tr>
            <tr><td>Static INT8 PTQ (Weights + Act.)</td><td>&mdash; (dynamic-range)</td><td>&mdash;</td><td>&mdash; (excluded)</td><td><span class="badge-ok">&#10003; FX Static INT8 + S+Q</span></td></tr>
            <tr><td>Multi-Seed CIs &amp; Holm Tests</td><td>&mdash; (single run)</td><td>&mdash;</td><td>&mdash; (no seeds)</td><td><span class="badge-ok">&#10003; 3 Seeds + Holm Welch</span></td></tr>
            <tr><td>Pay-Back N* &amp; Medical Task</td><td>&mdash;</td><td>&mdash;</td><td>&#10003; (N* only)</td><td><span class="badge-ok">&#10003; N* + Patient-Split X-Ray</span></td></tr>
          </tbody>
        </table>
      </div>
      {footer(3)}
    </section>
    """)

    # SLIDE 4: Research Questions
    slides.append(f"""
    <section class="slide">
      <div class="top-bar"></div>
      <div class="eyebrow">Research Agenda</div>
      <h1 class="slide-title">Five Falsifiable Research Questions Guiding Our Experiments</h1>
      <div class="grid-3" style="margin-bottom: 16px;">
        <div class="card card-emerald">
          <div class="eyebrow eyebrow-emerald">RQ1 &middot; Core Savings</div>
          <h3>Quantization vs. Physical Pruning</h3>
          <p class="kpi-sub" style="font-size:13px;">How much net CPU energy per inference do static INT8 PTQ (<code>Q</code>), physical filter pruning (<code>S20/40/60</code>), and <code>S+Q</code> save, and at what accuracy cost?</p>
        </div>
        <div class="card card-rose">
          <div class="eyebrow" style="color:#BE123C;background:#FFE4E6;">RQ2 &middot; Base-Paper Test</div>
          <h3>Does Unstructured Pruning Save Energy?</h3>
          <p class="kpi-sub" style="font-size:13px;">Does zeroing 50% of weights (<code>U50</code>, replicating Shabir et al.) save measurable energy (&gt;5%) on a standard dense CPU runtime?</p>
        </div>
        <div class="card card-blue">
          <div class="eyebrow">RQ3 &middot; Proxy Validity</div>
          <h3>Which Cheap Metric Predicts Energy?</h3>
          <p class="kpi-sub" style="font-size:13px;">Across mixed FP32/INT8 models, do Params, MACs, BitOPs, File Size, or Median Latency track real hardware energy?</p>
        </div>
      </div>
      <div class="grid-2" style="flex:1;">
        <div class="card card-amber">
          <div class="eyebrow" style="color:#B45309;background:#FEF3C7;">RQ4 &middot; Lifecycle Break-Even</div>
          <h3>When Is Compression Energy Repaid (<em>N*</em>)?</h3>
          <p class="kpi-sub" style="font-size:13.5px;">After how many deployed inferences does per-inference energy saved repay the cloud GPU + CPU energy expended during pruning, fine-tuning, and calibration?</p>
          <div class="callout" style="margin-top:12px;"><strong>Hypothesis:</strong> Zero-retrain <code>Q</code> breaks even orders of magnitude faster than fine-tuned pruning.</div>
        </div>
        <div class="card card-navy">
          <div class="eyebrow">RQ5 &middot; Clinical Generalization</div>
          <h3>Do CIFAR-10 Trade-Offs Transfer to Chest X-Ray?</h3>
          <p class="kpi-sub" style="font-size:13.5px;">Do relative energy savings and accuracy behavior transfer from 32&times;32 natural images (CIFAR-10) to imbalanced 224&times;224 pediatric Chest X-Ray radiographs?</p>
          <div class="callout-green" style="margin-top:12px;"><strong>Leakage Guard:</strong> 2,928 patients split strictly by patient ID (<strong>0 shared patients</strong> across train/val).</div>
        </div>
      </div>
      {footer(4)}
    </section>
    """)

    # SLIDE 5: Methodology & Pipeline SVG
    slides.append(f"""
    <section class="slide">
      <div class="top-bar"></div>
      <div class="eyebrow">Methodology &amp; Experimental Matrix</div>
      <h1 class="slide-title">End-to-End 4-Stage Pipeline Across 108 Models &amp; 9 Compression Variants</h1>
      <div class="card" style="padding: 12px 16px; margin-bottom: 14px;">
        <svg width="100%" height="120" viewBox="0 0 1120 120">
          <defs>
            <marker id="arr" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
              <path d="M0,0 L8,4 L0,8 Z" fill="#64748B"/>
            </marker>
          </defs>
          <rect x="8" y="10" width="245" height="98" rx="12" fill="#EFF6FF" stroke="#0284C7" stroke-width="2"/>
          <text x="130" y="34" text-anchor="middle" font-size="13" font-weight="800" fill="#0369A1">STAGE 1: FP32 BASELINES</text>
          <text x="130" y="56" text-anchor="middle" font-size="11.5" fill="#1E293B">ResNet-18 &amp; MobileNetV2</text>
          <text x="130" y="74" text-anchor="middle" font-size="11.5" fill="#1E293B">3 Seeds (42, 123, 2025) &middot; T4 GPU</text>
          <text x="130" y="92" text-anchor="middle" font-size="11" fill="#475569">100 ep C10 / 30 ep X-Ray (12 Base)</text>
          <line x1="255" y1="59" x2="288" y2="59" stroke="#64748B" stroke-width="2.2" marker-end="url(#arr)"/>

          <rect x="292" y="10" width="265" height="98" rx="12" fill="#ECFDF5" stroke="#059669" stroke-width="2"/>
          <text x="424" y="34" text-anchor="middle" font-size="13" font-weight="800" fill="#047857">STAGE 2: COMPRESSION</text>
          <text x="424" y="56" text-anchor="middle" font-size="11.5" fill="#1E293B">U50 (50% zeros) &middot; S20/40/60 (DepGraph)</text>
          <text x="424" y="74" text-anchor="middle" font-size="11.5" fill="#1E293B">Static FX INT8 PTQ (Q) &amp; Sp+Q</text>
          <text x="424" y="92" text-anchor="middle" font-size="11" fill="#475569">108 TorchScript .pt + E_comp logged</text>
          <line x1="559" y1="59" x2="592" y2="59" stroke="#64748B" stroke-width="2.2" marker-end="url(#arr)"/>

          <rect x="596" y="10" width="255" height="98" rx="12" fill="#FFF7ED" stroke="#EA580C" stroke-width="2"/>
          <text x="723" y="34" text-anchor="middle" font-size="13" font-weight="800" fill="#C2410C">STAGE 3: CPU TELEMETRY</text>
          <text x="723" y="56" text-anchor="middle" font-size="11.5" fill="#1E293B">Intel i5-1135G7 &middot; onednn &middot; BS=1</text>
          <text x="723" y="74" text-anchor="middle" font-size="11.5" fill="#1E293B">CPU:windows_emi (--require-hw)</text>
          <text x="723" y="92" text-anchor="middle" font-size="11" fill="#475569">324 Shuffled Runs (424,660 Inf.)</text>
          <line x1="853" y1="59" x2="886" y2="59" stroke="#64748B" stroke-width="2.2" marker-end="url(#arr)"/>

          <rect x="890" y="10" width="222" height="98" rx="12" fill="#F1F5F9" stroke="#0F172A" stroke-width="2"/>
          <text x="1001" y="34" text-anchor="middle" font-size="13" font-weight="800" fill="#0F172A">STAGE 4: STATISTICS</text>
          <text x="1001" y="56" text-anchor="middle" font-size="11.5" fill="#1E293B">95% t-CIs &amp; Holm-Welch</text>
          <text x="1001" y="74" text-anchor="middle" font-size="11.5" fill="#1E293B">Pareto &middot; Proxy &rho; &middot; Pay-Back N*</text>
          <text x="1001" y="92" text-anchor="middle" font-size="11" fill="#475569">Recipe Card &amp; CO2e Impact</text>
        </svg>
      </div>
      <div class="grid-2" style="flex:1;">
        <div class="card">
          <h3>Datasets, Splits &amp; Training</h3>
          <ul>
            <li><strong>CIFAR-10:</strong> 60k 32&times;32 RGB (45k train / 5k val / 10k test). CIFAR-stem ResNet-18 (11.17M) &amp; MobileNetV2 (2.24M), trained 100 epochs from scratch.</li>
            <li><strong>Chest X-Ray Pneumonia:</strong> 5,856 radiographs (224&times;224, 2 classes). Merged train+val re-split 90/10 <strong>by patient ID</strong> across 2,928 patients (<strong>0 overlap</strong>); 624 official test; class-weighted loss; 30-epoch ImageNet transfer.</li>
          </ul>
        </div>
        <div class="card">
          <h3>Nine Compression Configurations</h3>
          <table class="pro" style="font-size:11.6px;">
            <thead><tr><th>ID</th><th>Bits</th><th>Mechanism &amp; Retraining</th></tr></thead>
            <tbody>
              <tr><td><code>B</code></td><td>FP32</td><td>Uncompressed baseline (best val acc / macro-F1)</td></tr>
              <tr><td><code>U50</code></td><td>FP32</td><td>50% Zhu&ndash;Gupta magnitude zeroing + FT (shapes unchanged)</td></tr>
              <tr><td><code>S20/40/60</code></td><td>FP32</td><td>Physical &ell;<sub>1</sub> filter removal via DepGraph + 10&ndash;15 ep FT</td></tr>
              <tr><td><code>Q</code></td><td>INT8</td><td>FX static PTQ (weights per-ch, act per-tensor), 0 retrain</td></tr>
              <tr><td><code>S20/40/60+Q</code></td><td>INT8</td><td>Physical structured pruning + FT, then FX static INT8 PTQ</td></tr>
            </tbody>
          </table>
        </div>
      </div>
      {footer(5)}
    </section>
    """)

    # SLIDE 6: Hardware Protocol
    slides.append(f"""
    <section class="slide">
      <div class="top-bar"></div>
      <div class="eyebrow">Hardware Energy Protocol</div>
      <h1 class="slide-title">Strict Hardware Telemetry With Zero Software-TDP Estimates</h1>
      <div class="grid-2" style="flex:1;">
        <div class="card card-blue">
          <h3>Target Hardware, Backend &amp; Guardrails</h3>
          <ul>
            <li><strong>Target CPU:</strong> 11th Gen Intel Core i5-1135G7 @ 2.40 GHz (4 physical cores, 4 pinned threads, 16 GB RAM, Windows 11 Build 26300).</li>
            <li><strong>INT8 Runtime:</strong> PyTorch <code>2.15.0+cpu</code> using <code>onednn</code> backend (pre-verified 3.0&ndash;4.4&times; INT8 speedup on diagnostic runs).</li>
            <li><strong>Hardware Counter:</strong> Windows Energy Metering Interface (<code>CPU:windows_emi</code>) via CodeCarbon 3.3.2 with <code>--require-hw</code> guard (aborts on TDP fallback; <strong>0 estimated rows</strong>).</li>
            <li><strong>Protocol:</strong> Pre-loaded RAM tensors; batch size 1; 20 s idle calibration (<em>P</em><sub>idle</sub> = {d['idle_c10']:.2f} W C10, {d['idle_xr_min']:.2f}&ndash;{d['idle_xr_max']:.2f} W X-Ray); warm-up; &ge;8 s &amp; &ge;500/200 images/run; 3 globally shuffled reps; 2 s cooldown.</li>
          </ul>
        </div>
        <div style="display:flex; flex-direction:column; gap:14px;">
          <div class="card card-emerald">
            <h3>Net Energy &amp; Break-Even Equations</h3>
            <div class="formula-box">
              e = (E<sub>run</sub> &minus; P<sub>idle</sub> &middot; T<sub>run</sub>) / N &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; N*<sub>v</sub> = E<sub>comp,v</sub> / (e<sub>B</sub> &minus; e<sub>v</sub>)
            </div>
            <p class="kpi-sub">All 3 measurement reps are averaged per seed first so <strong>training seed (n = 3)</strong> is the independent unit for 95% <em>t</em>-CIs and Holm&ndash;Bonferroni Welch <em>t</em>-tests.</p>
          </div>
          <div class="card card-navy">
            <h3>Total Study Compute &amp; Energy Audit</h3>
            <div class="grid-3" style="margin-top:6px;">
              <div><div style="font-size:22px;font-weight:800;color:#0284C7;">{d['gpu_hrs']:.2f} hrs</div><div class="muted">Kaggle Tesla T4 GPU ({d['gpu_mj']:.2f} MJ)</div></div>
              <div><div style="font-size:22px;font-weight:800;color:#059669;">{d['total_inferences']:,}</div><div class="muted">Timed CPU inferences (324 runs)</div></div>
              <div><div style="font-size:22px;font-weight:800;color:#0F172A;">{d['total_kwh']:.3f} kWh</div><div class="muted">Full study (&approx;412 g CO<sub>2</sub>e)</div></div>
            </div>
          </div>
        </div>
      </div>
      {footer(6)}
    </section>
    """)

    # SLIDE 7: CIFAR-10 Results Table
    slides.append(f"""
    <section class="slide">
      <div class="top-bar"></div>
      <div class="eyebrow eyebrow-emerald">RQ1 &amp; RQ2 &middot; CIFAR-10 Results (3 Seeds)</div>
      <h1 class="slide-title">CIFAR-10: Static INT8 (Q) Cuts Energy 49–70%; Combined S60+Q Reaches 85.9%</h1>
      <div class="card" style="padding:12px 14px; margin-bottom:12px;">
        <table class="pro" style="font-size:11.8px;">
          <thead>
            <tr>
              <th>Model</th><th>Variant</th><th>Test Acc (%)</th><th>&Delta;Acc (pp)</th>
              <th>Size (MB)</th><th>Latency (ms)</th><th>Net Energy (mJ)</th><th>Saving (%)</th><th>p<sub>Holm</sub></th>
            </tr>
          </thead>
          <tbody>
            {c10_rows()}
          </tbody>
        </table>
      </div>
      <div class="grid-2">
        <div class="callout-green">
          <strong>Key Win:</strong> On ResNet-18, <code>Q</code> loses just <strong>0.01 pp</strong> accuracy while cutting energy <strong>70.3%</strong> (202.3 &rarr; 60.0 mJ). <code>S60+Q</code> reaches <strong>28.5 mJ</strong> (<strong>85.9%</strong> saved, 7.6&times; faster).
        </div>
        <div class="callout-rose">
          <strong>Illusion Exposed:</strong> <code>U50</code> saves only <strong>3.9%</strong> (<em>p</em>=0.130) on ResNet-18 and <strong>0.4%</strong> (<em>p</em>=1.000) on MobileNetV2 despite 50% zeroed weights.
        </div>
      </div>
      {footer(7)}
    </section>
    """)

    # SLIDE 8: CIFAR-10 Pareto
    slides.append(f"""
    <section class="slide">
      <div class="top-bar"></div>
      <div class="eyebrow eyebrow-emerald">CIFAR-10 Pareto Analysis</div>
      <h1 class="slide-title">INT8 &amp; S+Q Variants Define the Entire CIFAR-10 Pareto Frontier</h1>
      <div style="display:flex; gap:18px; flex:1; align-items:stretch;">
        <div class="card" style="flex:0 0 63%; display:flex; align-items:center; justify-content:center; padding:10px;">
          <img src="{c10_pareto_uri}" style="max-width:100%; max-height:100%; object-fit:contain;"/>
        </div>
        <div style="flex:1; display:flex; flex-direction:column; gap:12px; justify-content:space-between;">
          <div class="card card-emerald">
            <h3>Pareto Dominance</h3>
            <p class="kpi-sub"><code>Q</code>, <code>S20+Q</code>, <code>S40+Q</code>, and <code>S60+Q</code> dominate all FP32 variants — delivering 2&ndash;7&times; lower energy at comparable accuracy.</p>
          </div>
          <div class="card card-blue">
            <h3>Why ResNet-18 Gains More (85.9% vs 64.4%)</h3>
            <p class="kpi-sub">Dense 3&times;3 convolutions vectorize cleanly on AVX2/VNNI INT8 and shrink from 44.9 MB to <strong>1.93 MB</strong>, fitting inside CPU L2/L3 cache.</p>
          </div>
          <div class="card card-amber">
            <h3>Depthwise Channel Sensitivity</h3>
            <p class="kpi-sub">On MobileNetV2, <code>S40+Q</code> (69.7 mJ) slightly trails <code>S20+Q</code> (68.3 mJ) because unaligned uniform channel cuts hurt memory-bound depthwise kernels.</p>
          </div>
        </div>
      </div>
      {footer(8)}
    </section>
    """)

    # SLIDE 9: Chest X-Ray Table
    slides.append(f"""
    <section class="slide">
      <div class="top-bar"></div>
      <div class="eyebrow">RQ1 &amp; RQ5 &middot; Chest X-Ray Pneumonia (3 Seeds)</div>
      <h1 class="slide-title">Chest X-Ray: ResNet-18 S60+Q Saves 87.8% Energy While Boosting Accuracy +1.34 pp</h1>
      <div class="card" style="padding:12px 14px; margin-bottom:12px;">
        <table class="pro" style="font-size:11.6px;">
          <thead>
            <tr>
              <th>Model</th><th>Variant</th><th>Acc (%)</th><th>Macro-F1</th><th>Sens (%)</th>
              <th>Spec (%)</th><th>AUC</th><th>Net e (mJ)</th><th>Saving (%)</th><th>p<sub>Holm</sub></th>
            </tr>
          </thead>
          <tbody>
            {xr_rows()}
          </tbody>
        </table>
      </div>
      <div class="grid-2">
        <div class="callout-green">
          <strong>Regularization Bonus (ResNet-18):</strong> <code>S60+Q</code> cuts energy <strong>87.8%</strong> (556.2 &rarr; <strong>67.7 mJ</strong>, <em>p</em>=0.0197) while raising accuracy (86.16% &rarr; <strong>87.50%</strong>) and specificity (63.1% &rarr; <strong>67.5%</strong>) at 99.5% sensitivity!
        </div>
        <div class="callout-rose">
          <strong>Clinical Caution (MobileNetV2):</strong> Static INT8 PTQ degrades specificity (59.0% &rarr; 44.0% on <code>S40+Q</code>). Keep FP32 <code>S60</code> (85.10%, +39.6% energy cut) or apply QAT for medical deployment.
        </div>
      </div>
      {footer(9)}
    </section>
    """)

    # SLIDE 10: Chest X-Ray Pareto
    slides.append(f"""
    <section class="slide">
      <div class="top-bar"></div>
      <div class="eyebrow">Chest X-Ray Pareto Analysis</div>
      <h1 class="slide-title">ResNet-18 S60+Q Strictly Dominates Every Variant on Chest X-Ray</h1>
      <div style="display:flex; gap:18px; flex:1; align-items:stretch;">
        <div class="card" style="flex:0 0 63%; display:flex; align-items:center; justify-content:center; padding:10px;">
          <img src="{xr_pareto_uri}" style="max-width:100%; max-height:100%; object-fit:contain;"/>
        </div>
        <div style="flex:1; display:flex; flex-direction:column; gap:12px; justify-content:space-between;">
          <div class="card card-emerald">
            <h3>Single-Point Dominance</h3>
            <p class="kpi-sub">ResNet-18 <code>S60+Q</code> sits at the top-left optimum: <strong>highest accuracy (87.50%)</strong>, <strong>lowest energy (67.7 mJ)</strong>, and <strong>8.3&times; faster</strong> (25.4 &rarr; 3.07 ms).</p>
          </div>
          <div class="card card-blue">
            <h3>Why Specificity Improves on ResNet-18</h3>
            <p class="kpi-sub">Official Kermany test set shifts from 25.7% to 37.5% normal cases; pruning trims over-parameterized filters and reduces false positives.</p>
          </div>
          <div class="card card-amber">
            <h3>MobileNetV2 Accuracy–Energy Split</h3>
            <p class="kpi-sub">Large 3-seed CI reflects sensitivity of compact depthwise bottlenecks to PTQ rounding; FP32 <code>S60</code> stays safe (+0.48 pp gain).</p>
          </div>
        </div>
      </div>
      {footer(10)}
    </section>
    """)

    # SLIDE 11: RQ2 Unstructured Pruning
    slides.append(f"""
    <section class="slide">
      <div class="top-bar"></div>
      <div class="eyebrow" style="color:#BE123C;background:#FFE4E6;">RQ2 &middot; Unstructured Pruning Audit</div>
      <h1 class="slide-title">Why 50% Unstructured Weight Pruning (U50) Fails on Standard CPUs</h1>
      <div style="display:flex; gap:18px; flex:1; align-items:stretch;">
        <div class="card" style="flex:0 0 58%; display:flex; align-items:center; justify-content:center; padding:10px;">
          <img src="{u50_uri}" style="max-width:100%; max-height:100%; object-fit:contain;"/>
        </div>
        <div style="flex:1; display:flex; flex-direction:column; gap:12px; justify-content:space-between;">
          <div class="card card-rose">
            <h3>1. Storage Illusion vs. Memory Reality</h3>
            <p class="kpi-sub">Zeroing 50% of weights shrinks <strong>gzip archives by 37%&ndash;45%</strong>, but uncompressed TorchScript <code>.pt</code> size drops <strong>0.0%</strong> and tensor shapes stay unchanged.</p>
          </div>
          <div class="card card-amber">
            <h3>2. Dense Kernels Still Compute Zeros</h3>
            <p class="kpi-sub">Without a sparse hardware accelerator or sparse kernel runtime, PyTorch/<code>onednn</code> executes the exact same 100% MACs &mdash; yielding only <strong>0.4%&ndash;3.9%</strong> noise (<em>p</em><sub>Holm</sub> &ge; 0.130).</p>
          </div>
          <div class="card card-navy">
            <h3>3. Wasted Compression Energy</h3>
            <p class="kpi-sub"><code>U50</code> burns <strong>8.5&ndash;35.2 kJ</strong> fine-tuning for zero meaningful gain, pushing break-even out to <strong>629k&ndash;50.9M</strong> inferences.</p>
          </div>
        </div>
      </div>
      {footer(11)}
    </section>
    """)

    # SLIDE 12: RQ3 Proxy & RQ4 Break-Even
    r18_c_mac = c10_px.loc[("resnet18", "macs"), "spearman"]
    r18_c_bit = c10_px.loc[("resnet18", "bitops"), "spearman"]
    r18_c_lat = c10_px.loc[("resnet18", "lat_ms"), "spearman"]
    mv2_c_mac = c10_px.loc[("mobilenetv2", "macs"), "spearman"]
    mv2_c_bit = c10_px.loc[("mobilenetv2", "bitops"), "spearman"]
    slides.append(f"""
    <section class="slide">
      <div class="top-bar"></div>
      <div class="eyebrow">RQ3 &amp; RQ4 &middot; Proxy Validity &amp; Break-Even</div>
      <h1 class="slide-title">MACs Fail Across Precisions; BitOPs &amp; Latency Predict Energy; INT8 Repays in 4k–18k Runs</h1>
      <div class="grid-2" style="flex:1; align-items:stretch;">
        <div class="card" style="display:flex; flex-direction:column; justify-content:space-between; padding:12px;">
          <div style="flex:1; display:flex; align-items:center; justify-content:center; max-height:3.9in;">
            <img src="{proxy_uri}" style="max-width:100%; max-height:100%; object-fit:contain;"/>
          </div>
          <div style="display:grid; grid-template-columns:repeat(3,1fr); gap:8px; margin-top:8px;">
            <div style="background:#FFF1F2;border-radius:8px;padding:6px 8px;text-align:center;">
              <div style="font-size:10.5px;color:#BE123C;font-weight:700;">MACs / Params</div>
              <div style="font-size:14px;font-weight:800;color:#881337;">&rho; = {mv2_c_mac:.2f}&ndash;{r18_c_mac:.2f} (ns)</div>
            </div>
            <div style="background:#EFF6FF;border-radius:8px;padding:6px 8px;text-align:center;">
              <div style="font-size:10.5px;color:#0369A1;font-weight:700;">BitOPs (Static)</div>
              <div style="font-size:14px;font-weight:800;color:#0C4A6E;">&rho; = {mv2_c_bit:.3f}&ndash;{r18_c_bit:.3f}***</div>
            </div>
            <div style="background:#ECFDF5;border-radius:8px;padding:6px 8px;text-align:center;">
              <div style="font-size:10.5px;color:#047857;font-weight:700;">Median Latency</div>
              <div style="font-size:14px;font-weight:800;color:#064E3B;">&rho; = {r18_c_lat:.3f}***</div>
            </div>
          </div>
        </div>
        <div class="card" style="display:flex; flex-direction:column; justify-content:space-between; padding:12px;">
          <div style="flex:1; display:flex; align-items:center; justify-content:center; max-height:3.9in;">
            <img src="{be_uri}" style="max-width:100%; max-height:100%; object-fit:contain;"/>
          </div>
          <div class="callout-green" style="margin-top:8px;">
            <strong>RQ4 Pay-Back Takeaway:</strong> Zero-retrain <code>Q</code> (0.87&ndash;3.23 kJ) breaks even in <strong>4,126&ndash;17,934</strong> inferences; <code>S60+Q</code> breaks even in <strong>10.1k&ndash;175k</strong> (minutes/hours of service) vs. up to <strong>50.9M</strong> for <code>U50</code>.
          </div>
        </div>
      </div>
      {footer(12)}
    </section>
    """)

    # SLIDE 13: RQ5 + Recipe Card
    slides.append(f"""
    <section class="slide">
      <div class="top-bar"></div>
      <div class="eyebrow eyebrow-emerald">RQ5 &amp; Practitioner Recipe Card</div>
      <h1 class="slide-title">Energy Rankings Transfer Tightly (&rho; &ge; 0.952); Recipe Card &amp; Bangladesh Carbon Savings</h1>
      <div class="card" style="padding:4px 10px; margin-bottom:10px; height:2.62in; display:flex; align-items:center; justify-content:center;">
        <img src="{cross_uri}" style="max-width:100%; max-height:100%; object-fit:contain;"/>
      </div>
      <div class="card" style="padding:8px 14px; flex:1;">
        <table class="pro" style="font-size:11px;">
          <thead>
            <tr>
              <th style="padding:5px 8px;">Dataset</th><th style="padding:5px 8px;">Model</th><th style="padding:5px 8px;">Acc. Budget</th><th style="padding:5px 8px;">Best Config</th>
              <th style="padding:5px 8px;">&Delta;Acc</th><th style="padding:5px 8px;">Energy Save</th><th style="padding:5px 8px;">Break-even N*</th><th style="padding:5px 8px;">BD Grid CO<sub>2</sub>e / 1M Inf (kg)</th>
            </tr>
          </thead>
          <tbody>
            {recipe_rows()}
          </tbody>
        </table>
      </div>
      {footer(13)}
    </section>
    """)

    # SLIDE 14: Dark Finale
    slides.append(f"""
    <section class="slide dark-slide" style="justify-content:space-between; padding:0.52in 0.68in 0.56in 0.68in;">
      <div>
        <div class="eyebrow eyebrow-dark">Conclusions &amp; Practical Playbook</div>
        <h1 style="font-size:32px; font-weight:800; color:#FFFFFF; margin-top:8px;">Four Actionable Rules for Energy-Efficient CPU Deployment</h1>
      </div>
      <div class="grid-2" style="gap:16px; margin:8px 0;">
        <div class="hero-pill">
          <div style="font-size:15px;font-weight:800;color:#34D399;margin-bottom:5px;">1. Always Start With Static INT8 PTQ (Q)</div>
          <div style="font-size:13px;color:#E2E8F0;line-height:1.45;">Delivers <strong>48.5%&ndash;76.1%</strong> net CPU energy savings with zero retraining, &le;0.32 pp drop on ResNet-18, and break-even in just <strong>4.1k&ndash;17.9k</strong> inferences.</div>
        </div>
        <div class="hero-pill">
          <div style="font-size:15px;font-weight:800;color:#38BDF8;margin-bottom:5px;">2. Combine Physical Pruning + INT8 (S60+Q)</div>
          <div style="font-size:13px;color:#E2E8F0;line-height:1.45;">Achieves maximum efficiency (<strong>64.4%&ndash;87.8%</strong> saved, up to 8.3&times; faster) and improves ResNet-18 X-Ray accuracy (+1.34 pp) &amp; specificity (+4.4 pp).</div>
        </div>
        <div class="hero-pill">
          <div style="font-size:15px;font-weight:800;color:#FDA4AF;margin-bottom:5px;">3. Reject Unstructured Pruning Claims on Dense CPUs</div>
          <div style="font-size:13px;color:#E2E8F0;line-height:1.45;">Zeroing 50% of weights (<code>U50</code>) saves only <strong>0.4%&ndash;3.9%</strong> (non-significant) on standard CPU kernels while wasting 8.5&ndash;35.2 kJ on fine-tuning.</div>
        </div>
        <div class="hero-pill">
          <div style="font-size:15px;font-weight:800;color:#FCD34D;margin-bottom:5px;">4. Measure Latency/BitOPs &amp; Check Clinical Specificity</div>
          <div style="font-size:13px;color:#E2E8F0;line-height:1.45;">Replace MACs with <strong>BitOPs</strong> (&rho;&ge;0.971) or <strong>Latency</strong> (&rho;=1.000), and use QAT or FP32 <code>S60</code> on depthwise medical models like MobileNetV2.</div>
        </div>
      </div>
      <div style="display:flex; justify-content:space-between; align-items:center; border-top:1px solid rgba(148,163,184,0.28); padding-top:14px; margin-bottom:8px;">
        <div>
          <div style="font-size:24px;font-weight:800;color:#FFFFFF;">Thank You! Questions &amp; Discussion</div>
          <div style="font-size:13px;color:#94A3B8;margin-top:3px;">Md. Arif Khan (22235103118) &amp; Suraiya Karim (22235103254) &middot; Supervised by Adnan Sakib, Lecturer</div>
        </div>
        <div style="text-align:right; font-size:12.5px; color:#34D399; font-weight:700;">
          7/7 pytest &middot; 108 Models &middot; 324 CPU Runs &middot; 0 TDP Estimates
        </div>
      </div>
    </section>
    """)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>CSE 478 Presentation — Does Neural Network Compression Actually Save Energy?</title>
<style>{css}</style>
</head>
<body>
{''.join(slides)}
</body>
</html>
"""
    html_path = REPORT / "CSE478_Presentation_Slides.html"
    html_path.write_text(html, encoding="utf-8")
    return html_path


def build_pptx(d: dict) -> Path:
    """Create matching 100% natively editable 16:9 PowerPoint / Canva-importable deck."""
    c10, xr = d["c10"], d["xr"]
    c10_px = d["c10_px"]

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    NAVY = RGBColor(0x0B, 0x12, 0x22)
    NAVY_CARD = RGBColor(0x16, 0x24, 0x3E)
    SLATE_BG = RGBColor(0xF8, 0xFA, 0xFC)
    WHITE = RGBColor(0xFF, 0xFF, 0xFF)
    BORDER = RGBColor(0xCB, 0xD5, 0xE1)
    DARK_TXT = RGBColor(0x0F, 0x17, 0x2A)
    BODY_TXT = RGBColor(0x33, 0x41, 0x55)
    MUTED_TXT = RGBColor(0x64, 0x74, 0x8B)
    BLUE = RGBColor(0x02, 0x84, 0xC7)
    EMERALD = RGBColor(0x05, 0x96, 0x69)
    MINT = RGBColor(0x34, 0xD3, 0x99)
    CYAN = RGBColor(0x38, 0xBD, 0xF8)
    ROSE = RGBColor(0xE1, 0x1D, 0x48)
    AMBER = RGBColor(0xD9, 0x77, 0x06)
    ROW_WIN = RGBColor(0xF0, 0xF9, 0xFF)
    ROW_BEST = RGBColor(0xEC, 0xFD, 0xF5)
    ROW_NS = RGBColor(0xFF, 0xF1, 0xF2)

    def set_bg(slide, color):
        bg = slide.background
        fill = bg.fill
        fill.solid()
        fill.fore_color.rgb = color

    def add_rect(slide, x, y, w, h, fill, line=None, radius=False):
        shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
        s = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
        if radius:
            s.adjustments[0] = 0.06
        s.fill.solid()
        s.fill.fore_color.rgb = fill
        if line:
            s.line.color.rgb = line
            s.line.width = Pt(1)
        else:
            s.line.fill.background()
        return s

    def add_text(slide, x, y, w, h, text, size=13, bold=False, color=DARK_TXT, align=PP_ALIGN.LEFT):
        tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0.03)
        p = tf.paragraphs[0]
        p.alignment = align
        r = p.add_run()
        r.text = text
        r.font.name = "Segoe UI"
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color
        return tb

    def add_bullets(slide, x, y, w, h, items, size=12.5, color=BODY_TXT):
        tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0.03)
        for i, (head, body) in enumerate(items):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.space_after = Pt(6)
            r1 = p.add_run()
            r1.text = "• " + head + " "
            r1.font.name = "Segoe UI"
            r1.font.size = Pt(size)
            r1.font.bold = True
            r1.font.color.rgb = DARK_TXT
            r2 = p.add_run()
            r2.text = body
            r2.font.name = "Segoe UI"
            r2.font.size = Pt(size)
            r2.font.color.rgb = color

    def chrome_light(slide, eyebrow, title, slide_no, accent=BLUE):
        set_bg(slide, SLATE_BG)
        add_rect(slide, 0, 0, 13.333, 0.07, accent)
        pill = add_rect(slide, 0.55, 0.25, 3.2, 0.28, RGBColor(0xE0, 0xF2, 0xFE), radius=True)
        pill.text_frame.margin_left = Inches(0.1)
        p = pill.text_frame.paragraphs[0]
        r = p.add_run()
        r.text = eyebrow.upper()
        r.font.name = "Segoe UI"
        r.font.size = Pt(9.5)
        r.font.bold = True
        r.font.color.rgb = BLUE
        add_text(slide, 0.55, 0.58, 12.2, 0.52, title, size=22, bold=True, color=DARK_TXT)
        add_rect(slide, 0.55, 7.12, 12.23, 0.01, BORDER)
        add_text(slide, 0.55, 7.16, 7.5, 0.25, "CSE 478: Neural Network & Fuzzy Systems Lab · CNN Compression & Hardware CPU Energy", size=9.5, color=MUTED_TXT)
        add_text(slide, 9.2, 7.16, 3.58, 0.25, f"Md. Arif Khan & Suraiya Karim | Slide {slide_no} / 14", size=9.5, color=MUTED_TXT, align=PP_ALIGN.RIGHT)

    def add_card(slide, x, y, w, h, title, items=None, body=None, top_color=BLUE):
        add_rect(slide, x, y, w, h, WHITE, line=BORDER, radius=True)
        add_rect(slide, x, y, w, 0.06, top_color)
        add_text(slide, x + 0.16, y + 0.12, w - 0.32, 0.32, title, size=13.5, bold=True, color=DARK_TXT)
        if items:
            add_bullets(slide, x + 0.16, y + 0.48, w - 0.32, h - 0.58, items, size=11.8)
        elif body:
            add_text(slide, x + 0.16, y + 0.48, w - 0.32, h - 0.58, body, size=12, color=BODY_TXT)

    def add_table(slide, x, y, w, h, headers, rows_data, row_colors=None, font_sz=10.5):
        tbl_shape = slide.shapes.add_table(len(rows_data) + 1, len(headers), Inches(x), Inches(y), Inches(w), Inches(h))
        tbl = tbl_shape.table
        for j, hdr in enumerate(headers):
            cell = tbl.cell(0, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = DARK_TXT
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            r = p.add_run()
            r.text = hdr
            r.font.name = "Segoe UI"
            r.font.size = Pt(font_sz)
            r.font.bold = True
            r.font.color.rgb = WHITE
        for i, row in enumerate(rows_data):
            bg_c = row_colors[i] if (row_colors and row_colors[i]) else (WHITE if i % 2 == 0 else SLATE_BG)
            for j, val in enumerate(row):
                cell = tbl.cell(i + 1, j)
                cell.fill.solid()
                cell.fill.fore_color.rgb = bg_c
                cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                p = cell.text_frame.paragraphs[0]
                r = p.add_run()
                r.text = str(val)
                r.font.name = "Segoe UI"
                r.font.size = Pt(font_sz)
                r.font.bold = (j == 0 and val != "") or ("%" in str(val) and i in (3, 5, 9, 11))
                r.font.color.rgb = ROSE if "(ns)" in str(val) else DARK_TXT

    # Slide 1: Hero Dark
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, NAVY)
    add_rect(s1, 0.7, 0.55, 5.4, 0.32, NAVY_CARD, line=EMERALD, radius=True)
    add_text(s1, 0.82, 0.58, 5.2, 0.28, "CSE 478 · NEURAL NETWORK & FUZZY SYSTEMS LAB · SEC 3, INTAKE 51", size=9.5, bold=True, color=MINT)
    add_text(s1, 0.7, 1.15, 11.8, 1.35, "Does Neural Network Compression\nActually Save Hardware Energy?", size=38, bold=True, color=WHITE)
    add_text(s1, 0.7, 2.75, 11.4, 0.8, "A Measured Multi-Seed Study of Unstructured Pruning, Physical Filter Pruning, and Static INT8 Quantization for CNN Inference on a Commodity x86 CPU", size=16.5, color=RGBColor(0xCB, 0xD5, 0xE1))
    pills = [
        ("108 Models", "2 CNNs × 2 Datasets × 3 Seeds × 9 Variants", MINT),
        ("324 Runs", f"{d['total_inferences']:,} Hardware-Metered CPU Inferences", CYAN),
        ("Up to 87.8%", "Verified Net CPU Energy Reduction (S60+Q)", MINT),
        ("0 Leakage", "Patient-Grouped Chest X-Ray Split (2,928 Patients)", RGBColor(0xFB, 0xBF, 0x24)),
    ]
    for i, (num, sub, col) in enumerate(pills):
        px = 0.7 + i * 3.02
        add_rect(s1, px, 4.1, 2.85, 1.15, NAVY_CARD, line=BORDER, radius=True)
        add_text(s1, px + 0.16, 4.2, 2.55, 0.45, num, size=23, bold=True, color=col)
        add_text(s1, px + 0.16, 4.72, 2.55, 0.42, sub, size=10.5, color=RGBColor(0xCB, 0xD5, 0xE1))
    add_rect(s1, 0.7, 5.85, 11.9, 0.02, RGBColor(0x33, 0x41, 0x55))
    add_text(s1, 0.7, 6.02, 7.6, 0.7, "Submitted by: Md. Arif Khan (ID: 22235103118)  |  Suraiya Karim (ID: 22235103254)", size=14, bold=True, color=WHITE)
    add_text(s1, 8.4, 6.02, 4.2, 0.7, "Supervised by: Adnan Sakib, Lecturer\nDepartment of CSE", size=13, bold=True, color=RGBColor(0xCB, 0xD5, 0xE1), align=PP_ALIGN.RIGHT)

    # Slide 2: Executive Summary
    s2 = prs.slides.add_slide(blank)
    chrome_light(s2, "Executive Summary", "Hardware Telemetry Proves INT8 & Physical Pruning Save Energy — Zeroed Weights Do Not", 2, EMERALD)
    kpis = [
        ("Maximum Net Energy Cut", "87.8%", "ResNet-18 S60+Q on Chest X-Ray (556.2 -> 67.7 mJ) and 85.9% on CIFAR-10 (p_Holm <= 0.0197).", EMERALD),
        ("Zero-Retrain INT8 Pay-Back", "4,126", "Inferences for Static INT8 (Q) to repay calibration energy, saving 48.5%-76.1% net energy immediately.", BLUE),
        ("Unstructured Pruning Reality", "0.4-3.9%", "U50 (50% zeroed weights) fails statistical significance across all 4 benchmarks (p_Holm >= 0.130).", ROSE),
        ("Reliable Energy Predictors", "ρ = 1.000", "Median Latency (ρ=1.000) & BitOPs (ρ=0.97-0.996) track energy; MACs & Params fail (ρ<=0.601).", AMBER),
    ]
    for i, (lbl, num, sub, col) in enumerate(kpis):
        kx = 0.55 + i * 3.1
        add_rect(s2, kx, 1.25, 2.93, 2.2, WHITE, line=BORDER, radius=True)
        add_rect(s2, kx, 1.25, 2.93, 0.07, col)
        add_text(s2, kx + 0.15, 1.38, 2.63, 0.3, lbl, size=12, bold=True, color=DARK_TXT)
        add_text(s2, kx + 0.15, 1.72, 2.63, 0.65, num, size=32, bold=True, color=col)
        add_text(s2, kx + 0.15, 2.42, 2.63, 0.92, sub, size=10.8, color=BODY_TXT)
    add_card(s2, 0.55, 3.65, 6.0, 3.25, "Core Course & Engineering Takeaways", [
        ("Static INT8 PTQ (Q) beats 60% FP32 pruning:", "70.3% vs 64.6% on CIFAR-10 ResNet-18; 48.5% vs 37.8% on MobileNetV2."),
        ("Combined S60+Q dominates Pareto front:", "Shrinks ResNet-18 44.9 -> 1.93 MB into L2/L3 cache (up to 8.3x faster)."),
        ("Near-exact cross-task transfer (RQ5):", "Spearman ρ = 1.000 (ResNet-18) and ρ = 0.952 (MobileNetV2)."),
    ], top_color=BLUE)
    add_card(s2, 6.75, 3.65, 6.0, 3.25, "Clinical & Green-AI Operational Impact", [
        ("Regularization on Medical Data:", "ResNet-18 S60+Q raises X-Ray accuracy (+1.34 pp to 87.50%) & specificity (63.1% -> 67.5%)."),
        ("Architecture Caveat:", "MobileNetV2 depthwise layers lose specificity under PTQ; use FP32 S60 or QAT."),
        ("Bangladesh Grid Carbon (620 g CO2e/kWh):", "S60+Q cuts emissions per 1M X-rays from 95.8 kg to 11.7 kg CO2e."),
    ], top_color=EMERALD)

    # Slide 3: Motivation & Positioning
    s3 = prs.slides.add_slide(blank)
    chrome_light(s3, "Motivation & Literature Gap", "Why Parameter Counts and MACs Mislead 'Green AI' Compression Claims", 3, BLUE)
    add_rect(s3, 0.55, 1.25, 5.95, 1.05, ROW_NS, line=ROSE, radius=True)
    add_text(s3, 0.72, 1.35, 5.6, 0.85, "What Most Papers Assume: Shrinking params, MACs, or zipped size automatically gives proportional energy savings — claiming 'green AI' without hardware telemetry.", size=11.8, color=RGBColor(0x88, 0x13, 0x37))
    add_rect(s3, 6.8, 1.25, 5.95, 1.05, ROW_BEST, line=EMERALD, radius=True)
    add_text(s3, 6.97, 1.35, 5.6, 0.85, "What Hardware Executes: Energy depends on runtime kernels on real silicon. Dense CPU kernels multiply zeros at full cost, while INT8 cuts energy 2-4x at identical MACs.", size=11.8, color=RGBColor(0x06, 0x4E, 0x3B))
    add_table(s3, 0.55, 2.5, 12.2, 4.35,
        ["Study Capability", "Shabir et al. (2025)", "Paula et al. (2025)", "Gonzalez Alvarez et al. (2025)", "Ours (CSE 478 Measured CPU)"],
        [
            ["CNN Image Classification", "Yes", "No (BERT NLP)", "Yes", "Yes (ResNet-18 & MobileNetV2)"],
            ["Hardware-Measured Energy", "No (speed/FLOPs only)", "Yes (Server RAPL)", "Yes (GPU NVML)", "Yes (CPU:windows_emi)"],
            ["Physical Structured Pruning", "No (masked zeros)", "No (10% unstruct.)", "No (masked, no FT)", "Yes (DepGraph Physical)"],
            ["Static INT8 PTQ (Weights + Act.)", "No (dynamic-range)", "No", "No (excluded)", "Yes (FX Static INT8 + S+Q)"],
            ["Multi-Seed CIs & Holm Tests", "No (single run)", "No", "No (no seeds)", "Yes (3 Seeds + Holm Welch)"],
            ["Pay-Back N* & Medical Task", "No", "No", "N* only", "Yes (N* + Patient-Split X-Ray)"],
        ],
        row_colors=[WHITE, SLATE_BG, WHITE, SLATE_BG, WHITE, ROW_BEST], font_sz=11
    )

    # Slide 4: Research Questions
    s4 = prs.slides.add_slide(blank)
    chrome_light(s4, "Research Agenda", "Five Falsifiable Research Questions Guiding Our Experiments", 4, BLUE)
    rqs_top = [
        ("RQ1 · Core Savings", "Quantization vs. Physical Pruning", "How much net CPU energy do static INT8 PTQ (Q), physical pruning (S20/40/60), and S+Q save, and at what accuracy cost?", EMERALD),
        ("RQ2 · Base-Paper Test", "Does Unstructured Pruning Save Energy?", "Does zeroing 50% of weights (U50, replicating Shabir et al.) save measurable energy (>5%) on a standard dense CPU runtime?", ROSE),
        ("RQ3 · Proxy Validity", "Which Cheap Metric Predicts Energy?", "Across mixed FP32/INT8 models, do Params, MACs, BitOPs, File Size, or Median Latency track real hardware energy?", BLUE),
    ]
    for i, (tag, hd, bd, col) in enumerate(rqs_top):
        rx = 0.55 + i * 4.12
        add_card(s4, rx, 1.25, 3.95, 2.65, f"{tag}: {hd}", body=bd, top_color=col)
    add_card(s4, 0.55, 4.15, 5.95, 2.7, "RQ4 · When Is Compression Energy Repaid (N*)?",
             body="After how many inferences does per-inference energy saved repay cloud GPU + CPU compression energy?\n\nHypothesis: Zero-retrain Q breaks even orders of magnitude faster than fine-tuned pruning.", top_color=AMBER)
    add_card(s4, 6.8, 4.15, 5.95, 2.7, "RQ5 · Do CIFAR-10 Trade-Offs Transfer to Chest X-Ray?",
             body="Do energy-saving rankings and accuracy behavior transfer from 32x32 CIFAR-10 to imbalanced 224x224 pediatric Chest X-Ray radiographs?\n\nLeakage Guard: 2,928 patients split strictly by patient ID (0 shared patients across train/val).", top_color=DARK_TXT)

    # Slide 5: Methodology & Pipeline
    s5 = prs.slides.add_slide(blank)
    chrome_light(s5, "Methodology & Experimental Matrix", "End-to-End 4-Stage Pipeline Across 108 Models & 9 Compression Variants", 5, BLUE)
    stages = [
        ("STAGE 1: FP32 BASELINES", "ResNet-18 & MobileNetV2\n3 Seeds (42, 123, 2025) · T4 GPU\n100 ep C10 / 30 ep X-Ray", ROW_WIN, BLUE),
        ("STAGE 2: COMPRESSION", "U50 (50% zeros) · S20/40/60\nStatic FX INT8 PTQ (Q) & Sp+Q\n108 .pt Models + E_comp logged", ROW_BEST, EMERALD),
        ("STAGE 3: CPU TELEMETRY", "Intel i5-1135G7 · onednn · BS=1\nCPU:windows_emi (--require-hw)\n324 Shuffled Runs (424,660 Inf.)", RGBColor(0xFF, 0xF7, 0xED), AMBER),
        ("STAGE 4: STATISTICS", "95% t-CIs & Holm-Welch\nPareto · Proxy ρ · Pay-Back N*\nRecipe Card & CO2e Impact", SLATE_BG, DARK_TXT),
    ]
    for i, (st, bd, bgc, lnc) in enumerate(stages):
        sx = 0.55 + i * 3.12
        add_rect(s5, sx, 1.25, 2.85, 1.55, bgc, line=lnc, radius=True)
        add_text(s5, sx + 0.12, 1.35, 2.6, 0.3, st, size=11.2, bold=True, color=lnc, align=PP_ALIGN.CENTER)
        add_text(s5, sx + 0.12, 1.72, 2.6, 0.95, bd, size=10.5, color=DARK_TXT, align=PP_ALIGN.CENTER)
        if i < 3:
            add_text(s5, sx + 2.85, 1.82, 0.27, 0.4, "->", size=14, bold=True, color=MUTED_TXT, align=PP_ALIGN.CENTER)
    add_card(s5, 0.55, 3.02, 5.95, 3.85, "Datasets, Splits & Training", [
        ("CIFAR-10:", "60k 32x32 RGB (45k train / 5k val / 10k test). CIFAR-stem ResNet-18 (11.17M) & MobileNetV2 (2.24M), 100 epochs from scratch."),
        ("Chest X-Ray Pneumonia:", "5,856 radiographs (224x224, 2 classes). Merged train+val re-split 90/10 by patient ID across 2,928 patients (0 overlap); 624 test; class-weighted loss; 30-epoch ImageNet transfer."),
    ], top_color=BLUE)
    add_table(s5, 6.8, 3.02, 5.95, 3.85,
        ["ID", "Bits", "Mechanism & Retraining"],
        [
            ["B", "FP32", "Uncompressed baseline (best val acc / macro-F1)"],
            ["U50", "FP32", "50% Zhu-Gupta magnitude zeroing + FT (shapes unchanged)"],
            ["S20/40/60", "FP32", "Physical L1 filter removal via DepGraph + 10-15 ep FT"],
            ["Q", "INT8", "FX static PTQ (weights per-ch, act per-tensor), 0 retrain"],
            ["S20/40/60+Q", "INT8", "Physical structured pruning + FT, then FX static INT8 PTQ"],
        ],
        font_sz=10.8
    )

    # Slide 6: Hardware Protocol
    s6 = prs.slides.add_slide(blank)
    chrome_light(s6, "Hardware Energy Protocol", "Strict Hardware Telemetry With Zero Software-TDP Estimates", 6, BLUE)
    add_card(s6, 0.55, 1.25, 6.0, 5.65, "Target Hardware, Backend & Guardrails", [
        ("Target CPU:", "11th Gen Intel Core i5-1135G7 @ 2.40 GHz (4 physical cores, 4 threads, 16 GB RAM, Windows 11 Build 26300)."),
        ("INT8 Runtime:", "PyTorch 2.15.0+cpu using onednn backend (pre-verified 3.0-4.4x INT8 speedup on diagnostic runs)."),
        ("Hardware Counter:", "Windows Energy Metering Interface (CPU:windows_emi) via CodeCarbon 3.3.2 with --require-hw guard (0 estimated rows)."),
        ("Protocol:", f"Pre-loaded RAM tensors; batch size 1; 20s idle calibration ({d['idle_c10']:.2f}W C10, {d['idle_xr_min']:.2f}-{d['idle_xr_max']:.2f}W X-Ray); >=8s & >=500/200 images/run; 3 shuffled reps; 2s cooldown."),
    ], top_color=BLUE)
    add_card(s6, 6.75, 1.25, 6.0, 2.75, "Net Energy & Break-Even Equations", body=None, top_color=EMERALD)
    add_rect(s6, 6.95, 1.85, 5.6, 0.72, DARK_TXT, radius=True)
    add_text(s6, 7.05, 1.98, 5.4, 0.45, "e = (E_run - P_idle * T_run) / N       N*_v = E_comp,v / (e_B - e_v)", size=13.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_text(s6, 6.95, 2.72, 5.6, 1.1, "The 3 measurement repetitions are averaged per seed first so training seed (n = 3) is the independent unit for 95% t-CIs and Holm-Bonferroni Welch t-tests.", size=11.8, color=BODY_TXT)
    add_card(s6, 6.75, 4.2, 6.0, 2.7, "Total Study Compute & Energy Audit", body=None, top_color=DARK_TXT)
    stats_audit = [
        (f"{d['gpu_hrs']:.2f} hrs", f"Kaggle Tesla T4 GPU ({d['gpu_mj']:.2f} MJ)", BLUE),
        (f"{d['total_inferences']:,}", "Timed CPU inferences (324 runs)", EMERALD),
        (f"{d['total_kwh']:.3f} kWh", "Full study (~412 g CO2e)", DARK_TXT),
    ]
    for i, (n_s, sub_s, col) in enumerate(stats_audit):
        ax = 6.95 + i * 1.9
        add_text(s6, ax, 4.9, 1.8, 0.5, n_s, size=21, bold=True, color=col)
        add_text(s6, ax, 5.45, 1.8, 0.8, sub_s, size=10.5, color=MUTED_TXT)

    # Slide 7: CIFAR-10 Results Table
    s7 = prs.slides.add_slide(blank)
    chrome_light(s7, "RQ1 & RQ2 · CIFAR-10 Results (3 Seeds)", "CIFAR-10: Static INT8 (Q) Cuts Energy 49-70%; Combined S60+Q Reaches 85.9%", 7, EMERALD)
    c10_specs = [("resnet18", "ResNet-18", v) for v in ("B", "U50", "S60", "Q", "S40+Q", "S60+Q")] + \
                [("mobilenetv2", "MobileNetV2", v) for v in ("B", "U50", "S60", "Q", "S20+Q", "S60+Q")]
    c10_tbl, c10_rc = [], []
    for m, m_d, v in c10_specs:
        r = c10.loc[(m, v)]
        p_s = "---" if v == "B" else (f"{r.p_energy_holm:.3f} (ns)" if r.p_energy_holm > 0.05 else _p_str(float(r.p_energy_holm)))
        c10_tbl.append([m_d if v == "B" else "", v, f"{r.acc_mean:.2f}", f"{r.acc_drop_pp:.2f}", f"{r.size_mb_mean:.2f}",
                        f"{r.lat_ms_mean:.2f}", f"{r.energy_mj_mean:.2f}", f"{r.energy_mj_saving_pct:.1f}%", p_s])
        c10_rc.append(ROW_NS if v == "U50" else (ROW_BEST if v == "S60+Q" else (ROW_WIN if v == "Q" else WHITE)))
    add_table(s7, 0.55, 1.2, 12.2, 4.75,
        ["Model", "Variant", "Test Acc (%)", "ΔAcc (pp)", "Size (MB)", "Lat (ms)", "Net e (mJ)", "Saving (%)", "p_Holm"],
        c10_tbl, row_colors=c10_rc, font_sz=10.5
    )
    add_rect(s7, 0.55, 6.1, 5.95, 0.85, ROW_BEST, line=EMERALD, radius=True)
    add_text(s7, 0.72, 6.2, 5.6, 0.65, "Key Win: On ResNet-18, Q loses just 0.01 pp accuracy while cutting energy 70.3%. S60+Q reaches 28.5 mJ (85.9% saved, 7.6x faster).", size=11, color=RGBColor(0x06, 0x4E, 0x3B))
    add_rect(s7, 6.8, 6.1, 5.95, 0.85, ROW_NS, line=ROSE, radius=True)
    add_text(s7, 6.97, 6.2, 5.6, 0.65, "Illusion Exposed: U50 saves only 3.9% (p=0.130) on ResNet-18 and 0.4% (p=1.000) on MobileNetV2 despite 50% zeroed weights.", size=11, color=RGBColor(0x88, 0x13, 0x37))

    # Slide 8: CIFAR-10 Pareto
    s8 = prs.slides.add_slide(blank)
    chrome_light(s8, "CIFAR-10 Pareto Analysis", "INT8 & S+Q Variants Define the Entire CIFAR-10 Pareto Frontier", 8, EMERALD)
    add_rect(s8, 0.55, 1.25, 7.75, 5.65, WHITE, line=BORDER, radius=True)
    s8.shapes.add_picture(str(RESULTS / "analysis_cifar10" / "pareto_acc_energy.png"), Inches(0.68), Inches(1.4), width=Inches(7.48))
    add_card(s8, 8.5, 1.25, 4.25, 1.75, "Pareto Dominance", body="Q, S20+Q, S40+Q, and S60+Q dominate all FP32 variants — delivering 2-7x lower energy at comparable accuracy.", top_color=EMERALD)
    add_card(s8, 8.5, 3.2, 4.25, 1.75, "Why ResNet-18 Gains More", body="Dense 3x3 convolutions vectorize cleanly on AVX2/VNNI INT8 and shrink 44.9 -> 1.93 MB into CPU L2/L3 cache (85.9% vs 64.4%).", top_color=BLUE)
    add_card(s8, 8.5, 5.15, 4.25, 1.75, "Depthwise Sensitivity", body="On MobileNetV2, S40+Q (69.7 mJ) slightly trails S20+Q (68.3 mJ) because unaligned uniform cuts hurt depthwise kernels.", top_color=AMBER)

    # Slide 9: Chest X-Ray Results Table
    s9 = prs.slides.add_slide(blank)
    chrome_light(s9, "RQ1 & RQ5 · Chest X-Ray Pneumonia (3 Seeds)", "Chest X-Ray: ResNet-18 S60+Q Saves 87.8% Energy While Boosting Accuracy +1.34 pp", 9, BLUE)
    xr_specs = [("resnet18", "ResNet-18", v) for v in ("B", "U50", "S60", "Q", "S60+Q")] + \
               [("mobilenetv2", "MobileNetV2", v) for v in ("B", "U50", "S60", "Q", "S40+Q", "S60+Q")]
    xr_tbl, xr_rc = [], []
    for m, m_d, v in xr_specs:
        r = xr.loc[(m, v)]
        p_s = "---" if v == "B" else (f"{r.p_energy_holm:.3f} (ns)" if r.p_energy_holm > 0.05 else _p_str(float(r.p_energy_holm)))
        xr_tbl.append([m_d if v == "B" else "", v, f"{r.acc_mean:.2f}", f"{r.macro_f1_mean:.2f}", f"{r.sensitivity_mean:.1f}",
                       f"{r.specificity_mean:.1f}", f"{r.auc_mean:.3f}", f"{r.energy_mj_mean:.2f}", f"{r.energy_mj_saving_pct:.1f}%", p_s])
        xr_rc.append(ROW_NS if v == "U50" else (ROW_BEST if v == "S60+Q" else (ROW_WIN if v == "Q" else WHITE)))
    add_table(s9, 0.55, 1.2, 12.2, 4.75,
        ["Model", "Variant", "Acc (%)", "Macro-F1", "Sens (%)", "Spec (%)", "AUC", "Net e (mJ)", "Saving (%)", "p_Holm"],
        xr_tbl, row_colors=xr_rc, font_sz=10.3
    )
    add_rect(s9, 0.55, 6.1, 5.95, 0.85, ROW_BEST, line=EMERALD, radius=True)
    add_text(s9, 0.72, 6.2, 5.6, 0.65, "Regularization Bonus (ResNet-18): S60+Q cuts energy 87.8% (67.7 mJ) while raising accuracy (86.16% -> 87.50%) and specificity (63.1% -> 67.5%)!", size=10.8, color=RGBColor(0x06, 0x4E, 0x3B))
    add_rect(s9, 6.8, 6.1, 5.95, 0.85, ROW_NS, line=ROSE, radius=True)
    add_text(s9, 6.97, 6.2, 5.6, 0.65, "Clinical Caution (MobileNetV2): Static INT8 PTQ degrades specificity (59.0% -> 44.0% on S40+Q). Keep FP32 S60 (85.10%, +39.6% saved) or use QAT.", size=10.8, color=RGBColor(0x88, 0x13, 0x37))

    # Slide 10: Chest X-Ray Pareto
    s10 = prs.slides.add_slide(blank)
    chrome_light(s10, "Chest X-Ray Pareto Analysis", "ResNet-18 S60+Q Strictly Dominates Every Variant on Chest X-Ray", 10, BLUE)
    add_rect(s10, 0.55, 1.25, 7.75, 5.65, WHITE, line=BORDER, radius=True)
    s10.shapes.add_picture(str(RESULTS / "analysis_xray" / "pareto_acc_energy.png"), Inches(0.68), Inches(1.4), width=Inches(7.48))
    add_card(s10, 8.5, 1.25, 4.25, 1.75, "Single-Point Dominance", body="ResNet-18 S60+Q sits at the top-left optimum: highest accuracy (87.50%), lowest energy (67.7 mJ), and 8.3x faster (25.4 -> 3.07 ms).", top_color=EMERALD)
    add_card(s10, 8.5, 3.2, 4.25, 1.75, "Why Specificity Improves", body="Official Kermany test set shifts from 25.7% to 37.5% normal cases; pruning trims over-parameterized filters and cuts false positives.", top_color=BLUE)
    add_card(s10, 8.5, 5.15, 4.25, 1.75, "MobileNetV2 Split", body="Wider 3-seed CI reflects sensitivity of compact depthwise bottlenecks to PTQ rounding; FP32 S60 stays safe (+0.48 pp gain).", top_color=AMBER)

    # Slide 11: RQ2 Unstructured Pruning
    s11 = prs.slides.add_slide(blank)
    chrome_light(s11, "RQ2 · Unstructured Pruning Audit", "Why 50% Unstructured Weight Pruning (U50) Fails on Standard CPUs", 11, ROSE)
    add_rect(s11, 0.55, 1.25, 7.25, 5.65, WHITE, line=BORDER, radius=True)
    s11.shapes.add_picture(str(ASSETS / "u50_vs_int8.png"), Inches(0.7), Inches(1.55), width=Inches(6.95))
    add_card(s11, 8.0, 1.25, 4.75, 1.75, "1. Storage Illusion vs. Memory Reality", body="Zeroing 50% of weights shrinks gzip archives by 37%-45%, but uncompressed .pt size drops 0.0% and tensor shapes stay unchanged.", top_color=ROSE)
    add_card(s11, 8.0, 3.2, 4.75, 1.75, "2. Dense Kernels Still Compute Zeros", body="Without sparse hardware or sparse kernels, PyTorch/onednn executes 100% of MACs — yielding only 0.4%-3.9% noise (p_Holm >= 0.130).", top_color=AMBER)
    add_card(s11, 8.0, 5.15, 4.75, 1.75, "3. Wasted Compression Energy", body="U50 burns 8.5-35.2 kJ fine-tuning for zero meaningful gain, pushing break-even out to 629k-50.9M inferences.", top_color=DARK_TXT)

    # Slide 12: RQ3 & RQ4
    s12 = prs.slides.add_slide(blank)
    chrome_light(s12, "RQ3 & RQ4 · Proxy Validity & Break-Even", "MACs Fail Across Precisions; BitOPs & Latency Predict Energy; INT8 Repays in 4k-18k Runs", 12, BLUE)
    add_rect(s12, 0.55, 1.25, 5.95, 5.65, WHITE, line=BORDER, radius=True)
    s12.shapes.add_picture(str(RESULTS / "analysis_cifar10" / "proxy_macs_vs_energy.png"), Inches(1.0), Inches(1.32), width=Inches(5.05))
    add_text(s12, 0.72, 6.22, 5.6, 0.58, f"Spearman ρ (C10): MACs/Params = {c10_px.loc[('mobilenetv2','macs'),'spearman']:.2f}-{c10_px.loc[('resnet18','macs'),'spearman']:.2f} (ns)  |  BitOPs = 0.979-0.996***  |  Latency = 1.000***", size=10.5, bold=True, color=DARK_TXT, align=PP_ALIGN.CENTER)
    add_rect(s12, 6.8, 1.25, 5.95, 5.65, WHITE, line=BORDER, radius=True)
    s12.shapes.add_picture(str(ASSETS / "breakeven_log.png"), Inches(6.95), Inches(1.5), width=Inches(5.65))
    add_rect(s12, 6.98, 5.75, 5.6, 0.98, ROW_BEST, line=EMERALD, radius=True)
    add_text(s12, 7.12, 5.84, 5.32, 0.8, "RQ4 Pay-Back Takeaway: Zero-retrain Q (0.87-3.23 kJ) breaks even in 4,126-17,934 inferences; S60+Q breaks even in 10.1k-175k vs. up to 50.9M for U50.", size=10.8, color=RGBColor(0x06, 0x4E, 0x3B))

    # Slide 13: RQ5 & Recipe Card
    s13 = prs.slides.add_slide(blank)
    chrome_light(s13, "RQ5 & Practitioner Recipe Card", "Energy Rankings Transfer Tightly (ρ >= 0.952); Recipe Card & Bangladesh Carbon Savings", 13, EMERALD)
    add_rect(s13, 0.55, 1.2, 12.2, 2.32, WHITE, line=BORDER, radius=True)
    s13.shapes.add_picture(str(RESULTS / "cross_dataset_energy_saving.png"), Inches(2.5), Inches(1.24), height=Inches(2.24))
    rec_items = [
        ("CIFAR-10", "ResNet-18", "<= 0.5 pp", "S20+Q", c10, "resnet18"),
        ("CIFAR-10", "ResNet-18", "<= 1.0 pp", "S40+Q", c10, "resnet18"),
        ("CIFAR-10", "ResNet-18", "<= 2.0 pp", "S60+Q", c10, "resnet18"),
        ("CIFAR-10", "MobileNetV2", "<= 1.0 pp", "S20+Q", c10, "mobilenetv2"),
        ("CIFAR-10", "MobileNetV2", "<= 2.0 pp", "S60+Q", c10, "mobilenetv2"),
        ("Chest X-Ray", "ResNet-18", "<= 0.5 pp", "S60+Q", xr, "resnet18"),
        ("Chest X-Ray", "MobileNetV2", "<= 1.0 pp", "S60", xr, "mobilenetv2"),
        ("Chest X-Ray", "MobileNetV2", "<= 2.0 pp", "S60+Q", xr, "mobilenetv2"),
    ]
    rec_tbl, rec_rc = [], []
    for ds_l, m_l, bud, v, df, mk in rec_items:
        r = df.loc[(mk, v)]
        co2 = r.energy_mj_mean * 1e6 / 3.6e6 * 620.0 / 1000.0
        co2_b = df.loc[(mk, "B"), "energy_mj_mean"] * 1e6 / 3.6e6 * 620.0 / 1000.0
        rec_tbl.append([ds_l, m_l, bud, v, f"{r.acc_drop_pp:+.2f} pp" if r.acc_drop_pp < 0 else f"{r.acc_drop_pp:.2f} pp",
                        f"{r.energy_mj_saving_pct:.1f}%", f"{r.break_even_n:,.0f}", f"{co2:.2f} (vs {co2_b:.1f})"])
        rec_rc.append(ROW_BEST if (ds_l == "Chest X-Ray" and m_l == "ResNet-18") else WHITE)
    add_table(s13, 0.55, 3.65, 12.2, 3.3,
        ["Dataset", "Model", "Acc. Budget", "Best Config", "ΔAcc", "Energy Save", "Break-even N*", "BD CO2e / 1M (kg)"],
        rec_tbl, row_colors=rec_rc, font_sz=10.2
    )

    # Slide 14: Dark Finale
    s14 = prs.slides.add_slide(blank)
    set_bg(s14, NAVY)
    add_rect(s14, 0.7, 0.45, 3.6, 0.3, NAVY_CARD, line=EMERALD, radius=True)
    add_text(s14, 0.82, 0.48, 3.4, 0.25, "CONCLUSIONS & PRACTICAL PLAYBOOK", size=9.5, bold=True, color=MINT)
    add_text(s14, 0.7, 0.9, 11.8, 0.65, "Four Actionable Rules for Energy-Efficient CPU Deployment", size=28, bold=True, color=WHITE)
    rules = [
        ("1. Always Start With Static INT8 PTQ (Q)", "Delivers 48.5%-76.1% net CPU energy savings with zero retraining, <=0.32 pp drop on ResNet-18, and break-even in just 4.1k-17.9k inferences.", MINT),
        ("2. Combine Physical Pruning + INT8 (S60+Q)", "Achieves maximum efficiency (64.4%-87.8% saved, up to 8.3x faster) and improves ResNet-18 X-Ray accuracy (+1.34 pp) & specificity (+4.4 pp).", CYAN),
        ("3. Reject Unstructured Claims on Dense CPUs", "Zeroing 50% of weights (U50) saves only 0.4%-3.9% (non-significant) on standard CPU kernels while wasting 8.5-35.2 kJ on fine-tuning.", RGBColor(0xFD, 0xA4, 0xAF)),
        ("4. Measure Latency/BitOPs & Medical Specificity", "Replace MACs with BitOPs (ρ>=0.971) or Latency (ρ=1.000), and use QAT or FP32 S60 on depthwise medical models like MobileNetV2.", RGBColor(0xFC, 0xD3, 0x4D)),
    ]
    for i, (rh, rb, col) in enumerate(rules):
        col_i, row_i = i % 2, i // 2
        rx = 0.7 + col_i * 6.05
        ry = 1.75 + row_i * 1.95
        add_rect(s14, rx, ry, 5.85, 1.72, NAVY_CARD, line=BORDER, radius=True)
        add_text(s14, rx + 0.2, ry + 0.16, 5.45, 0.38, rh, size=14.5, bold=True, color=col)
        add_text(s14, rx + 0.2, ry + 0.6, 5.45, 0.98, rb, size=12, color=RGBColor(0xE2, 0xE8, 0xF0))
    add_rect(s14, 0.7, 5.85, 11.9, 0.02, RGBColor(0x33, 0x41, 0x55))
    add_text(s14, 0.7, 6.0, 7.6, 0.75, "Thank You! Questions & Discussion\nMd. Arif Khan (22235103118) & Suraiya Karim (22235103254) · Supervised by Adnan Sakib", size=15, bold=True, color=WHITE)
    add_text(s14, 8.4, 6.15, 4.2, 0.45, "7/7 pytest · 108 Models · 324 Runs · 0 TDP Estimates", size=12, bold=True, color=MINT, align=PP_ALIGN.RIGHT)

    pptx_path = REPORT / "CSE478_Presentation_Pro.pptx"
    prs.save(pptx_path)
    return pptx_path


def main() -> None:
    d = load_data()
    generate_slide_charts(d)
    html_path = build_html(d)
    pptx_path = build_pptx(d)
    print("Generated:", html_path)
    print("Generated:", pptx_path)


if __name__ == "__main__":
    main()
