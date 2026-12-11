"""Generate a complete, print-ready A4 Bangla understanding, 10-min script & viva guide PDF."""
from __future__ import annotations

import base64
from pathlib import Path

ROOT = Path(r"D:\NNFS_Lab_Proposal")
RESULTS = ROOT / "results"
REPORT = ROOT / "report"
OUT_HTML = Path(
    r"C:\Users\arifk\.gemini\antigravity\brain\702d81e1-b3c6-4f62-843c-7306d96f1f26\scratch\CSE478_Bangla_Full_Guide.html"
)
OUT_PDF = REPORT / "CSE478_Bangla_Full_Guide.pdf"


def b64_img(rel: str) -> str:
    data = (RESULTS / rel).read_bytes()
    return "data:image/png;base64," + base64.b64encode(data).decode("ascii")


def build_html() -> str:
    c10_pareto = b64_img("analysis_cifar10/pareto_acc_energy.png")
    u50_chart = b64_img("slide_assets/u50_vs_int8.png")
    xr_pareto = b64_img("analysis_xray/pareto_acc_energy.png")
    cross_chart = b64_img("cross_dataset_energy_saving.png")

    return f"""<!DOCTYPE html>
<html lang="bn">
<head>
<meta charset="utf-8"/>
<title>CSE 478 সম্পূর্ণ বাংলা গাইড — সহজ ব্যাখ্যা, প্রেজেন্টেশন স্ক্রিপ্ট ও ভাইভা প্রস্তুতি</title>
<style>
  @page {{
    size: A4;
    margin: 15mm 14mm 15mm 14mm;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: "Nirmala UI", "Segoe UI", Arial, sans-serif;
    font-size: 10.2pt;
    line-height: 1.56;
    color: #1E293B;
    background: #FFFFFF;
  }}
  .cover {{
    border: 2px solid #1B365D;
    border-top: 8px solid #1B365D;
    border-radius: 8px;
    padding: 16px 20px;
    margin-bottom: 16px;
    background: #F8FAFC;
  }}
  .tag {{
    display: inline-block;
    font-size: 8.5pt;
    font-weight: 700;
    color: #0F766E;
    background: #E6FFFA;
    border: 1px solid #99F6E4;
    padding: 2px 9px;
    border-radius: 99px;
    margin-bottom: 6px;
  }}
  h1 {{
    font-size: 18pt;
    color: #1B365D;
    line-height: 1.3;
    margin-bottom: 6px;
  }}
  .sub {{
    font-size: 10pt;
    color: #475569;
    margin-bottom: 10px;
  }}
  .meta-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
    font-size: 9.4pt;
    border-top: 1px solid #CBD5E1;
    padding-top: 8px;
  }}
  h2 {{
    font-size: 13pt;
    color: #1B365D;
    border-bottom: 2px solid #1B365D;
    padding-bottom: 3px;
    margin: 16px 0 8px 0;
    break-after: avoid;
  }}
  h3 {{
    font-size: 10.8pt;
    color: #0F766E;
    margin: 10px 0 5px 0;
    break-after: avoid;
  }}
  p {{ margin-bottom: 7px; text-align: justify; }}
  ul, ol {{ margin: 4px 0 9px 20px; }}
  li {{ margin-bottom: 4px; }}
  .kpi-row {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 8px;
    margin: 10px 0 12px 0;
    break-inside: avoid;
  }}
  .kpi {{
    border: 1px solid #CBD5E1;
    border-top: 3px solid #0F766E;
    border-radius: 6px;
    padding: 8px 10px;
    background: #F8FAFC;
    text-align: center;
  }}
  .kpi .num {{ font-size: 14pt; font-weight: 800; color: #1B365D; }}
  .kpi .lbl {{ font-size: 8.5pt; color: #475569; margin-top: 2px; }}
  .box {{
    border-left: 4px solid #1B365D;
    background: #F1F5F9;
    padding: 9px 12px;
    margin: 8px 0 10px 0;
    border-radius: 0 6px 6px 0;
    break-inside: avoid;
  }}
  .box-green {{
    border-left-color: #0F766E;
    background: #F0FDFA;
  }}
  .box-warn {{
    border-left-color: #B45309;
    background: #FFFBEB;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 8px 0 12px 0;
    font-size: 8.8pt;
    break-inside: avoid;
  }}
  th {{
    background: #1B365D;
    color: #FFFFFF;
    text-align: left;
    padding: 5px 6px;
    font-weight: 700;
  }}
  td {{
    border-bottom: 1px solid #E2E8F0;
    padding: 4.5px 6px;
    vertical-align: top;
  }}
  tr:nth-child(even) td {{ background: #F8FAFC; }}
  tr.win td {{ background: #ECFDF5; font-weight: 600; }}
  tr.ns td {{ background: #FFF1F2; }}
  .fig-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
    margin: 8px 0 12px 0;
    break-inside: avoid;
  }}
  .fig {{
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    padding: 6px;
    background: #FFFFFF;
    text-align: center;
    break-inside: avoid;
  }}
  .fig img {{
    width: 100%;
    max-height: 210px;
    object-fit: contain;
  }}
  .fig-cap {{
    font-size: 8.2pt;
    color: #475569;
    margin-top: 4px;
  }}
  .script-card {{
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    padding: 8px 11px;
    margin-bottom: 8px;
    background: #FFFFFF;
    break-inside: avoid;
  }}
  .script-head {{
    font-weight: 700;
    color: #1B365D;
    font-size: 10pt;
    margin-bottom: 3px;
  }}
  .speaker {{
    display: inline-block;
    font-size: 8pt;
    font-weight: 700;
    padding: 1px 7px;
    border-radius: 4px;
    margin-left: 6px;
  }}
  .sp-arif {{ background: #DBEAFE; color: #1E40AF; }}
  .sp-suraiya {{ background: #CCFBF1; color: #0F766E; }}
  .sp-both {{ background: #E2E8F0; color: #334155; }}
  code {{
    font-family: Consolas, monospace;
    font-size: 8.8pt;
    background: #E2E8F0;
    padding: 0 4px;
    border-radius: 3px;
    color: #0F172A;
  }}
  .qa {{ margin-bottom: 8px; break-inside: avoid; }}
  .qa strong {{ color: #1B365D; }}
  .page-break {{ page-break-before: always; }}
</style>
</head>
<body>

<div class="cover">
  <div class="tag">CSE 478 (NNFS Lab) · সম্পূর্ণ বাংলা সহায়িকা · সাবমিশন ও প্রেজেন্টেশন গাইড</div>
  <h1>প্রজেক্ট বোঝা, ফলাফল, ১০ মিনিটের প্রেজেন্টেশন স্ক্রিপ্ট ও ভাইভা প্রস্তুতি</h1>
  <div class="sub"><strong>শিরোনাম:</strong> Does Neural Network Compression Actually Save Energy? Pruning and INT8 Quantization of CNNs for Inference on a Commodity CPU</div>
  <div class="meta-grid">
    <div><strong>দল (Section 3, Intake 51):</strong> Md. Arif Khan (22235103118) ও Suraiya Karim (22235103254)</div>
    <div><strong>সুপারভাইজার:</strong> Adnan Sakib, Lecturer, Dept. of CSE &nbsp;|&nbsp; <strong>রিপোর্ট জমা:</strong> ১৩.১২.২৬ (১২:৪৫–১:৩০)</div>
  </div>
</div>

<h2>১. প্রজেক্টের সহজ বাংলা পরিচিতি — আমরা আসলেই কী করেছি?</h2>
<p>বর্তমানে অনেকেই মনে করেন, একটি নিউরাল নেটওয়ার্কের ওজন বা প্যারামিটার সংখ্যা (Parameters) অথবা গুণ-যোগ অপারেশন (MACs / FLOPs) কমিয়ে ফেললেই বোধহয় কম্পিউটারের বিদ্যুৎ খরচ (Energy) আপনা-আপনি কমে যাবে। অনেক রিসার্চ পেপারেও শুধু ফাইল সাইজ বা MACs কমেছে দেখে দাবি করা হয় যে মডেলটি "Green AI" বা কম বিদ্যুৎ খরচের হয়ে গেছে—কিন্তু আসল হার্ডওয়্যারে জুল (Joule) বা ওয়াট-ঘণ্টা মেপে দেখা হয় না।</p>
<p><strong>আমাদের গবেষণার মূল প্রশ্ন ছিল:</strong> সাধারণ একটি ল্যাপটপ CPU-তে যখন আমরা আসল হার্ডওয়্যার কাউন্টার দিয়ে বিদ্যুৎ খরচ মাপি, তখন কোন কম্প্রেশন পদ্ধতি আসলেই কতটুকু বিদ্যুৎ বাঁচায়?</p>

<div class="kpi-row">
  <div class="kpi"><div class="num">১০৮টি</div><div class="lbl">মোট ট্রেন ও কম্প্রেস করা মডেল<br/>(২ ডেটাসেট × ২ CNN × ৩ সিড × ৯ ধরন)</div></div>
  <div class="kpi"><div class="num">৩২৪টি রান</div><div class="lbl">আসল CPU হার্ডওয়্যার কাউন্টার মাপ<br/>(মোট ৪,২৪,৬৬০টি ইনফারেন্স)</div></div>
  <div class="kpi"><div class="num">৮৭.৮%</div><div class="lbl">সর্বোচ্চ নেট এনার্জি সাশ্রয়<br/>(ResNet-18 S60+Q, Chest X-Ray)</div></div>
  <div class="kpi"><div class="num">০.৪–৩.৯%</div><div class="lbl">Unstructured Pruning (U50)-এর ফল<br/>(পরিসংখ্যানগতভাবে অর্থহীন!)</div></div>
</div>

<div class="box box-green">
  <strong>এক লাইনে মূল প্রমাণ:</strong> মডেল ফাইলের ভেতরে ৫০% ওজনকে শুধু শূন্য (<code>0</code>) করে দিলে (<strong>U50</strong>) সাধারণ CPU-তে প্রায় কোনো বিদ্যুৎ বাঁচে না (<strong>০.৪%–৩.৯%</strong>)। কিন্তু <strong>Static INT8 Quantization (Q)</strong> কোনো রি-ট্রেনিং ছাড়াই একাই <strong>৪৮.৫%–৭৬.১%</strong> বিদ্যুৎ বাঁচায়, আর ফিজিক্যাল চ্যানেল প্রুনিং + INT8 (<strong>S60+Q</strong>) বাঁচায় <strong>৬৪.৪%–৮৭.৮%</strong>!
</div>

<h2>২. শুরু থেকে শেষ — কীভাবে পুরো কাজটি সম্পন্ন হয়েছে (৪টি ধাপ)</h2>
<ol>
  <li><strong>ধাপ ১ — ডেটাসেট ও বেসলাইন মডেল ট্রেনিং (Kaggle Tesla T4 GPU):</strong> আমরা দুটি ভিন্ন ধরনের ইমেজ ডেটাসেট ব্যবহার করেছি—(ক) <strong>CIFAR-10</strong> (৬০,০০০ ছোট ৩২×৩২ রঙিন ছবি, ১০ ক্লাস) এবং (খ) <strong>Pediatric Chest X-Ray Pneumonia</strong> (৫,৮৫৬টি বড় ২২৪×২২৪ মেডিকেল এক্স-রে, Normal vs Pneumonia)। Chest X-Ray ডেটাসেটে একই রোগীর ছবি যেন train এবং validation দুই ভাগেই পড়ে না যায় (Data Leakage), সেজন্য <strong>২,৯২৮ জন রোগীর ID আলাদা করে</strong> ৯০/১০ ভাগে ভাগ করা হয়েছে (<strong>০ জন রোগী ওভারল্যাপ</strong>)। প্রতিটি ডেটাসেটে <strong>ResNet-18</strong> ও <strong>MobileNetV2</strong> ৩টি আলাদা র‍্যান্ডম সিডে (<code>42, 123, 2025</code>) ট্রেন করা হয়েছে (১২টি বেসলাইন মডেল)।</li>
  <li><strong>ধাপ ২ — ৯ ধরনের কম্প্রেশন (মোট ১০৮টি মডেল):</strong> প্রতিটি বেসলাইন থেকে ৯টি ভার্সন তৈরি করা হয়েছে:
    <ul>
      <li><code>B</code>: সাধারণ FP32 বেসলাইন।</li>
      <li><code>U50</code>: ৫০% ওজন শুধু শূন্য (zero) করে ফাইন-টিউন করা (মডেলের ভেতরের টেনসরের আকার একই থাকে)।</li>
      <li><code>S20, S40, S60</code>: <code>torch-pruning</code> (DepGraph) দিয়ে যথাক্রমে ২০%, ৪০%, ও ৬০% কনভলিউশন চ্যানেল/ফিল্টার <strong>ফিজিক্যালি কেটে বাদ দেওয়া</strong> + ফাইন-টিউনিং।</li>
      <li><code>Q</code>: কোনো রি-ট্রেনিং ছাড়াই সরাসরি FP32 থেকে <strong>Static INT8 Post-Training Quantization (PTQ)</strong> (ওয়েট ও অ্যাক্টিভেশন ৮-বিট)।</li>
      <li><code>S20+Q, S40+Q, S60+Q</code>: ফিজিক্যাল ফিল্টার প্রুনিংয়ের পর Static INT8 কোয়ান্টাইজেশন।</li>
    </ul>
    Kaggle T4 GPU-তে সব ট্রেনিং ও কম্প্রেশনে মোট <strong>৬.৬৭ GPU-ঘণ্টা</strong> (<code>২,৩৩৯.৭৯ kJ</code> = <code>০.৬৫০ kWh</code>) খরচ হয়েছে এবং প্রতিটি মডেলের কম্প্রেশন এনার্জি <code>E_comp</code> রেকর্ড রাখা হয়েছে।
  </li>
  <li><strong>ধাপ ৩ — আসল ল্যাপটপ CPU-তে হার্ডওয়্যার কাউন্টার পরিমাপ:</strong> সব ১০৮টি মডেল TorchScript (<code>.pt</code>) করে লোকাল <strong>Intel Core i5-1135G7 @ 2.40GHz</strong> (৪ কোর, ১৬ জিবি র‍্যাম, Windows 11, PyTorch <code>2.15.0+cpu</code>, <code>onednn</code> ব্যাকএন্ড)-এ সিঙ্গেল-ইমেজ (<code>Batch Size = 1</code>) দিয়ে মাপা হয়েছে। এখানে অনুমাননির্ভর TDP নয়, বরং সরাসরি Windows-এর হার্ডওয়্যার এনার্জি কাউন্টার (<strong><code>CPU:windows_emi</code></strong>, <code>--require-hw</code> গার্ডসহ) ব্যবহার করা হয়েছে। প্রতি সেশনের শুরুতে ২০ সেকেন্ড কম্পিউটারের অলস পাওয়ার (<code>P_idle</code> = ৪.৯৪ W CIFAR-10, ৪.২৫–৪.৩৫ W X-Ray) মেপে সূত্র অনুযায়ী শুধু নিউরাল নেটওয়ার্কের নিখুঁত নেট এনার্জি বের করা হয়েছে:
    <div class="box"><code>প্রতি ইনফারেন্স নেট এনার্জি: e = (E_run - P_idle × T_run) / N</code> &nbsp;&nbsp;|&nbsp;&nbsp; <code>Break-even: N*_v = E_comp,v / (e_B - e_v)</code></div>
    প্রতিটি মডেল ৩ বার করে র‍্যান্ডম ক্রমে (shuffled) মোট <strong>৩২৪টি রান</strong> (৪,২৪,৬৬০টি ইনফারেন্স, ০টি NaN বা ত্রুটিপূর্ণ রো) চালানো হয়েছে। পুরো গবেষণায় মোট বিদ্যুৎ খরচ <strong>০.৬৬৫ kWh</strong> (বাংলাদেশের গ্রিডে প্রায় ৪১২ গ্রাম CO<sub>2</sub>e)।
  </li>
  <li><strong>ধাপ ৪ — পরিসংখ্যানগত যাচাই:</strong> ৩টি র‍্যান্ডম সিডের (<code>n=3</code>) গড়, ৯৫% কনফিডেন্স ইন্টারভাল এবং Holm–Bonferroni সংশোধিত Welch <em>t</em>-টেস্ট (<code>p_Holm</code>) করে সিদ্ধান্ত নেওয়া হয়েছে কোন সাশ্রয়টি আসল আর কোনটি নয়েজ।</li>
</ol>

<h2>৩. পাঁচটি গবেষণা প্রশ্ন (RQ1–RQ5) ও চূড়ান্ত ফলাফল</h2>
<ul>
  <li><strong>RQ1 (Quantization ও Physical Pruning কতটা বাঁচায়?):</strong> Static INT8 (<code>Q</code>) একাই রি-ট্রেনিং ছাড়া <strong>৪৮.৫%–৭৬.১%</strong> নেট এনার্জি বাঁচায় (ResNet-18-এ অ্যাকিউরেসি কমে মাত্র ≤০.৩২ pp)। আর <code>S60+Q</code> বাঁচায় <strong>৬৪.৪%–৮৭.৮%</strong> (<code>p_Holm ≤ 0.0197</code>) এবং ResNet-18-কে ৭.৬–৮.৩ গুণ দ্রুত করে।</li>
  <li><strong>RQ2 (Unstructured Pruning <code>U50</code> কি CPU এনার্জি বাঁচায়?):</strong> <strong>না!</strong> <code>U50</code> করলে জিপ (gzip) ফাইল ৩৭%–৪৫% ছোট দেখায় ঠিকই, কিন্তু আনকম্প্রেসড <code>.pt</code> ফাইল <code>০.০%</code> ছোট হয় এবং ডেন্স CPU কার্নেল শূন্যগুলোসহই সব গুণ-যোগ চালায়। ফলে নেট এনার্জি কমে মাত্র <strong>০.৪%–৩.৯%</strong> (<code>p_Holm = 0.130–1.000</code>, অর্থহীন)।</li>
  <li><strong>RQ3 (কোন সস্তা মেট্রিক এনার্জি সঠিকভাবে বলে?):</strong> প্যারামিটার সংখ্যা বা <strong>MACs ব্যর্থ</strong> (Spearman <code>ρ = 0.558–0.601</code>), কারণ MACs ৮-বিট বনাম ৩২-বিটের পার্থক্য ধরে না। সেরা প্রক্সি হলো <strong>BitOPs</strong> (<code>ρ = 0.971–0.996</code>) এবং রানটাইমে <strong>Median Latency</strong> (<code>ρ = 1.000</code>)।</li>
  <li><strong>RQ4 (কম্প্রেশনের খরচ কবে উঠে আসে — Break-even <code>N*</code>?):</strong> রি-ট্রেনিং না থাকায় <code>Q</code>-এর ক্যালিব্রেশন খরচ (০.৮৭–৩.২৩ kJ) উঠে আসে মাত্র <strong>৪,১২৬–১৭,৯৩৪টি</strong> ইনফারেন্সেই! <code>S60+Q</code>-এর লাগে <strong>১০.১ হাজার–১.৭৫ লাখ</strong> ইনফারেন্স। বিপরীতে <code>U50</code> ফাইন-টিউনিংয়ে ৮.৫–৩৫.২ kJ খরচ করে খরচ তুলতে চায় <strong>৬.৩ লাখ থেকে ৫.০৯ কোটি</strong> ইনফারেন্স!</li>
  <li><strong>RQ5 (CIFAR-10 থেকে Chest X-Ray-তে ট্রান্সফার ও মেডিকেল সতর্কতা):</strong> এনার্জি সাশ্রয়ের র‍্যাংকিং প্রায় হুবহু ট্রান্সফার হয় (ResNet-18 <code>ρ = 1.0000</code>, MobileNetV2 <code>ρ = 0.9524</code>)। Chest X-Ray-তে ResNet-18 <code>S60+Q</code> ওভারফিটিং কমিয়ে অ্যাকিউরেসি আরও <strong>+১.৩৪ pp বাড়িয়ে ৮৭.৫০%</strong> করে এবং স্পেসিফিসিটি ৬৩.১% থেকে ৬৭.৫%-এ তোলে। কিন্তু MobileNetV2-এর depthwise লেয়ারে Static INT8 PTQ-তে স্পেসিফিসিটি কমে যায় (<code>S40+Q</code>-এ ৪৪.০%), তাই মেডিকেল কাজে MobileNetV2-তে FP32 <code>S60</code> (৩৯.৬% সাশ্রয়, ৮৫.১০% অ্যাকিউরেসি) বা QAT ব্যবহার করা নিরাপদ।</li>
</ul>

<table>
  <thead>
    <tr>
      <th>ডেটাসেট ও মডেল</th><th>ভ্যারিয়েন্ট</th><th>টেস্ট অ্যাকিউরেসি</th><th>নেট এনার্জি (mJ/inf)</th><th>সাশ্রয় (%)</th><th>p<sub>Holm</sub></th><th>Break-even N*</th><th>বাংলাদেশ CO<sub>2</sub>e (১M ইনফারেন্স)</th>
    </tr>
  </thead>
  <tbody>
    <tr><td>CIFAR-10 ResNet-18</td><td>B (Baseline)</td><td>94.55%</td><td>202.32</td><td>0.0%</td><td>—</td><td>—</td><td>34.84 kg</td></tr>
    <tr class="ns"><td>CIFAR-10 ResNet-18</td><td>U50 (Unstruct.)</td><td>94.66%</td><td>194.41</td><td>3.9%</td><td>0.130 (ns)</td><td>3,835,890</td><td>33.48 kg</td></tr>
    <tr><td>CIFAR-10 ResNet-18</td><td>Q (INT8 PTQ)</td><td>94.54% (-0.01 pp)</td><td>60.03</td><td><strong>70.3%</strong></td><td>3.2×10<sup>-5</sup></td><td><strong>6,132</strong></td><td>10.34 kg</td></tr>
    <tr class="win"><td>CIFAR-10 ResNet-18</td><td>S60+Q</td><td>93.36% (-1.19 pp)</td><td><strong>28.53</strong></td><td><strong>85.9%</strong></td><td>4.4×10<sup>-5</sup></td><td>80,031</td><td><strong>4.91 kg</strong></td></tr>
    <tr><td>CIFAR-10 MobileNetV2</td><td>B / U50</td><td>92.10% / 91.63%</td><td>167.42 / 166.71</td><td>0.0% / 0.4%</td><td>1.000 (ns)</td><td>50,860,305</td><td>28.83 kg</td></tr>
    <tr class="win"><td>CIFAR-10 MobileNetV2</td><td>Q / S60+Q</td><td>91.77% / 90.48%</td><td>86.17 / <strong>59.54</strong></td><td>48.5% / <strong>64.4%</strong></td><td>0.0046 / 0.0038</td><td>17,501 / 175,298</td><td>14.84 / <strong>10.25 kg</strong></td></tr>
    <tr><td>Chest X-Ray ResNet-18</td><td>B / U50</td><td>86.16% / 86.27%</td><td>556.24 / 546.51</td><td>0.0% / 1.7%</td><td>1.000 (ns)</td><td>629,517</td><td>95.80 kg</td></tr>
    <tr><td>Chest X-Ray ResNet-18</td><td>Q (INT8 PTQ)</td><td>85.84% (-0.32 pp)</td><td>132.91</td><td><strong>76.1%</strong></td><td>0.0197</td><td><strong>4,126</strong></td><td>22.89 kg</td></tr>
    <tr class="win"><td>Chest X-Ray ResNet-18</td><td>S60+Q</td><td><strong>87.50% (+1.34 pp)</strong></td><td><strong>67.71</strong></td><td><strong>87.8%</strong></td><td>0.0197</td><td>10,078</td><td><strong>11.66 kg</strong></td></tr>
    <tr><td>Chest X-Ray MobileNetV2</td><td>B / U50</td><td>84.62% / 84.46%</td><td>304.22 / 294.79</td><td>0.0% / 3.1%</td><td>1.000 (ns)</td><td>1,671,123</td><td>52.39 kg</td></tr>
    <tr class="win"><td>Chest X-Ray MobileNetV2</td><td>S60 (FP32) / S60+Q</td><td>85.10% / 82.80%</td><td>183.75 / <strong>85.26</strong></td><td>39.6% / <strong>72.0%</strong></td><td>0.0369 / 0.0086</td><td>50,017 / 33,402</td><td>31.66 / <strong>14.68 kg</strong></td></tr>
  </tbody>
</table>

<div class="fig-grid">
  <div class="fig"><img src="{c10_pareto}"/><div class="fig-cap">চিত্র ১: CIFAR-10 অ্যাকিউরেসি বনাম নেট CPU এনার্জি প্যারেটো ফ্রন্ট।</div></div>
  <div class="fig"><img src="{u50_chart}"/><div class="fig-cap">চিত্র ২: U50 (০.৪–৩.৯%) বনাম INT8 Q ও S60+Q (৬৪–৮৮%) তুলনা।</div></div>
  <div class="fig"><img src="{xr_pareto}"/><div class="fig-cap">চিত্র ৩: Chest X-Ray প্যারেটো — ResNet-18 S60+Q সর্বোচ্চ অ্যাকিউরেসি ও সর্বনিম্ন এনার্জিতে।</div></div>
  <div class="fig"><img src="{cross_chart}"/><div class="fig-cap">চিত্র ৪: CIFAR-10 থেকে Chest X-Ray এনার্জি-সাশ্রয় ট্রান্সফার (ρ ≥ 0.952)।</div></div>
</div>

<div class="page-break"></div>

<h2>৪. ১০ মিনিটের প্রেজেন্টেশন গাইড — স্লাইড ভাগ ও বাংলায় বলার স্ক্রিপ্ট</h2>
<p>আমাদের ফাইনাল Canva স্লাইডটি মোট <strong>৮টি স্লাইডে</strong> সাজানো হয়েছে—শুরুতে <strong>Welcome (Slide 1)</strong>, মাঝে <strong>৬টি মেইন স্লাইড (আপনার ৩টি + Suraiya-র ৩টি)</strong> এবং শেষে <strong>Thank You (Slide 8)</strong>। ১০ মিনিটের বরাদ্দ সময়ে দুজনের প্রায় ৪.৫ মিনিট করে বলার আদর্শ স্ক্রিপ্ট নিচে দেওয়া হলো:</p>

<div class="script-card">
  <div class="script-head">Slide 1: Welcome & Team Intro (২০ সেকেন্ড) <span class="speaker sp-both">Arif শুরু করবেন</span></div>
  <p>"আসসালামু আলাইকুম স্যার ও সবাইকে স্বাগতম। আমি মোঃ আরিফ খান এবং আমার টিমমেট সুরাইয়া করিম। আমাদের CSE 478 ল্যাব প্রজেক্টের বিষয় হলো—<em>Does Neural Network Compression Actually Save Energy?</em> প্রেজেন্টেশনের প্রথম অংশ (স্লাইড ২–৪) আমি উপস্থাপন করব এবং ক্লিনিক্যাল ও পরবর্তী অংশ (স্লাইড ৫–৭) সুরাইয়া উপস্থাপন করবে।"</p>
</div>

<div class="script-card">
  <div class="script-head">Slide 2 (Main 1): Problem, Literature Gap & Research Questions (১.৫ মিনিট) <span class="speaker sp-arif">Part 1 · Md. Arif Khan</span></div>
  <p>"বেশিরভাগ মডেল কম্প্রেশন পেপারে—যেমন আমাদের বেস পেপার Shabir et al. (2025)-এও—শুধু প্যারামিটার, MACs বা জিপ ফাইল সাইজ কমিয়ে দাবি করা হয় মডেলটি গ্রিন বা কম বিদ্যুৎ খরচের হয়েছে, কিন্তু আসল হার্ডওয়্যারে এনার্জি মাপা হয় না। অথচ সাধারণ CPU-তে ওয়েট জিরো করে দিলে ডেন্স কার্নেল শূন্যগুলোসহই সব গুণ-যোগ চালায়, অন্যদিকে INT8 SIMD ইনস্ট্রাকশন একই MACs-এ এনার্জি বহু গুণ কমিয়ে দেয়। তাই আমরা ৫টি প্রশ্ন পরীক্ষা করেছি: (১) স্ট্যাটিক INT8, ফিজিক্যাল প্রুনিং ও S+Q কত এনার্জি বাঁচায়; (২) U50 কি আসলেই এনার্জি বাঁচায়; (৩) কোন সস্তা প্রক্সি এনার্জি বলতে পারে; (৪) Break-even N* কত; এবং (৫) CIFAR-10-এর ফলাফল Chest X-Ray-তে ট্রান্সফার হয় কি না।"</p>
</div>

<div class="script-card">
  <div class="script-head">Slide 3 (Main 2): Methodology & Hardware Energy Measurement (১.৫ মিনিট) <span class="speaker sp-arif">Part 1 · Md. Arif Khan</span></div>
  <p>"আমরা ResNet-18 এবং MobileNetV2—এই দুটি ভিন্ন আর্কিটেকচার CIFAR-10 (৩২×৩২) এবং Chest X-Ray Pneumonia (২২৪×২২৪)-তে ৩টি আলাদা র‍্যান্ডম সিডে ট্রেন করেছি। X-Ray-তে ডেটা লিকেজ বন্ধ করতে ২,৯২৮ জন রোগীর ID আলাদা করে স্প্লিট করা হয়েছে (০ রোগী ওভারল্যাপ)। প্রতিটি বেসলাইন থেকে ৯টি ভার্সন—B, U50 (৫০% জিরো ওয়েট), ফিজিক্যাল DepGraph প্রুনিং S20/S40/S60, স্ট্যাটিক FX INT8 Q, এবং S20/40/60+Q—মোট ১০৮টি মডেল তৈরি হয়েছে। এরপর Intel i5-1135G7 CPU-তে PyTorch <code>onednn</code> ব্যাকএন্ড ও আসল Windows EMI হার্ডওয়্যার কাউন্টার (<code>CPU:windows_emi</code>, <code>--require-hw</code> গার্ডসহ) দিয়ে ৩২৪টি র‍্যান্ডমাইজড রানে ৪,২৪,৬৬০টি ইনফারেন্স মেপেছি। প্রতি সেশনে ২০ সেকেন্ড idle পাওয়ার বিয়োগ করে নিখুঁত নেট এনার্জি বের করা হয়েছে।"</p>
</div>

<div class="script-card">
  <div class="script-head">Slide 4 (Main 3): CIFAR-10 Results & U50 Audit (১.৫ মিনিট) <span class="speaker sp-arif">Part 1 · Md. Arif Khan → Handover</span></div>
  <p>"CIFAR-10-এ দেখা যায়, কোনো রি-ট্রেনিং ছাড়াই Static INT8 (<code>Q</code>) ResNet-18-এ মাত্র ০.০১ pp অ্যাকিউরেসি হারিয়ে ৭০.৩% এবং MobileNetV2-তে ৪৮.৫% এনার্জি বাঁচায়। আর ৬০% ফিজিক্যাল প্রুনিং + INT8 (<code>S60+Q</code>) ResNet-18-এ ৮৫.৯% (২০২.৩ থেকে ২৮.৫ mJ, ৭.৬× দ্রুত, ৪৪.৯ থেকে ১.৯৩ MB) এবং MobileNetV2-তে ৬৪.৪% এনার্জি বাঁচায়। বিপরীতে <code>U50</code>-তে ৫০% ওয়েট জিরো করেও এনার্জি কমে মাত্র ৩.৯% (ResNet-18) ও ০.৪% (MobileNetV2), যা পরিসংখ্যানগতভাবে অর্থহীন (<code>p_Holm ≥ 0.130</code>)। এবার ক্লিনিক্যাল Chest X-Ray এবং পরবর্তী ফলাফলের জন্য আমি সুরাইয়াকে অনুরোধ করছি।"</p>
</div>

<div class="script-card">
  <div class="script-head">Slide 5 (Main 4): Chest X-Ray Clinical Results & Pareto Frontier (১.৫ মিনিট) <span class="speaker sp-suraiya">Part 2 · Suraiya Karim</span></div>
  <p>"ধন্যবাদ আরিফ। Chest X-Ray ডেটাসেটে ResNet-18 <code>S60+Q</code> সবচেয়ে চমকপ্রদ ফলাফল দিয়েছে—এটি ৮৭.৮% নেট এনার্জি বাঁচিয়ে (৫৫৬.২ থেকে ৬৭.৭ mJ, ৮.৩× দ্রুত, <code>p_Holm = 0.0197</code>) শুধু এনার্জিই কমায়নি, বরং ওভার-প্যারামিটারাইজড ফিল্টার কেটে রেগুলারাইজারের কাজ করায় টেস্ট অ্যাকিউরেসি আরও +১.৩৪ pp বেড়ে ৮৭.৫০% হয়েছে এবং স্পেসিফিসিটি ৬৩.১% থেকে ৬৭.৫%-এ উঠেছে (সেনসিটিভিটি ৯৯.৫% রেখেই)। তবে ডানদিকের প্যারেটো প্লটে দেখুন—MobileNetV2-তে <code>S60+Q</code> ৭২.০% এনার্জি বাঁচালেও স্ট্যাটিক INT8 PTQ depthwise লেয়ারে স্পেসিফিসিটি কমিয়ে দেয় (৪৪.০% পর্যন্ত)। তাই মেডিকেল কাজে MobileNetV2-তে FP32 <code>S60</code> (৩৯.৬% সাশ্রয়) অথবা QAT ব্যবহার করা উচিত।"</p>
</div>

<div class="script-card">
  <div class="script-head">Slide 6 (Main 5): Proxy Validity & Break-Even Analysis (১.৫ মিনিট) <span class="speaker sp-suraiya">Part 2 · Suraiya Karim</span></div>
  <p>"তৃতীয় গবেষণা প্রশ্নে (ডান-উপরের প্লট) দেখা যায়, FP32 আর INT8 একসাথে তুলনা করলে MACs বা প্যারামিটার দিয়ে এনার্জি অনুমান করা যায় না (Spearman <code>ρ = 0.558–0.601</code>)। কারণ INT8-এ MACs ০% কমলেও এনার্জি ৪৯–৭৬% কমে। বরং স্ট্যাটিক প্রক্সি হিসেবে <strong>BitOPs</strong> (<code>ρ = 0.971–0.996</code>) এবং রানটাইমে <strong>Median Latency</strong> (<code>ρ = 1.000</code>) প্রায় নিখুঁত। আর Break-even প্লটে (ডান-নিচে) দেখুন—ক্লাউড প্রশিক্ষণ ও কম্প্রেশনের খরচ তুলতে রি-ট্রেনিংবিহীন <code>Q</code>-এর লাগে মাত্র ৪,১২৬ থেকে ১৭,৯৩৪টি ইনফারেন্স! আর <code>S60+Q</code>-এর লাগে ১০.১ হাজার–১.৭৫ লাখ। অথচ <code>U50</code>-এর খরচ তুলতে ৫.০৯ কোটি ইনফারেন্স লেগে যায়।"</p>
</div>

<div class="script-card">
  <div class="script-head">Slide 7 (Main 6): Cross-Task Transfer, Carbon Impact & Conclusion (১.৫ মিনিট) <span class="speaker sp-suraiya">Part 2 · Suraiya Karim</span></div>
  <p>"পঞ্চম প্রশ্নে (ডানের চার্ট) CIFAR-10 থেকে Chest X-Ray-তে এনার্জি-সাশ্রয় র‍্যাংকিং প্রায় হুবহু ট্রান্সফার হয়েছে—ResNet-18-এ <code>ρ = 1.000</code> ও MobileNetV2-এ <code>ρ = 0.952</code>। বাংলাদেশের গ্রিড কার্বন (৬২০ g CO<sub>2</sub>e/kWh) হিসাবে প্রতি ১০ লাখ এক্স-রে ইনফারেন্সে ResNet-18 <code>S60+Q</code> কার্বন নিঃসরণ ৯৫.৮ কেজি থেকে ১১.৭ কেজিতে নামিয়ে আনে। পরিশেষে ৩টি ব্যবহারিক নিয়ম: (১) সবসময় আগে Static INT8 <code>Q</code> চালান; (২) আরও সাশ্রয় চাইলে ফিজিক্যাল প্রুনিং + INT8 (<code>S60+Q</code>) যোগ করুন তবে মেডিকেলে স্পেসিফিসিটি চেক করবেন; (৩) ডেন্স CPU-তে Unstructured <code>U50</code> এড়িয়ে চলুন।"</p>
</div>

<div class="script-card">
  <div class="script-head">Slide 8: Thank You & Q&A (২০ সেকেন্ড) <span class="speaker sp-both">উভয়ে</span></div>
  <p>"ধন্যবাদ স্যার এবং সবাইকে। এখন আমরা আপনাদের যেকোনো প্রশ্নের উত্তর দেওয়ার জন্য প্রস্তুত।"</p>
</div>

<h2>৫. ১৩.১২.২৬ প্রজেক্ট রিপোর্ট জমা ও ফোল্ডার চেকলিস্ট</h2>
<div class="box box-warn">
  <ul>
    <li><strong>যে PDF-টি প্রিন্ট করে জমা দেবেন:</strong> <code>report/IEEE_Conference_Paper.pdf</code> (৮ পৃষ্ঠা, কঠোর <strong>IEEE two-column</strong> ফরম্যাটে)।</li>
    <li><strong>স্যারের বলা ৮টি বাধ্যতামূলক সেকশন যাচাই (সবগুলো যুক্ত আছে):</strong> (১) Abstract, (২) I. Introduction, (৩) II. Literature Review, (৪) III. Methodology, (৫) IV. Results and Discussion, (৬) V. Conclusion, (৭) VI. Individual Contributions of Each Group Member, (৮) References।</li>
    <li><strong>জমা দেওয়ার সময়:</strong> <strong>১৩.১২.২৬, দুপুর ১২:৪৫ – ১:৩০</strong> (প্রিন্টেড কপি)।</li>
    <li><strong>স্লাইড ফাইল:</strong> Canva লাইভ এডিট লিংকের পাশাপাশি ব্যাকআপ হিসেবে <code>report/CSE478_Presentation_Canva.pdf</code> ও <code>CSE478_Presentation_Canva.pptx</code> রাখা আছে।</li>
    <li><strong>নিরাপত্তা সতর্কতা:</strong> প্রজেক্ট ফোল্ডার জিপ করে জমা দিলে বা GitHub/ড্রাইভে আপলোড করলে অবশ্যই <code>kaggle_er_token</code> ফাইল/ফোল্ডারটি বাদ দেবেন!</li>
  </ul>
</div>

<h2>৬. ভাইভা প্রস্তুতি — স্যারের সম্ভাব্য ১২টি প্রশ্ন ও সংক্ষিপ্ত উত্তর</h2>
<div class="qa"><strong>১. MACs বা Parameters কমালেই কি CPU এনার্জি কমে না?</strong> — না। এনার্জি নির্ভর করে হার্ডওয়্যারে কী ইনস্ট্রাকশন চলছে তার ওপর। <code>Q</code>-তে MACs ০% কমলেও ৩২-বিট থেকে ৮-বিট SIMD-এ নামায় ৪৮.৫%–৭৬.১% এনার্জি বাঁচে; বিপরীতে <code>U50</code>-তে শূন্য ওজনগুলোসহই ডেন্স কার্নেল গুণ চালায়।</div>
<div class="qa"><strong>২. Unstructured (<code>U50</code>) বনাম Structured (<code>S20/40/60</code>) প্রুনিংয়ের পার্থক্য কী?</strong> — Unstructured শুধু ওজনকে <code>0</code> করে (টেনসরের শেপ একই থাকে); Structured (<code>torch-pruning</code> DepGraph) পুরো চ্যানেল/ফিল্টার ফিজিক্যালি কেটে মডেল ও ম্যাট্রিক্সকে সত্যিকার অর্থেই ছোট করে।</div>
<div class="qa"><strong>৩. Chest X-Ray-তে Patient-Grouped Split কেন জরুরি ছিল?</strong> — একই রোগীর একাধিক এক্স-রে train ও val-এ থাকলে ডেটা লিকেজ হয় এবং ভুয়া অ্যাকিউরেসি আসে। ২,৯২৮ জন রোগী আলাদা করায় train-val ওভারল্যাপ <strong>০</strong>।</div>
<div class="qa"><strong>৪. Idle Power কেন বিয়োগ করেছেন?</strong> — Windows OS ও ব্যাকগ্রাউন্ড সিস্টেম ৪.২৫–৪.৯৪ W খরচ করে। ২০ সেকেন্ড idle মেপে বিয়োগ করায় শুধু নিউরাল নেটওয়ার্কের নিজস্ব এনার্জি পাওয়া গেছে (Gross এনার্জিতেও আপেক্ষিক সাশ্রয় হুবহু একই: ৮৫.৮% বনাম ৮৫.৯%)।</div>
<div class="qa"><strong>৫. এনার্জি কি অনুমান করেছেন নাকি হার্ডওয়্যারে মেপেছেন?</strong> — ১০০% হার্ডওয়্যার কাউন্টার (<code>CPU:windows_emi</code>, <code>--require-hw</code> গার্ডসহ) দিয়ে মেপেছি; ০টি TDP-অনুমানিত রো।</div>
<div class="qa"><strong>৬. ResNet-18 (৮৫.৯–৮৭.৮%) কেন MobileNetV2 (৬৪.৪–৭২.০%)-এর চেয়ে বেশি এনার্জি বাঁচায়?</strong> — ResNet-18-এর ঘন 3×3 কনভলিউশন <code>onednn</code> INT8 AVX2/VNNI-তে দারুণ দ্রুত চলে এবং ১.৯৩ MB হয়ে L2/L3 ক্যাশে এঁটে যায়; MobileNetV2-এর depthwise লেয়ার মেমরি-ব্যান্ডউইথ বাউন্ড।</div>
<div class="qa"><strong>৭. CIFAR-10 MobileNetV2-এ <code>S40+Q</code> (69.70 mJ) কেন <code>S20+Q</code> (68.34 mJ)-এর চেয়ে সামান্য বেশি নিল?</strong> — ৪০% ইউনিফর্ম প্রুনিংয়ে চ্যানেল সংখ্যা ৮-এর SIMD গুণিতকের সাথে অসমঞ্জস হওয়ায় ভেক্টর লেন পুরো ব্যবহার হয় না।</div>
<div class="qa"><strong>৮. X-Ray-তে ResNet-18 <code>S60+Q</code>-এর অ্যাকিউরেসি (৮৭.৫০%) বেসলাইনের (৮৬.১৬%) চেয়ে বাড়ল কীভাবে?</strong> — টেস্ট সেটে Normal ইমেজ বেশি (৩৭.৫%)। ফিজিক্যাল প্রুনিং অতিরিক্ত প্যারামিটার কেটে রেগুলারাইজারের কাজ করায় ওভারফিটিং কমে Specificity ৬৩.১% থেকে ৬৭.৫%-এ উঠেছে।</div>
<div class="qa"><strong>৯. কিন্তু MobileNetV2 X-Ray-তে INT8 করলে Specificity কমল কেন?</strong> — Depthwise + ReLU6 অ্যাক্টিভেশন রেঞ্জ সরু হওয়ায় Static PTQ কোয়ান্টাইজেশন নয়েজ বাড়িয়ে দেয়; তাই সেখানে FP32 <code>S60</code> বা ভবিষ্যতে QAT ব্যবহারযোগ্য।</div>
<div class="qa"><strong>১০. BitOPs কী এবং এটি MACs-এর চেয়ে ভালো কেন?</strong> — <code>BitOPs = MACs × b_w × b_a</code> (FP32-তে ১০২৪, INT8-তে ৬৪ — ১৬× কম)। এটি প্রুনিং ও কোয়ান্টাইজেশন দুইটিই ধরে (<code>ρ = 0.971–0.996</code>)।</div>
<div class="qa"><strong>১১. Break-even <code>N*</code> কীভাবে হিসাব করেছেন?</strong> — <code>N*_v = E_comp,v / (e_B - e_v)</code> (GPU ট্রেনিং/ফাইন-টিউনিং + PTQ এনার্জি ভাগ প্রতি ইনফারেন্স CPU সাশ্রয়)।</div>
<div class="qa"><strong>১২. ৩টি Seed ও Holm–Bonferroni Correction কেন নিয়েছেন?</strong> — এক সিডের ফলাফল র‍্যান্ডম হতে পারে; তাই ৩টি স্বাধীন সিডে ৯৫% <em>t</em>-CI এবং ৮টি তুলনার False Positive ঠেকাতে Holm–Bonferroni সংশোধন ব্যবহার করা হয়েছে।</div>

</body>
</html>
"""


def main() -> None:
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(build_html(), encoding="utf-8")
    print(f"Wrote Bangla HTML: {OUT_HTML}")


if __name__ == "__main__":
    main()
