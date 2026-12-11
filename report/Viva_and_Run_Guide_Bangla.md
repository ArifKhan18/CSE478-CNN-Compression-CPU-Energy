# ভাইভা প্রস্তুতি ও রিপ্রোডাকশন গাইড (CSE 478 NNFS Lab)

**প্রজেক্ট:** *Does Neural Network Compression Actually Save Energy? Pruning and INT8 Quantization of Convolutional Neural Networks for Inference on a Commodity CPU*  
**কোর্স ও দল:** CSE 478 (Section 3, Intake 51) — **Md. Arif Khan** (`22235103118`), **Suraiya Karim** (`22235103254`)  
**সুপারভাইজার:** Adnan Sakib, Lecturer, Department of Computer Science and Engineering  

---

## ১. এক নজরে আমাদের সম্পূর্ণ এক্সপেরিমেন্ট ও ফলাফল

- **মোট ট্রেন ও কম্প্রেস করা মডেল:** **১০৮টি** (`2 datasets × 2 architectures × 3 seeds [42, 123, 2025] × 9 variants`)।
- **মোট CPU হার্ডওয়্যার এনার্জি পরিমাপ:** **৩২৪টি র‍্যান্ডমাইজড রান** (`162 CIFAR-10 + 162 Chest X-Ray`), মোট **৪,২৪,৬৬০টি সিঙ্গেল-ইমেজ ইনফারেন্স**।
- **পরিমাপ হার্ডওয়্যার ও সফটওয়্যার:** `11th Gen Intel(R) Core(TM) i5-1135G7 @ 2.40GHz` (৪টি ফিজিক্যাল কোর / ৪ থ্রেড, ১৬ জিবি র‍্যাম, Windows 11), PyTorch `2.15.0+cpu`, `onednn` INT8 ব্যাকএন্ড, এবং **Windows Energy Metering Interface (`CPU:windows_emi`)** হার্ডওয়্যার কাউন্টার (CodeCarbon `3.3.2`, ০টি TDP-অনুমানিত রো)।
- **ট্রেনিং হার্ডওয়্যার ও মোট এনার্জি:** Kaggle NVIDIA Tesla T4 GPU — মোট **৬.৬৭ GPU-ঘণ্টা** (`2,339.79 kJ` = `0.650 kWh`), আর লোকাল CPU পরিমাপে `54.65 kJ` (মোট প্রজেক্ট ফুটপ্রিন্ট `0.665 kWh` $\approx$ `412 g CO2e`)।

### পাঁচটি গবেষণা প্রশ্নের (RQ1–RQ5) চূড়ান্ত ৩-Seed উত্তর

