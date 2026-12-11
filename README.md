# Does Neural Network Compression Actually Save Energy?

**A Measured Study of Pruning and INT8 Quantization of Convolutional Neural Networks for Inference on a Commodity CPU**

- **Course:** CSE 478 — Neural Network and Fuzzy Systems Lab (Section 3, Intake 51)
- **Authors:** Md. Arif Khan (`22235103118`), Suraiya Karim (`22235103254`)
- **Supervisor:** Adnan Sakib, Lecturer, Department of Computer Science and Engineering

---

## Key Measured Findings (108 Models, 324 Hardware-Counter CPU Runs)

All inference energy readings were measured on an **11th Gen Intel Core i5-1135G7 @ 2.40 GHz** (4 physical cores, 4 threads, 16 GB RAM, Windows 11, PyTorch `2.15.0+cpu`, `onednn` INT8 backend) using **Windows Energy Metering Interface (`CPU:windows_emi`)** via CodeCarbon 3.3.2 with idle power subtraction and 3 independent training seeds (`42, 123, 2025`):

| Dataset | Model | Baseline `B` Net Energy (mJ) | `U50` Saving ($p_{\text{Holm}}$) | `Q` (INT8) Saving ($N^*$) | `S60+Q` Saving ($\Delta$Acc, $N^*$) |
|---|---|---:|---:|---:|---:|
| **CIFAR-10** | ResNet-18 | 202.32 | 3.9% (0.130, ns) | **70.3%** (6,132) | **85.9%** (1.19 pp, 80,031) |
| **CIFAR-10** | MobileNetV2 | 167.22 | 0.4% (1.000, ns) | **48.5%** (17,934) | **64.4%** (1.62 pp, 175,298) |
| **Chest X-Ray** | ResNet-18 | 556.18 | 2.4% (0.787, ns) | **76.1%** (4,126) | **87.8%** (-1.34 pp gain, 10,078) |
| **Chest X-Ray** | MobileNetV2 | 304.15 | 3.1% (1.000, ns) | **60.7%** (17,501) | **72.0%** (1.82 pp, 33,402) |

- **RQ2 (Unstructured Pruning `U50`):** Zeroing 50% of weights yields only **0.4%–3.9%** net CPU energy change (statistically non-significant across all 4 pairs) on dense CPU kernels.
- **RQ3 (Proxy Validity):** **MACs & Params fail** ($\rho = 0.558\text{--}0.601$, $p > 0.08$); **BitOPs** is the best static proxy ($\rho = 0.971\text{--}0.996$) and **Median Latency** is a near-exact dynamic proxy ($\rho = 1.000$, $r \ge 0.997$).
- **RQ5 (Cross-Task Transfer):** Relative energy-saving rankings transfer tightly from CIFAR-10 to Chest X-Ray (ResNet-18 $\rho = 1.0000$, MobileNetV2 $\rho = 0.9524$).

---

## Repository Structure

```text
D:\NNFS_Lab_Proposal\
├── README.md                              # Project overview and reproduction guide
├── PROGRESS_LOG.md                        # Complete chronological completion log
├── NNFS_Lab_Proposal.{tex,pdf}            # Original approved proposal (English)
├── NNFS_Lab_Proposal_Bangla.{tex,pdf}     # Original proposal (Bangla)
├── code/
│   ├── configs/                           # default.yaml + Windows lab configs
│   ├── src/gcb/                           # Core Python package (data, models, train, compress, energy, measure, analyze)
│   ├── scripts/                           # latency_check.py, cross_dataset_summary.py
│   └── tests/                             # 7 unit tests (pytest)
├── data/                                  # Cached CIFAR-10 and patient-grouped Chest X-Ray (xray_224.pt)
├── runs/                                  # All 108 TorchScript (.pt) models & 12 manifests (54 CIFAR-10 + 54 X-Ray)
├── results/
│   ├── inference_cifar10.csv              # 162 CPU hardware-counter runs (CIFAR-10)
│   ├── inference_xray.csv                 # 162 CPU hardware-counter runs (Chest X-Ray)
│   ├── analysis_cifar10/                  # summary.csv, per_seed.csv, proxy.csv, recipe_card.md, PNG & PDF plots
│   ├── analysis_xray/                     # summary.csv, per_seed.csv, proxy.csv, recipe_card.md, PNG & PDF plots
│   ├── cross_dataset_comparison.csv       # Combined CIFAR-10 vs X-Ray + Bangladesh CO2e/1M inferences
│   ├── cross_dataset_rq5_corr.csv         # RQ5 Spearman & Pearson correlations
│   ├── cross_dataset_energy_saving.{png,pdf}
│   └── training/                          # Archived Kaggle GPU manifests and full training logs (s42, s123, s2025)
└── report/
    ├── IEEE_Conference_Paper.{tex,pdf}     # Printable IEEE two-column submission report (8 required sections)
    ├── CSE478_Presentation_Canva.{pdf,pptx}# 8-slide human-style Canva presentation (Welcome + 6 main + Closing)
    ├── CSE478_Presentation_Script_Arif.pdf # Easy spoken English presentation script for Arif (Slides 1–4 & 8)
    ├── CSE478_Bangla_Full_Guide.pdf        # Complete beginner-friendly Bangla project guide & viva Q&As
    ├── Viva_and_Run_Guide_Bangla.md        # Bangla viva preparation & reproduction commands
    ├── refs.bib                            # Cleaned BibTeX bibliography
    └── archive/                            # Previous superseded report/slide drafts
```

---

## Quick Reproduction

```powershell
# Run unit tests (7 passed)
pytest -q code/tests

# Re-run full 3-seed analysis and plots
python -m gcb.analyze --runs runs --inference results/inference_cifar10.csv --out results/analysis_cifar10
python -m gcb.analyze --runs runs --inference results/inference_xray.csv    --out results/analysis_xray
python code/scripts/cross_dataset_summary.py
```
