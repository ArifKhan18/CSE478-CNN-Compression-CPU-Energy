# প্রজেক্ট অগ্রগতি লগ ও সমাপ্তি রিপোর্ট (CSE 478 NNFS Lab)

**সর্বশেষ আপডেট:** ২০২৬-১২-১১ (`+06:00`) — **১০০% সম্পন্ন, ক্লিনড ও ভেরিফাইকৃত**  
**প্রজেক্ট:** *Does Neural Network Compression Actually Save Energy? Pruning and INT8 Quantization of Convolutional Neural Networks for Inference on a Commodity CPU*  
**কোর্স ও দল:** CSE 478 (Section 3, Intake 51) — Md. Arif Khan (ID: `22235103118`), Suraiya Karim (ID: `22235103254`)  
**সুপারভাইজার:** Adnan Sakib, Lecturer, Department of Computer Science and Engineering  

---

## ১. সম্পন্নকৃত সকল কাজ (১০০% কমপ্লিট)

1. **কোডবেস, হার্ডওয়্যার গার্ড ও ইউনিট টেস্ট:**
   - `code/src/gcb/measure.py`-এ `--require-hw` হার্ডওয়্যার-কাউন্টার সেফটি গার্ড যোগ করা হয়েছে যাতে কোনোভাবেই TDP/`cpu_load` অনুমান রেজাল্টে না ঢোকে।
   - `code/src/gcb/analyze.py` ও `code/scripts/cross_dataset_summary.py`-এ 300-DPI `.png` ও ভেক্টর `.pdf` ফিগার এক্সপোর্ট যোগ করা হয়েছে।
   - ইউনিট টেস্ট (`pytest -q code/tests`): **7 passed**।

2. **CIFAR-10 (৩টি Seed: 42, 123, 2025 — সম্পূর্ণ):**
   - **৫৪টি মডেল** (`runs/cifar10/`) ও **১৬২টি হার্ডওয়্যার-কাউন্টার CPU পরিমাপ** (`results/inference_cifar10.csv`, `CPU:windows_emi`, `onednn`, ০টি NaN)।
   - পূর্ণাঙ্গ অ্যানালাইসিস ও ভেক্টর/PNG প্লট: `results/analysis_cifar10/`।
   - ResNet-18 `Q`: **৭০.৩%** সাশ্রয় (`0.01 pp` ড্রপ, $N^* = 6,132$); `S60+Q`: **৮৫.৯%** সাশ্রয় (`1.19 pp` ড্রপ)।
   - MobileNetV2 `Q`: **৪৮.৫%** সাশ্রয় (`0.29 pp` ড্রপ, $N^* = 17,934$); `S60+Q`: **৬৪.৪%** সাশ্রয় (`1.62 pp` ড্রপ)।
   - `U50`: ResNet-18 `3.9%` ($p_{\text{Holm}}=0.130$), MobileNetV2 `0.4%` ($p_{\text{Holm}}=1.000$) — অকার্যকর।