| প্রশ্ন | সংক্ষিপ্ত ও প্রমাণিত উত্তর |
|---|---|
| **RQ1 (Quantization, Structured Pruning, S+Q)** | **Static INT8 (`Q`)** একাই নেট এনার্জি বাঁচায় **৪৮.৫%–৭৬.১%** (কোনো রি-ট্রেনিং ছাড়াই)। **৬০% ফিজিক্যাল ফিল্টার প্রুনিং + INT8 (`S60+Q`)** বাঁচায় **৬৪.৪%–৮৭.৮%** নেট এনার্জি ($p_{\text{Holm}} \le 0.0197$) — ResNet-18 CIFAR-10 এ **৮৫.৯%**, MobileNetV2 CIFAR-10 এ **৬৪.৪%**, ResNet-18 X-Ray এ **৮৭.৮%** (+১.৩৪ pp অ্যাকিউরেসি বৃদ্ধি!), MobileNetV2 X-Ray এ **৭২.০%**। |
| **RQ2 (Unstructured Pruning `U50`)** | **না!** ৫০% ওয়েট শূন্য করলে (`U50`) সাধারণ ডেন্স CPU কার্নেলে মাত্র **০.৪%–৩.৯%** পরিবর্তন হয়, যা পরিসংখ্যানিকভাবে **অর্থবহ নয়** ($p_{\text{Holm}} = 0.130\text{--}1.000$)। ফাইল সাইজ `.pt` ফরম্যাটে `0.0%` কমে (শুধু `gzip` ৩৭–৪৫% কমে)। |
| **RQ3 (কোন সস্তা প্রক্সি সেরা?)** | **MACs ও Parameter সংখ্যা ব্যর্থ** ($\rho = 0.558\text{--}0.601$, $p > 0.08$, অসঙ্গত)। স্ট্যাটিক প্রক্সির মধ্যে **BitOPs** সেরা ($\rho = 0.971\text{--}0.996$, $p < 1.4\times 10^{-5}$), তারপর File Size ($\rho = 0.900\text{--}0.933$)। রানটাইম প্রক্সি হিসেবে **Median Latency** নিখুঁত ($\rho = \mathbf{1.000}$, Pearson $r = 0.997\text{--}0.9995$)। |
| **RQ4 (Break-even $N^*$)** | **`Q` (INT8 PTQ)** সবচেয়ে দ্রুত খরচ তুলে আনে: মাত্র **৪,১২৬–৬,১৩২** (ResNet-18) ও **১৭,৫০১–১৭,৯৩৪** (MobileNetV2) ইনফারেন্সেই ক্যালিব্রেশন এনার্জি উঠে আসে! **`S60+Q`** খরচ তোলে **১০,০৭৮–১,৭৫,২৯৮** ইনফারেন্সে, আর **`U50`**-এর লাগে **৬.৩ লাখ থেকে ৫.০৯ কোটি** ইনফারেন্স! |
| **RQ5 (CIFAR-10 → Chest X-Ray ট্রান্সফার)** | এনার্জি-সাশ্রয়ের র‍্যাংকিং **প্রায় হুবহু ট্রান্সফার হয়**: ResNet-18-এ $\rho = \mathbf{1.0000}$ ($r = 0.9926$) ও MobileNetV2-এ $\rho = \mathbf{0.9524}$ ($r = 0.9863$)। তবে মেডিক্যাল অ্যাকিউরেসি আচরণ ভিন্ন: ResNet-18-এ প্রুনিং ওভারফিটিং কমিয়ে স্পেসিফিসিটি বাড়ায় (`63.1% → 67.5%`), কিন্তু MobileNetV2-এ স্ট্যাটিক INT8 PTQ-তে স্পেসিফিসিটি কমে যায় (`S40+Q`-এ `44.0%`), তাই MobileNetV2-এ কড়া বাজেটে FP32 `S60` সেরা। |

---

## ২. ভাইভাতে সবচেয়ে সম্ভাব্য ১২টি প্রশ্ন ও নিখুঁত উত্তর

1. **প্রশ্ন: প্যারামিটার বা FLOPs/MACs কমালেই কি এনার্জি কমে না?**  
   **উত্তর:** না। এনার্জি নির্ভর করে টার্গেট হার্ডওয়্যারে রানটাইম কীভাবে ম্যাট্রিক্স অপারেশন চালায় তার ওপর। যেমন `Q` (INT8)-এ MACs `0%` কমে, কিন্তু প্রতিটি অপারেশন ৩২-বিট থেকে ৮-বিটে নামায় এবং ওজন ৪ গুণ ছোট হয়ে CPU ক্যাশে ফিট হওয়ায় **৪৮.৫%–৭৬.১%** এনার্জি বাঁচে। উল্টো দিকে `U50`-এ ৫০% ওয়েট জিরো হলেও ডেন্স CPU কার্নেল জিরোগুলোসহই পুরো গুণ-যোগ করে, তাই এনার্জি বাঁচে না।

2. **প্রশ্ন: Unstructured (`U50`) বনাম Structured (`S20/S40/S60`) প্রুনিংয়ের পার্থক্য কী?**  
   **উত্তর:** Unstructured প্রুনিং ছোট মানের একক ওয়েটকে শুধু `0` করে দেয় (টেনসরের আকৃতি বদলায় না)। Structured প্রুনিং পুরো ফিল্টার/চ্যানেলকে **ফিজিক্যালি কেটে বাদ দেয়** (আমাদের কোডে `torch-pruning` DepGraph দিয়ে রেসিডুয়াল ও ব্যাচনর্ম চ্যানেল কানেকশন ঠিক রেখে), ফলে কনভলিউশন লেয়ার সত্যিই ছোট হয়ে ল্যাটেন্সি ও এনার্জি কমে।

3. **প্রশ্ন: Chest X-Ray ডেটাসেটে Patient-Grouped Split কেন করেছেন?**  
   **উত্তর:** একই রোগীর একাধিক এক্স-রে যদি train এবং validation দুই ভাগেই পড়ে, তাহলে মডেল রোগীর শরীরের গঠন মুখস্থ করে ফেলে (Data Leakage) এবং ভুয়া উচ্চ স্কোর দেয়। তাই আমরা ২,৯২৮ জন রোগীর ID আলাদা করে ৯০/১০ স্ট্র্যাটিফাইড ভাগ করেছি, যেখানে train ও val-এর মধ্যে **০ জন রোগী ওভারল্যাপ** আছে।

4. **প্রশ্ন: Idle Power কেন বিয়োগ (subtract) করা হয়েছে?**  
   **উত্তর:** ল্যাপটপ চালু থাকলেই OS ও ব্যাকগ্রাউন্ড সিস্টেম ৪.২৫–৪.৯৪ ওয়াট বিদ্যুৎ খরচ করে। প্রতিটি সেশনের শুরুতে ২০ সেকেন্ড `idle_power_watts` মেপে $e = (E_{\text{run}} - P_{\text{idle}} T_{\text{run}})/N$ সূত্রে বিয়োগ করলে শুধু নিউরাল নেটওয়ার্কের নিজস্ব নেট এনার্জি পাওয়া যায়। (আমরা Gross এনার্জিও চেক করেছি — আপেক্ষিক সাশ্রয় হুবহু একই: ৮৫.৮% বনাম ৮৫.৯%।)

5. **প্রশ্ন: আপনারা কি সত্যিই হার্ডওয়্যার কাউন্টার দিয়ে এনার্জি মেপেছেন, নাকি শুধু সময় দিয়ে অনুমান করেছেন?**  
   **উত্তর:** আমরা ১০০% হার্ডওয়্যার কাউন্টার দিয়ে মেপেছি। Windows 11-এ Intel CPU-র **Windows Energy Metering Interface (`CPU:windows_emi`)** দিয়ে প্রতিটি রানের জুলে এনার্জি পড়া হয়েছে এবং কোডে `--require-hw` সেফটি গার্ড রাখা হয়েছে যেন কোনোভাবেই TDP/cpu_load অনুমান CSV-তে ঢুকতে না পারে।

6. **প্রশ্ন: ResNet-18-এ এনার্জি সাশ্রয় (৮৫.৯%–৮৭.৮%) MobileNetV2-এর (৬৪.৪%–৭২.০%) চেয়ে বেশি কেন?**  
   **উত্তর:** ResNet-18-এ ঘন $3\times 3$ কনভলিউশন থাকে যা `onednn` INT8 AVX2/VNNI ভেক্টর ইন্সট্রাকশনে দারুণ দ্রুত চলে এবং ফাইল সাইজ ৪৪.৯ MB থেকে ১.৯৩ MB-এ নামায় L2/L3 ক্যাশে সহজে আঁটে। MobileNetV2-এ depthwise-separable লেয়ার বেশি থাকায় তা মেমরি-ব্যান্ডউইথ ও কার্নেল লঞ্চ ওভারহেড-বাউন্ড।