3. **Chest X-Ray Pneumonia (৩টি Seed: 42, 123, 2025 — সম্পূর্ণ):**
   - `arifkhan118/gcb-xray-both-s123` এবং `arifkhan118/gcb-xray-both-s2025` Kaggle থেকে ডাউনলোড করে ৩টি Kaggle লগ (`s42`, `s123`, `s2025`) অডিট ও `results/training/xray/`-এ আর্কাইভ করা হয়েছে (সব ৩ সিডে `0` patient overlap, Tesla T4 GPU)।
   - মোট **৫৪টি মডেল** (`runs/xray/`) ও **১৬২টি হার্ডওয়্যার-কাউন্টার CPU পরিমাপ** (`results/inference_xray.csv`, `CPU:windows_emi`, `onednn`, ০টি NaN, idle power `4.25–4.35 W`)।
   - পূর্ণাঙ্গ ৩-Seed অ্যানালাইসিস ও ক্রস-ডেটাসেট সামারি (`results/analysis_xray/`, `results/cross_dataset_comparison.csv`, `results/cross_dataset_rq5_corr.csv`, `results/cross_dataset_energy_saving.{png,pdf}`)।
   - **মূল ৩-Seed Chest X-Ray ফলাফল:**
     | Model | Variant | Acc (%) | Macro-F1 (%) | Sens / Spec (%) | Net Energy (mJ) | Energy Saving | $p_{\text{Holm}}$ | Break-even $N^*$ |
     |---|---|---:|---:|---:|---:|---:|---:|---:|
     | ResNet-18 | `B` | 86.16 | 83.70 | 100.0 / 63.1 | 556.18 | 0.0% | — | — |
     | ResNet-18 | `U50` | 87.29 | 85.18 | 100.0 / 66.1 | 542.75 | 2.4% | 0.787 (ns) | 629,494 |
     | ResNet-18 | `Q` | 85.84 | 83.27 | 100.0 / 62.3 | 132.90 | **76.1%** | 0.0197 | **4,126** |
     | ResNet-18 | `S60+Q` | **87.50** | **85.52** | 99.5 / **67.5** | **67.72** | **87.8%** | 0.0197 | **10,078** |
     | MobileNetV2 | `B` | 84.62 | 81.50 | 100.0 / 59.0 | 304.15 | 0.0% | — | — |
     | MobileNetV2 | `U50` | 86.32 | 83.95 | 99.8 / 63.8 | 294.80 | 3.1% | 1.000 (ns) | 1,120,657 |
     | MobileNetV2 | `S60` | **85.10** | **82.55** | 98.5 / 62.7 | 183.85 | 39.6% | 0.0370 | 50,017 |
     | MobileNetV2 | `Q` | 81.68 | 77.34 | 100.0 / 51.1 | 119.64 | **60.7%** | 0.0217 | **17,501** |
     | MobileNetV2 | `S60+Q` | 82.80 | 79.08 | 98.7 / 56.3 | **85.21** | **72.0%** | 0.0193 | 33,402 |
   - **RQ5 ক্রস-ডেটাসেট কোরিলেশন:** ResNet-18 Spearman $\rho = \mathbf{1.0000}$ ($r = 0.9926$), MobileNetV2 Spearman $\rho = \mathbf{0.9524}$ ($r = 0.9863$)।

4. **ফাইনাল IEEE রিপোর্ট, Canva স্লাইড, বাংলা গাইড ও ফোল্ডার ক্লিনআপ (কম্পাইল্ড ও ভেরিফাইকৃত):**
   - `report/IEEE_Conference_Paper.tex` → `report/IEEE_Conference_Paper.pdf` (৮ পৃষ্ঠার IEEE `IEEEtran` ডাবল-কলাম প্রজেক্ট রিপোর্ট — স্যারের নির্ধারিত ৮টি সেকশনসহ, ১৩.১২.২৬ জমা দেওয়ার জন্য প্রিন্ট-রেডি)।
   - Canva লাইভ ৮-স্লাইডের প্রেজেন্টেশন (`DAHdb-YPupk`: `https://www.canva.com/d/-dCdZQ5MH-J_x1O` — Welcome + ৬টি মেইন স্লাইড [Arif ৩টি + Suraiya ৩টি] + Thank You) এবং অফলাইন ব্যাকআপ `report/CSE478_Presentation_Canva.{pdf,pptx}`।
   - `code/scripts/build_bangla_guide.py` → `report/CSE478_Bangla_Full_Guide.pdf` (সম্পূর্ণ বাংলা ব্যাখ্যা, ১০ মিনিটের প্রেজেন্টেশন স্ক্রিপ্ট, সাবমিশন চেকলিস্ট ও ১২টি ভাইভা Q&A)।
   - `report/Viva_and_Run_Guide_Bangla.md` ও রুট `README.md`।
   - ডুপ্লিকেট `code - Copy`, `data - Copy`, `README - Copy.md` ও Python ক্যাশ ক্লিনআপ সম্পন্ন এবং পুরোনো ড্রাফট `report/archive/`-এ সরানো হয়েছে।