7. **প্রশ্ন: CIFAR-10 MobileNetV2-এ `S40+Q` (69.70 mJ) কেন `S20+Q` (68.34 mJ)-এর চেয়ে সামান্য বেশি এনার্জি নিল?**  
   **উত্তর:** ইউনিফর্ম ৪০% প্রুনিংয়ের ফলে MobileNetV2-এর কিছু লেয়ারে চ্যানেল সংখ্যা ৮-এর গুণিতক (SIMD-aligned) থাকে না, ফলে `onednn` INT8 ভেক্টর লেন পুরোপুরি ব্যবহার করতে পারে না। এটি আমাদের এক্সপেরিমেন্টের একটি গুরুত্বপূর্ণ বাস্তব হার্ডওয়্যার পর্যবেক্ষণ।

8. **প্রশ্ন: Chest X-Ray-তে ResNet-18 `S60+Q`-এর অ্যাকিউরেসি (৮৭.৫০%) বেসলাইন `B` (৮৬.১৬%)-এর চেয়ে বেশি হলো কীভাবে?**  
   **উত্তর:** Kermany Chest X-Ray ডেটাসেটে train split-এ Pneumonia বেশি (~৭৪%), কিন্তু official test split-এ Normal বেশি (৩৭.৫%)। বিশাল ১১.১৮M প্যারামিটারের ResNet-18 ট্রেনিং ডেটায় কিছুটা ওভারফিট করে (Sensitivity ১০০%, কিন্তু Specificity ৬৩.১%)। স্ট্রাকচার্ড প্রুনিং ক্যাপাসিটি কমিয়ে **রেগুলারাইজার** হিসেবে কাজ করায় Specificity ৬৭.৫%-এ ওঠে এবং Macro-F1 ও Accuracy বাড়ে!

9. **প্রশ্ন: কিন্তু MobileNetV2 X-Ray-তে INT8 (`Q`, `S40+Q`) করলে অ্যাকিউরেসি এত কমল কেন?**  
   **উত্তর:** MobileNetV2-এর depthwise কনভলিউশন ও ReLU6 অ্যাক্টিভেশন ডিস্ট্রিবিউশন খুব সরু রেঞ্জে থাকে। পোস্ট-ট্রেনিং স্ট্যাটিক কোয়ান্টাইজেশন (PTQ)-এ কোনো রি-ট্রেনিং না থাকায় কোয়ান্টাইজেশন নয়েজ বেড়ে Specificity কমে যায় (`S40+Q`-এ ৪৪.০%)। এ কারণেই MobileNetV2-এর মতো লাইটওয়েট মডেলে ভবিষ্যতে QAT (Quantization-Aware Training) ব্যবহার করা উচিত।

10. **প্রশ্ন: BitOPs কী এবং এটি MACs-এর চেয়ে ভালো প্রক্সি কেন?**  
    **উত্তর:** $\text{BitOPs} = \text{MACs} \times b_w \times b_a$ (FP32-তে $32 \times 32 = 1024$, আর INT8-এ $8 \times 8 = 64$, অর্থাৎ ১৬ গুণ কম)। MACs শুধু অপারেশনের সংখ্যা গোনে, বিট-উইডথ দেখে না; কিন্তু BitOPs প্রুনিং ও কোয়ান্টাইজেশন দুইটিই ধরে, তাই এর Spearman কোরিলেশন $\rho = 0.971\text{--}0.996$!

11. **প্রশ্ন: Break-even point $N^*$ কীভাবে হিসাব করেছেন?**  
    **উত্তর:** $N^*_v = E_{\text{comp},v} / (e_B - e_v)$, যেখানে $E_{\text{comp},v}$ হলো Kaggle Tesla T4 GPU-তে প্রুনিং ফাইন-টিউনিং ও PTQ ক্যালিব্রেশনে খরচ হওয়া এনার্জি (জুলে) এবং $(e_B - e_v)$ হলো প্রতি ইনফারেন্সে CPU-তে সাশ্রয় হওয়া এনার্জি। `Q`-তে ফাইন-টিউনিং না থাকায় $E_{\text{comp}}$ খুব কম (০.৮৭–৩.২৩ kJ), তাই মাত্র ৪,১২৬–১৭,৯৩৪ ইনফারেন্সেই খরচ উঠে আসে।

12. **প্রশ্ন: ৩টি Random Seed ও Holm–Bonferroni Correction কেন ব্যবহার করেছেন?**  
    **উত্তর:** ডিপ লার্নিংয়ে একটি সিডের ফলাফল র‍্যান্ডম নয়েজ হতে পারে। ৩টি স্বাধীন সিড (`42, 123, 2025`) নিয়ে ৯৫% Confidence Interval এবং প্রতিটি ভ্যারিয়েন্ট বনাম বেসলাইনের ওপর Welch $t$-test করেছি। যেহেতু একসাথে ৮টি তুলনা করা হচ্ছে, False Positive এড়াতে **Holm–Bonferroni** মাল্টিপল-টেস্টিং কারেকশন প্রয়োগ করেছি।

---

## ৩. কোড রিপ্রোডাকশন কমান্ড (Windows PowerShell)

```powershell
# ১. ইউনিট টেস্ট চালানো (৭টি টেস্ট পাস হতে হবে)
pytest -q D:\NNFS_Lab_Proposal\code\tests

# ২. INT8 ব্যাকএন্ড ল্যাটেন্সি ডায়াগনস্টিক
python D:\NNFS_Lab_Proposal\code\scripts\latency_check.py D:\NNFS_Lab_Proposal\runs\cifar10\resnet18\seed42 200
python D:\NNFS_Lab_Proposal\code\scripts\latency_check.py D:\NNFS_Lab_Proposal\runs\xray\resnet18\seed42 200

# ৩. CPU হার্ডওয়্যার-কাউন্টার এনার্জি পরিমাপ (resumable + --require-hw গার্ডসহ)
python -m gcb.measure --runs D:\NNFS_Lab_Proposal\runs --dataset cifar10 --config D:\NNFS_Lab_Proposal\code\configs\lab_windows_cifar10.yaml --out D:\NNFS_Lab_Proposal\results\inference_cifar10.csv --meter codecarbon --engine onednn --require-hw
python -m gcb.measure --runs D:\NNFS_Lab_Proposal\runs --dataset xray    --config D:\NNFS_Lab_Proposal\code\configs\lab_windows_xray.yaml    --out D:\NNFS_Lab_Proposal\results\inference_xray.csv    --meter codecarbon --engine onednn --require-hw

# ৪. ৩-Seed স্ট্যাটিস্টিক্যাল অ্যানালাইসিস, প্লট ও ক্রস-ডেটাসেট সামারি
python -m gcb.analyze --runs D:\NNFS_Lab_Proposal\runs --inference D:\NNFS_Lab_Proposal\results\inference_cifar10.csv --out D:\NNFS_Lab_Proposal\results\analysis_cifar10
python -m gcb.analyze --runs D:\NNFS_Lab_Proposal\runs --inference D:\NNFS_Lab_Proposal\results\inference_xray.csv    --out D:\NNFS_Lab_Proposal\results\analysis_xray
python D:\NNFS_Lab_Proposal\code\scripts\cross_dataset_summary.py

# ৫. প্রফেশনাল ১৪-স্লাইড প্রেজেন্টেশন তৈরি (HTML ও Canva-এডিটেবল PPTX)
python D:\NNFS_Lab_Proposal\code\scripts\build_pro_slides.py
```

- তৈরি হওয়া স্লাইড ডেক: `report\CSE478_Presentation_Slides.pdf` (১৪-স্লাইড PDF) এবং `report\CSE478_Presentation_Pro.pptx` (PowerPoint বা Canva-তে ইমপোর্ট/এডিটযোগ্য ডেক)।
