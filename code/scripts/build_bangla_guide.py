"""Generate a beginner-friendly, crystal-clear A4 Bangla guide HTML (converted to PDF via Chrome)."""
from __future__ import annotations

import base64
from pathlib import Path

ROOT = Path(r"D:\NNFS_Lab_Proposal")
RESULTS = ROOT / "results"
OUT_HTML = Path(
    r"C:\Users\arifk\.gemini\antigravity\brain\702d81e1-b3c6-4f62-843c-7306d96f1f26\scratch\CSE478_Bangla_Full_Guide.html"
)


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
<title>CSE 478 সহজ বাংলা প্রজেক্ট গাইড — কী করেছি, কেন করেছি, কীভাবে করেছি ও ফলাফল</title>
<style>
  @page {{
    size: A4;
    margin: 15mm 14mm 15mm 14mm;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: "Nirmala UI", "Segoe UI", Arial, sans-serif;
    font-size: 10.4pt;
    line-height: 1.62;
    color: #1E293B;
    background: #FFFFFF;
  }}
  .cover {{
    border: 2px solid #1B365D;
    border-top: 8px solid #1B365D;
    border-radius: 8px;
    padding: 15px 18px;
    margin-bottom: 16px;
    background: #F8FAFC;
  }}
  .pill {{
    display: inline-block;
    font-size: 8.5pt;
    font-weight: 700;
    color: #0F766E;
    background: #CCFBF1;
    padding: 2px 10px;
    border-radius: 99px;
    margin-bottom: 6px;
  }}
  h1 {{
    font-size: 17.5pt;
    color: #1B365D;
    line-height: 1.32;
    margin-bottom: 6px;
  }}
  .subtitle {{
    font-size: 9.8pt;
    color: #475569;
    margin-bottom: 8px;
  }}
  .meta {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
    font-size: 9.3pt;
    border-top: 1px solid #CBD5E1;
    padding-top: 8px;
    color: #334155;
  }}
  h2 {{
    font-size: 13.2pt;
    color: #1B365D;
    border-bottom: 2px solid #1B365D;
    padding-bottom: 4px;
    margin: 18px 0 9px 0;
    break-after: avoid;
  }}
  h3 {{
    font-size: 10.8pt;
    color: #0F766E;
    margin: 11px 0 5px 0;
    break-after: avoid;
  }}
  p {{ margin-bottom: 8px; }}
  ul, ol {{ margin: 4px 0 10px 22px; }}
  li {{ margin-bottom: 5px; }}
  .analogy-grid {{
    display: grid;
    grid-template-columns: 1fr;
    gap: 8px;
    margin: 9px 0 12px 0;
  }}
  .analogy {{
    border: 1px solid #CBD5E1;
    border-left: 5px solid #0F766E;
    border-radius: 6px;
    padding: 9px 12px;
    background: #F8FAFC;
    break-inside: avoid;
  }}
  .analogy.bad {{ border-left-color: #DC2626; background: #FFF5F5; }}
  .analogy.best {{ border-left-color: #1B365D; background: #EFF6FF; }}
  .box {{
    border-left: 4px solid #1B365D;
    background: #F1F5F9;
    padding: 10px 13px;
    margin: 9px 0 12px 0;
    border-radius: 0 6px 6px 0;
    break-inside: avoid;
  }}
  .box-green {{ border-left-color: #0F766E; background: #F0FDFA; }}
  .box-warn {{ border-left-color: #D97706; background: #FFFBEB; }}
  .kpi-row {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 8px;
    margin: 10px 0 13px 0;
    break-inside: avoid;
  }}
  .kpi {{
    border: 1px solid #CBD5E1;
    border-top: 3px solid #1B365D;
    border-radius: 6px;
    padding: 8px;
    background: #F8FAFC;
    text-align: center;
  }}
  .kpi .big {{ font-size: 14pt; font-weight: 800; color: #1B365D; }}
  .kpi .lbl {{ font-size: 8.5pt; color: #475569; margin-top: 2px; line-height: 1.35; }}
  .rq-card {{
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    padding: 8px 11px;
    margin-bottom: 7px;
    background: #FFFFFF;
    break-inside: avoid;
  }}
  .rq-q {{ font-weight: 700; color: #1B365D; font-size: 10.1pt; margin-bottom: 2px; }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 8px 0 12px 0;
    font-size: 9pt;
    break-inside: avoid;
  }}
  th {{
    background: #1B365D;
    color: #FFFFFF;
    text-align: left;
    padding: 5.5px 7px;
    font-weight: 700;
  }}
  td {{
    border-bottom: 1px solid #E2E8F0;
    padding: 5px 7px;
    vertical-align: top;
  }}
  tr:nth-child(even) td {{ background: #F8FAFC; }}
  tr.win td {{ background: #ECFDF5; font-weight: 600; }}
  tr.ns td {{ background: #FFF1F2; }}
  .fig-card {{
    border: 1px solid #CBD5E1;
    border-radius: 7px;
    padding: 9px 11px;
    margin-bottom: 11px;
    background: #FFFFFF;
    break-inside: avoid;
  }}
  .fig-card img {{
    display: block;
    width: 96%;
    max-height: 235px;
    object-fit: contain;
    margin: 0 auto 7px auto;
  }}
  .fig-explain {{
    font-size: 9.4pt;
    background: #F8FAFC;
    border-left: 3px solid #0F766E;
    padding: 6px 10px;
    color: #1E293B;
  }}
  .qa {{
    border: 1px solid #E2E8F0;
    border-radius: 6px;
    padding: 7px 10px;
    margin-bottom: 7px;
    background: #F8FAFC;
    break-inside: avoid;
  }}
  .qa strong {{ color: #1B365D; }}
  code {{
    font-family: Consolas, monospace;
    font-size: 8.9pt;
    background: #E2E8F0;
    padding: 1px 4px;
    border-radius: 3px;
    color: #0F172A;
  }}
  .page-break {{ page-break-before: always; }}
</style>
</head>
<body>

<div class="cover">
  <div class="pill">CSE 478 (NNFS Lab) · একদম সহজ বাংলা সহায়িকা (শুধু বোঝার জন্য)</div>
  <h1>আমাদের প্রজেক্ট কী, কেন করেছি, কীভাবে করেছি এবং ফলাফল কী?</h1>
  <div class="subtitle"><strong>প্রজেক্টের ইংরেজি নাম:</strong> Does Neural Network Compression Actually Save Energy? Pruning and INT8 Quantization of CNNs for Inference on a Commodity CPU</div>
  <div class="meta">
    <div><strong>দল (Sec 3, Intake 51):</strong> Md. Arif Khan (22235103118) ও Suraiya Karim (22235103254)</div>
    <div><strong>সুপারভাইজার:</strong> Adnan Sakib, Lecturer · <strong>রিপোর্ট জমা:</strong> ১৩.১২.২৬ (১২:৪৫–১:৩০)</div>
  </div>
</div>

<h2>অধ্যায় ১ — একদম সহজ বাংলায়: আমরা কী নিয়ে কাজ করছি এবং কেন করছি?</h2>

<p>ধরুন, আপনি ফোনে বা সাধারণ একটি ল্যাপটপে এমন একটি AI সফটওয়্যার চালাতে চান যেটি একটি ছবি দেখে বলে দেবে ছবিটা কি বিড়াল নাকি গাড়ি, অথবা একটি বুকের এক্স-রে (Chest X-Ray) দেখে বলে দেবে রোগীর নিউমোনিয়া আছে কি না। এই কাজগুলো যে নিউরাল নেটওয়ার্ক দিয়ে করা হয়, তাকে বলে <strong>CNN (Convolutional Neural Network)</strong>।</p>

<p><strong>সমস্যা কোথায়?</strong> ভালো নির্ভুলতা (Accuracy) দেয় এমন CNN মডেলগুলো আকারে অনেক বড় হয় এবং ভেতরে কোটি কোটি হিসাব (গুণ-যোগ) থাকে। বড় সুপারকম্পিউটার বা দামি GPU ছাড়া আপনার সাধারণ ল্যাপটপের CPU-তে এই মডেলগুলো চালাতে গেলে সময় বেশি লাগে এবং <strong>ব্যাটারি বা বিদ্যুৎ (Energy) অনেক বেশি খরচ হয়</strong>।</p>

<p>এই মডেলগুলোকে ছোট ও হালকা করার টেকনিককে বলে <strong>Model Compression (মডেল কম্প্রেশন)</strong>। সাধারণত দুটি উপায়ে মডেল ছোট করা হয়—(১) <strong>Pruning (প্রুনিং)</strong> এবং (২) <strong>Quantization (কোয়ান্টাইজেশন)</strong>। কিন্তু অনেকেই একটা ভুল ধারণা নিয়ে বসে থাকে! বইয়ের একটি সহজ উদাহরণ দিয়ে পুরো ব্যাপারটা বুঝুন:</p>

<div class="analogy-grid">
  <div class="analogy bad">
    <strong>১. Unstructured Pruning (<code>U50</code>) — রাবার দিয়ে লেখা মোছা:</strong><br/>
    ধরুন আপনার হাতে ৫০০ পাতার একটি মোটা বই আছে। আপনি বইয়ের অর্ধেক (৫০%) শব্দ রাবার দিয়ে মুছে সাদা করে দিলেন (অর্থাৎ ওজনগুলোকে শুধু <code>0</code> করে দিলেন)। বইটা কিন্তু দেখতে আগের মতোই ৫০০ পাতার মোটা রয়ে গেল! সাধারণ কম্পিউটার CPU-তে চালাতে গেলে CPU প্রতিটা শূন্যের সাথেও গুণ করে। তাই পাতার সংখ্যা না কমায় বিদ্যুৎ খরচও তেমন কমে না!
  </div>
  <div class="analogy">
    <strong>২. Structured / Physical Pruning (<code>S20, S40, S60</code>) — কাঁচি দিয়ে পাতা কেটে বাদ দেওয়া:</strong><br/>
    এখানে আপনি রাবার দিয়ে না মুছে কাঁচি দিয়ে বইয়ের ২০%, ৪০% বা ৬০% অপ্রয়োজনীয় পাতা (চ্যানেল/ফিল্টার) আসলেই কেটে ফেলে দিলেন। এবার বইটা সত্যিই পাতলা ও হালকা হয়ে গেল। ফলে CPU-তে হিসাব কম করতে হয় এবং বিদ্যুৎও বাঁচে।
  </div>
  <div class="analogy best">
    <strong>৩. Static INT8 Quantization (<code>Q</code>) — বড় দশমিক বাদ দিয়ে ছোট পূর্ণসংখ্যায় হিসাব:</strong><br/>
    আসল মডেলগুলো প্রতিটি সংখ্যা ৩২-বিট দশমিকে রাখে (যেমন <code>3.14159265</code>)। Quantization-এ আমরা সেই বড় সংখ্যাগুলোকে ছোট ৮-বিট পূর্ণসংখ্যায় (যেমন <code>3</code>, <code>-5</code>) নামিয়ে আনি। আধুনিক ল্যাপটপ CPU-তে ৮-বিটের হিসাব একসাথে অনেকগুলো করা যায়—ফলে কোনো পাতা না কেটেও বিদ্যুৎ খরচ অর্ধেকের বেশি কমে যায়!
  </div>
</div>

<div class="box box-warn">
  <strong>আমরা এই গবেষণাটা কেন করেছি? (মূল গ্যাপ):</strong><br/>
  আগে অনেক গবেষণাপত্রে (যেমন আমাদের বেস পেপার <em>Shabir et al., 2025</em>) গবেষকেরা মডেল ছোট করে শুধু দেখেছেন ফাইল সাইজ (MB) বা অপারেশন সংখ্যা (MACs) কত কমেছে। তাঁরা ধরেই নিয়েছেন "যেহেতু ফাইল বা অঙ্ক কমেছে, তাই নিশ্চয়ই বিদ্যুৎও কমেছে"—কিন্তু কেউ ল্যাপটপ CPU-তে <strong>আসল বিদ্যুৎ মিটার (Hardware Energy Counter) লাগিয়ে মেপে দেখেননি</strong>! আমরা সেটাই সরাসরি মেপে দেখেছি যে আসলেই কোন পদ্ধতিতে কতটুকু বিদ্যুৎ বাঁচে, আর কোন পদ্ধতি শুধু কাগজে-কলমে দেখায় কিন্তু বাস্তবে কোনো বিদ্যুৎ বাঁচায় না।
</div>

<div class="kpi-row">
  <div class="kpi"><div class="big">১০৮টি</div><div class="lbl">মোট ট্রেন ও ছোট করা মডেল তৈরি করেছি</div></div>
  <div class="kpi"><div class="big">৩২৪ বার</div><div class="lbl">ল্যাপটপ CPU-তে আসল বিদ্যুৎ মেপেছি</div></div>
  <div class="kpi"><div class="big">৪,২৪,৬৬০</div><div class="lbl">মোট ছবি প্রসেস করে টেস্ট করেছি</div></div>
  <div class="kpi"><div class="big">৮৭.৮%</div><div class="lbl">সর্বোচ্চ বিদ্যুৎ সাশ্রয় প্রমাণিত হয়েছে</div></div>
</div>

<h2>অধ্যায় ২ — কঠিন ইংরেজি শব্দগুলোর একদম সহজ বাংলা মানে</h2>
<table>
  <thead>
    <tr><th style="width:24%;">শব্দ (Term)</th><th>সহজ বাংলায় অর্থ (কী বোঝায়)</th></tr>
  </thead>
  <tbody>
    <tr><td><strong><code>B</code> (Baseline)</strong></td><td>কোনো কম্প্রেশন ছাড়া আসল পূর্ণাঙ্গ মডেল (৩২-বিট FP32)। এর সাথেই বাকি সবার তুলনা করা হয়।</td></tr>
    <tr><td><strong><code>U50</code> (Unstructured)</strong></td><td>৫০% ওজন শুধু <code>0</code> করে দেওয়া। ফাইলের আকার ভেতরে একই থাকে; জিপ করলে ছোট দেখায়, কিন্তু CPU-তে কাজ কমে না।</td></tr>
    <tr><td><strong><code>S20 / S40 / S60</code></strong></td><td>ফিজিক্যালি ২০%, ৪০% বা ৬০% নিউরন/ফিল্টার কেটে বাদ দেওয়া (<code>DepGraph</code> টুল দিয়ে যাতে লেয়ার ভেঙে না যায়)।</td></tr>
    <tr><td><strong><code>Q</code> (Static INT8 PTQ)</strong></td><td>মডেলকে নতুন করে ট্রেন না করেই (Zero retraining) সব ওজন ও সিগন্যালকে ৩২-বিট থেকে ৮-বিটে নামিয়ে আনা।</td></tr>
    <tr><td><strong><code>S60+Q</code></strong></td><td>প্রথমে ৬০% ফিল্টার কেটে বাদ দেওয়া (<code>S60</code>), এরপর সেটাকে ৮-বিটে নামানো (<code>Q</code>)—দুই সুবিধাই একসাথে!</td></tr>
    <tr><td><strong>MACs / FLOPs</strong></td><td>মডেলের ভেতরে কয়টি গুণ-যোগের অঙ্ক আছে তার সংখ্যা। সবাই আগে মনে করত এটাই বিদ্যুৎ খরচের মাপকাঠি।</td></tr>
    <tr><td><strong>BitOPs</strong></td><td>MACs-এর সাথে কয় বিটের সংখ্যা দিয়ে গুণ হচ্ছে সেটাও ধরা হয় (৩২×৩২=১০২৪ বনাম ৮×৮=৬৪)। তাই এটি আসল বিদুতের সঠিক পূর্বাভাস দেয়।</td></tr>
    <tr><td><strong>Latency (ms)</strong></td><td>একটা ছবি চিনতে মডেলের ঠিক কত মিলিসেকেন্ড সময় লাগে (সময় কমলে সাধারণত বিদ্যুৎও কম লাগে)।</td></tr>
    <tr><td><strong>Idle Power & Net Energy</strong></td><td>কোনো AI না চালিয়েও ল্যাপটপ চালু থাকলে ব্যাকগ্রাউন্ডে ~৪.৫ ওয়াট বিদ্যুৎ খায় (Idle Power)। মোট বিদ্যুৎ থেকে এই অলস বিদ্যুৎ বাদ দিলে যা থাকে, সেটাই AI মডেলের আসল বা <strong>Net Energy (mJ/ছবি)</strong>।</td></tr>
    <tr><td><strong>Break-even (<code>N*</code>)</strong></td><td>একটা মডেলকে প্রুনিং/কোয়ান্টাইজ করতে GPU-তে সামান্য যে বিদ্যুৎ খরচ হয়েছে, সেই খরচটা CPU-তে প্রতি ছবিতে বিদ্যুৎ বাঁচিয়ে কতটি ছবি চালানোর পর উঠে আসবে!</td></tr>
    <tr><td><strong>Patient-Grouped Split</strong></td><td>একই রোগীর একাধিক এক্স-রে থাকলে যেন তার কিছু অংশ ট্রেনিং-এ আর কিছু অংশ টেস্টে না পড়ে—নাহলে AI রোগীর বুক মুখস্থ করে ভুয়া বেশি নম্বর পাবে! তাই রোগী আলাদা করে ভাগ করা।</td></tr>
    <tr><td><strong>Sensitivity & Specificity</strong></td><td>মেডিকেল এক্স-রে-তে: আসল নিউমোনিয়া রোগীকে সঠিকভাবে রোগী ধরা হলো <strong>Sensitivity</strong>, আর সুস্থ মানুষকে ভুল করে রোগী না বানিয়ে সুস্থ বলা হলো <strong>Specificity</strong>।</td></tr>
    <tr><td><strong>3 Seeds & <code>p_Holm</code></strong></td><td>একবার ট্রেন করলে ফলাফল ভাগ্যের ওপর হতে পারে, তাই একই কাজ ৩টি আলাদা র‍্যান্ডম সিড (৪২, ১২৩, ২০২৫) দিয়ে করা হয়েছে। আর <code>p_Holm &lt; 0.05</code> মানে ফলাফলটি কাকতালীয় নয়, পরিসংখ্যানগতভাবে সত্য।</td></tr>
  </tbody>
</table>

<div class="page-break"></div>

<h2>অধ্যায় ৩ — শুরু থেকে শেষ: আমরা কীভাবে পুরো প্রজেক্টটি করেছি? (৫টি ধাপ)</h2>

<ol>
  <li><strong>ধাপ ১ — দুটি আলাদা ধরনের ছবির ডেটাসেট নেওয়া:</strong>
    <ul>
      <li><strong>CIFAR-10:</strong> ৬০,০০০ ছোট সাধারণ রঙিন ছবি (৩২×৩২ পিক্সেল, ১০টি ক্লাস—বিমান, গাড়ি, পাখি ইত্যাদি)। এতে দ্রুত ও পরিষ্কার তুলনা বোঝা যায়।</li>
      <li><strong>Pediatric Chest X-Ray Pneumonia:</strong> ৫,৮৫৬টি বড় মেডিকেল বুকের এক্স-রে ছবি (২২৪×২২৪ পিক্সেল, ২ ক্লাস: সুস্থ বনাম নিউমোনিয়া)। এখানে ডেটা লিকেজ ঠেকাতে <strong>২,৯২৮ জন রোগীর ID আলাদা করে</strong> ট্রেনিং ও ভ্যালিডেশন ভাগ করেছি—ফলে <strong>০ জন রোগী ওভারল্যাপ</strong> আছে।</li>
    </ul>
  </li>
  <li><strong>ধাপ ২ — দুটি ভিন্ন ধরনের CNN মডেল বাছাই:</strong>
    <ul>
      <li><strong>ResNet-18 (ভারী ও বড় মডেল):</strong> ১১.২ মিলিয়ন প্যারামিটার, ৪৪.৯ মেগাবাইট। সাধারণ পিসিতে অনেক জায়গা নেয়।</li>
      <li><strong>MobileNetV2 (আগেই হালকা মোবাইল মডেল):</strong> মাত্র ২.২ মিলিয়ন প্যারামিটার (depthwise layer ব্যবহার করে)। আমরা দেখতে চেয়েছি আগে থেকেই হালকা মডেলকে আরও ছোট করলে কী হয়!</li>
    </ul>
  </li>
  <li><strong>ধাপ ৩ — ক্লাউড GPU-তে ১০৮টি মডেল তৈরি (Kaggle Tesla T4):</strong>
    প্রতিটি ডেটাসেটে দুটি মডেলই ৩টি আলাদা র‍্যান্ডম সিড (<code>42, 123, 2025</code>) দিয়ে ট্রেন করেছি (১২টি বেসলাইন)। এরপর প্রতিটি বেসলাইন থেকে ৯টি করে ভার্সন (<code>B, U50, S20, S40, S60, Q, S20+Q, S40+Q, S60+Q</code>) বানিয়েছি—মোট <code>2 × 2 × 3 × 9 = ১০৮টি মডেল</code>! Kaggle GPU-তে মোট সময় লেগেছে <strong>৬.৬৭ ঘণ্টা</strong> (মোট বিদ্যুৎ <code>২,৩৩৯.৭৯ kJ</code> = <code>০.৬৫ kWh</code>)। প্রতিটি ধাপে কত বিদ্যুৎ খরচ হলো (<code>E_comp</code>), তা লিখে রাখা হয়েছে।
  </li>
  <li><strong>ধাপ ৪ — নিজের ল্যাপটপ CPU-তে আসল বিদ্যুৎ মাপা:</strong>
    এটিই আমাদের প্রজেক্টের সবচেয়ে গুরুত্বপূর্ণ অংশ। সব ১০৮টি মডেল <strong>Intel Core i5-1135G7 @ 2.40GHz</strong> ল্যাপটপে (Windows 11, PyTorch <code>onednn</code> ব্যাকএন্ড, একবারে ১টি ছবি বা Batch Size = 1) চালানো হয়েছে। কোনো আনুমানিক সূত্র নয়, সরাসরি Windows-এর নিজস্ব হার্ডওয়্যার কাউন্টার (<strong><code>CPU:windows_emi</code></strong>) ব্যবহার করেছি এবং কোডে <code>--require-hw</code> লক বসিয়েছি যাতে হার্ডওয়্যার কাউন্টার ছাড়া কোনো ভুল ডেটা না ঢোকে। ল্যাপটপ গরম হয়ে যেন ফলাফল নষ্ট না হয়, তাই প্রতি রানের মাঝে ২ সেকেন্ড বিরতি ও সবগুলো মডেল এলোমেলো (shuffle) করে <strong>৩২৪ বার</strong> (মোট ৪,২৪,৬৬০টি ছবি) মেপেছি।
  </li>
  <li><strong>ধাপ ৫ — আসল খরচ ও Break-even হিসাব:</strong>
    প্রতিটি সেশনের আগে ২০ সেকেন্ড কম্পিউটার অলস রেখে Idle Power (~৪.৫ ওয়াট) মাপা হয়েছে। এরপর নিচের দুটি সহজ সূত্র দিয়ে হিসাব করেছি:
    <div class="box">
      <strong>একটি ছবিতে মডেলের আসল বিদ্যুৎ:</strong> <code>e = (মোট বিদ্যুৎ - অলস বিদ্যুৎ × সময়) ÷ ছবির সংখ্যা</code><br/>
      <strong>কত ছবিতে খরচ উঠবে (Break-even N*):</strong> <code>N* = কম্প্রেশন করতে GPU-তে খরচ ÷ প্রতি ছবিতে CPU-তে সাশ্রয়</code>
    </div>
  </li>
</ol>

<h2>অধ্যায় ৪ — ফলাফল কী এসেছে? (কোন পদ্ধতি জিতল, কোনটা হারল?)</h2>

<h3>পাঁচটি মূল প্রশ্নের (RQ1–RQ5) সহজ উত্তর</h3>
<div class="rq-card">
  <div class="rq-q">প্রশ্ন ১ (RQ1): INT8 Quantization ও Physical Pruning কি সত্যিই বিদ্যুৎ বাঁচায়?</div>
  <strong>হ্যাঁ, প্রচুর বাঁচায়!</strong> কোনো নতুন ট্রেনিং ছাড়াই শুধু Static INT8 (<code>Q</code>) ব্যবহার করলে বিদ্যুৎ বাঁচে <strong>৪৮.৫% থেকে ৭৬.১%</strong>। আর ৬০% ফিল্টার কেটে + INT8 করলে (<code>S60+Q</code>) বিদ্যুৎ বাঁচে <strong>৬৪.৪% থেকে ৮৭.৮%</strong> এবং মডেল ৭.৬ থেকে ৮.৩ গুণ দ্রুত চলে।
</div>
<div class="rq-card">
  <div class="rq-q">প্রশ্ন ২ (RQ2): ৫০% ওজন শুধু শূন্য করলে (Unstructured Pruning <code>U50</code>) কি বিদ্যুৎ বাঁচে?</div>
  <strong>একদমই না!</strong> জিপ ফাইল করলে ৩৭%–৪৫% ছোট দেখায় ঠিকই, কিন্তু ল্যাপটপ CPU-তে চালালে বিদ্যুৎ কমে মাত্র <strong>০.৪%–৩.৯%</strong> (<code>p_Holm ≥ 0.130</code>, যা পরিসংখ্যানগতভাবে শূন্যের সমান)। বরং ফাইন-টিউন করতে গিয়ে GPU-র বিদ্যুৎ নষ্ট হয়।
</div>
<div class="rq-card">
  <div class="rq-q">প্রশ্ন ৩ (RQ3): বিদ্যুৎ না মেপে অন্য কোনো সংখ্যা দেখে কি বিদ্যুৎ খরচ আগে থেকে অনুমান করা যায়?</div>
  <strong>MACs বা Parameters দেখে অনুমান করা যায় না</strong> (<code>ρ = 0.56–0.60</code>, ভুল অনুমান দেয়—কারণ INT8-এ MACs না কমলেও বিদ্যুৎ অর্ধেকের বেশি কমে)। তবে <strong>BitOPs</strong> (<code>ρ = 0.971–0.996</code>) এবং রান করার সময় <strong>Median Latency</strong> (<code>ρ = 1.000</code>) দিয়ে প্রায় নিখুঁতভাবে বলে দেওয়া যায় কোন মডেল কম বিদ্যুৎ খাবে।
</div>
<div class="rq-card">
  <div class="rq-q">প্রশ্ন ৪ (RQ4): মডেল ছোট করতে GPU-তে যে বিদ্যুৎ খরচ হয়, তা কতগুলো ছবি প্রসেস করলে উঠে আসে?</div>
  <strong><code>Q</code> (INT8)-এ মাত্র ৪,১২৬ থেকে ১৭,৯৩৪টি ছবিতেই উঠে আসে</strong> (কারণ রি-ট্রেনিং লাগে না)! <code>S60+Q</code>-তে লাগে <strong>১০.১ হাজার থেকে ১.৭৫ লাখ</strong> ছবি। কিন্তু অকার্যকর <code>U50</code>-এর খরচ উঠতে লাগে <strong>৬.৩ লাখ থেকে ৫.০৯ কোটি</strong> ছবি!
</div>
<div class="rq-card">
  <div class="rq-q">প্রশ্ন ৫ (RQ5): সাধারণ ছবির (CIFAR-10) অভিজ্ঞতা কি মেডিকেল এক্স-রে (Chest X-Ray)-তেও খাটে?</div>
  <strong>বিদ্যুৎ সাশ্রয়ের ক্ষেত্রে হুবহু খাটে!</strong> কোন পদ্ধতি বেশি বিদ্যুৎ বাঁচাবে তার র‍্যাংকিং দুই ডেটাসেটেই প্রায় ১০০% মিলেছে (<code>ρ = 1.000</code> ResNet-18 ও <code>ρ = 0.952</code> MobileNetV2)। তবে মেডিকেল নির্ভুলতায় একটি দারুণ ও সতর্কতামূলক ঘটনা ঘটেছে—নিচের টেবিল ও ব্যাখ্যায় দেখুন।
</div>

<h3>টেবিল ১: সাধারণ ছবি (CIFAR-10) ফলাফল (৩টি সিডের গড়)</h3>
<table>
  <thead>
    <tr><th>মডেল</th><th>পদ্ধতি</th><th>Accuracy</th><th>১টি ছবিতে খরচ</th><th>কত বিদ্যুৎ বাঁচল?</th><th>গতি / সাইজ</th><th>Break-even N*</th><th>সহজ মন্তব্য</th></tr>
  </thead>
  <tbody>
    <tr><td>ResNet-18</td><td><code>B</code> (আসল)</td><td>94.55%</td><td>202.32 mJ</td><td>0.0%</td><td>8.76 ms / 44.9 MB</td><td>—</td><td>মূল বেসলাইন</td></tr>
    <tr class="ns"><td>ResNet-18</td><td><code>U50</code></td><td>94.66%</td><td>194.41 mJ</td><td>3.9% (ns)</td><td>8.60 ms / 44.9 MB</td><td>৩৮.৪ লাখ</td><td>অকার্যকর! কাজ হয়নি</td></tr>
    <tr><td>ResNet-18</td><td><code>Q</code> (INT8)</td><td>94.54%</td><td>60.03 mJ</td><td><strong>70.3%</strong></td><td>2.63 ms / 11.4 MB</td><td><strong>৬,১৩২</strong></td><td>রি-ট্রেন ছাড়াই অসাধারণ!</td></tr>
    <tr class="win"><td>ResNet-18</td><td><code>S60+Q</code></td><td>93.36%</td><td><strong>28.53 mJ</strong></td><td><strong>85.9%</strong></td><td><strong>1.15 ms / 1.93 MB</strong></td><td>৮০,০৩১</td><td>সবচেয়ে কম বিদ্যুৎ ও ৭.৬× দ্রুত</td></tr>
    <tr><td>MobileNetV2</td><td><code>B</code> (আসল)</td><td>92.10%</td><td>167.42 mJ</td><td>0.0%</td><td>7.79 ms / 8.83 MB</td><td>—</td><td>মূল বেসলাইন</td></tr>
    <tr class="ns"><td>MobileNetV2</td><td><code>U50</code></td><td>91.63%</td><td>166.71 mJ</td><td>0.4% (ns)</td><td>7.61 ms / 8.83 MB</td><td>৫.০৯ কোটি</td><td>পুরোপুরি অকার্যকর</td></tr>
    <tr><td>MobileNetV2</td><td><code>Q</code> (INT8)</td><td>91.77%</td><td>86.17 mJ</td><td><strong>48.5%</strong></td><td>3.81 ms / 2.52 MB</td><td><strong>১৭,৫০১</strong></td><td>দ্রুততম পে-ব্যাক</td></tr>
    <tr class="win"><td>MobileNetV2</td><td><code>S60+Q</code></td><td>90.48%</td><td><strong>59.54 mJ</strong></td><td><strong>64.4%</strong></td><td><strong>2.68 ms / 0.87 MB</strong></td><td>১.৭৫ লাখ</td><td>সর্বোচ্চ সাশ্রয়</td></tr>
  </tbody>
</table>

<div class="page-break"></div>

<h3>টেবিল ২: মেডিকেল ছবি (Chest X-Ray Pneumonia) ফলাফল (৩টি সিডের গড়)</h3>
<table>
  <thead>
    <tr><th>মডেল</th><th>পদ্ধতি</th><th>Accuracy</th><th>Sensitivity / Specificity</th><th>১টি ছবিতে খরচ</th><th>কত বিদ্যুৎ বাঁচল?</th><th>BD CO<sub>2</sub>e (১M ছবি)</th><th>সহজ মন্তব্য</th></tr>
  </thead>
  <tbody>
    <tr><td>ResNet-18</td><td><code>B</code> (আসল)</td><td>86.16%</td><td>100.0% / 63.1%</td><td>556.24 mJ</td><td>0.0%</td><td>95.8 kg</td><td>মূল বেসলাইন</td></tr>
    <tr class="ns"><td>ResNet-18</td><td><code>U50</code></td><td>86.27%</td><td>99.7% / 63.9%</td><td>546.51 mJ</td><td>1.7% (ns)</td><td>94.1 kg</td><td>বিদ্যুৎ বাঁচায়নি</td></tr>
    <tr><td>ResNet-18</td><td><code>Q</code> (INT8)</td><td>85.84%</td><td>100.0% / 62.3%</td><td>132.91 mJ</td><td><strong>76.1%</strong></td><td>22.9 kg</td><td>মাত্র ৪,১২৬ ছবিতে খরচ উঠে আসে</td></tr>
    <tr class="win"><td>ResNet-18</td><td><code>S60+Q</code></td><td><strong>87.50% (+1.34%)</strong></td><td>99.5% / <strong>67.5%</strong></td><td><strong>67.71 mJ</strong></td><td><strong>87.8%</strong></td><td><strong>11.7 kg</strong></td><td><strong>সেরা ফলাফল! বিদ্যুৎও কম, অ্যাকিউরেসিও বেশি</strong></td></tr>
    <tr><td>MobileNetV2</td><td><code>B</code> (আসল)</td><td>84.62%</td><td>100.0% / 59.0%</td><td>304.22 mJ</td><td>0.0%</td><td>52.4 kg</td><td>মূল বেসলাইন</td></tr>
    <tr><td>MobileNetV2</td><td><code>S60</code> (FP32)</td><td><strong>85.10%</strong></td><td>98.5% / <strong>62.7%</strong></td><td>183.75 mJ</td><td>39.6%</td><td>31.7 kg</td><td>ক্লিনিক্যালি সবচেয়ে নিরাপদ</td></tr>
    <tr class="ns"><td>MobileNetV2</td><td><code>S40+Q</code> / <code>S60+Q</code></td><td>80.18% / 82.80%</td><td>100% / 44.0–56.3%</td><td>97.5 / 85.3 mJ</td><td>67.9% / 72.0%</td><td>16.8 / 14.7 kg</td><td>INT8-এ Specificity কমেছে (সতর্কতা!)</td></tr>
  </tbody>
</table>

<div class="box box-green">
  <strong>এক্স-রে তে দুটি দারুণ বৈজ্ঞানিক আবিষ্কার (ভাইভার জন্য মনে রাখবেন):</strong><br/>
  ১. <strong>ResNet-18 <code>S60+Q</code>-এ অ্যাকিউরেসি উল্টো বাড়ল কেন?</strong> — ResNet-18 (১১.২M প্যারামিটার) ছোট এক্স-রে ডেটাসেটে একটু বেশি মুখস্থ (Overfit) করে ফেলছিল। ৬০% ফিল্টার কেটে দেওয়ায় বাড়তি প্যারামিটার কমে গেছে (Regularization হয়েছে)—তাই সুস্থ রোগী চেনার ক্ষমতা (Specificity) ৬৩.১% থেকে ৬৭.৫%-এ উঠে গেছে!<br/>
  ২. <strong>MobileNetV2-তে INT8 করলে Specificity কমল কেন?</strong> — MobileNetV2 এমনিতেই ছোট ও সরু (depthwise layer)। কোনো ট্রেনিং ছাড়া জোর করে ৮-বিট করলে (PTQ) ভেতরের সংখ্যার সূক্ষ্ম মান নষ্ট হয়ে সুস্থ মানুষকেও রোগী ভেবে বসে। তাই MobileNetV2-তে মেডিকেল কাজে INT8 না করে <code>S60 (FP32)</code> ব্যবহার করা ভালো।
</div>

<h3>চার্টগুলো দেখে কী বুঝবেন? (১ মিনিটে ৪টি গ্রাফ বোঝা)</h3>

<div class="fig-card">
  <img src="{c10_pareto}"/>
  <div class="fig-explain"><strong>চিত্র ১ (CIFAR-10 Pareto গ্রাফ):</strong> গ্রাফে <strong>বাম দিকে</strong> মানে কম বিদ্যুৎ, আর <strong>উপরে</strong> মানে বেশি Accuracy। দেখুন সব কমলা ও নীল <code>INT8</code> (<code>Q, S20+Q, S40+Q, S60+Q</code>) বিন্দুগুলো গ্রাফের বাম দিকে বসে আছে—অর্থাৎ একই অ্যাকিউরেসিতে <code>B</code> ও <code>U50</code>-এর চেয়ে অনেক কম বিদ্যুৎ খাচ্ছে!</div>
</div>

<div class="fig-card">
  <img src="{u50_chart}"/>
  <div class="fig-explain"><strong>চিত্র ২ (<code>U50</code> বনাম <code>Q</code> ও <code>S60+Q</code> তুলনা):</strong> লাল রঙের ছোট বারগুলো হলো <code>U50</code>—দেখুন ৪টি বেঞ্চমার্কেই মাত্র ০.৪% থেকে ৩.৯% বিদ্যুৎ বেঁচেছে (প্রায় নেই বললেই চলে)। অথচ নীল (<code>Q</code>) এবং সবুজ (<code>S60+Q</code>) বারগুলো ৪৮.৫% থেকে ৮৭.৮% পর্যন্ত লম্বা! এটাই প্রমাণ করে ওজন শূন্য করলে কাজ হয় না, INT8 ও ফিজিক্যাল প্রুনিং লাগে।</div>
</div>

<div class="fig-card">
  <img src="{xr_pareto}"/>
  <div class="fig-explain"><strong>চিত্র ৩ (Chest X-Ray Pareto গ্রাফ):</strong> সবচেয়ে বামে এবং সবচেয়ে উপরে একদম এক কোণায় বসে আছে নীল রঙের <strong>ResNet-18 <code>S60+Q</code></strong> (মাত্র <code>67.7 mJ</code> বিদ্যুৎ আর সর্বোচ্চ <code>87.50%</code> অ্যাকিউরেসি)। আর ডানের একদম পেছনে পড়ে আছে <code>B</code> ও <code>U50</code> (<code>~550 mJ</code>)।</div>
</div>

<div class="fig-card">
  <img src="{cross_chart}"/>
  <div class="fig-explain"><strong>চিত্র ৪ (এক ডেটাসেট থেকে আরেক ডেটাসেটে ট্রান্সফার):</strong> নীল বার হলো CIFAR-10 আর কমলা বার হলো Chest X-Ray। দুটি গ্রাফেই বাঁ থেকে ডানে বারের উচ্চতা একই সিরিয়ালে বাড়ছে (<code>U50 → S20 → S40 → S60 → Q → S60+Q</code>)। অর্থাৎ সাধারণ ছবিতে যে কম্প্রেশন পদ্ধতি ভালো, মেডিকেল ছবিতেও ঠিক সেই পদ্ধতিই বেশি বিদ্যুৎ বাঁচায় (<code>ρ ≥ 0.952</code>)!</div>
</div>

<div class="page-break"></div>

<h2>অধ্যায় ৫ — ভাইভাতে স্যার প্রশ্ন করলে সহজ বাংলায় কী উত্তর দেবেন?</h2>

<div class="qa"><strong>১. স্যার: "আরিফ, প্যারামিটার বা MACs কমালেই তো এনার্জি কমার কথা—তোমাদের U50-এ কমল না কেন?"</strong><br/>
উত্তর: "স্যার, <code>U50</code>-এ আমরা ৫০% ওজন শুধু <code>0</code> করেছি, কিন্তু টেনসরের শেপ কাটিনি। তাই সাধারণ CPU কার্নেল (<code>onednn</code>) জিরোগুলোসহই সব গুণ-যোগ করে, ফলে বিদ্যুৎ কমে না—মাত্র ০.৪% থেকে ৩.৯% পরিবর্তন হয়েছে। কিন্তু ফিজিক্যাল প্রুনিং (<code>S60</code>) পুরো চ্যানেল কেটে দেয় আর INT8 (<code>Q</code>) ৮-বিট ইনস্ট্রাকশন চালায়—তাই সেখানেই আসল বিদ্যুৎ বাঁচে।"</div>

<div class="qa"><strong>২. স্যার: "তোমরা কি সত্যিই হার্ডওয়্যার দিয়ে এনার্জি মেপেছ নাকি শুধু সময় (latency) গুণ করে হিসাব করেছ?"</strong><br/>
উত্তর: "স্যার, ১০০% হার্ডওয়্যার কাউন্টার দিয়ে মেপেছি। Windows 11-এ Intel CPU-র বিল্ট-ইন <code>CPU:windows_emi</code> সেন্সর দিয়ে প্রতিটি রানের জুল মাপা হয়েছে, আর কোডে <code>--require-hw</code> লক ছিল যেন কোনো সফটওয়্যার অনুমান না ঢোকে।"</div>

<div class="qa"><strong>৩. স্যার: "Idle power বিয়োগ (subtract) করাটা কেন দরকার ছিল?"</strong><br/>
উত্তর: "স্যার, কোনো AI না চালালেও ল্যাপটপের Windows OS ব্যাকগ্রাউন্ডে প্রায় ৪.৫ ওয়াট বিদ্যুৎ খরচ করে। প্রতিটি সেশনের শুরুতে ২০ সেকেন্ড Idle power মেপে বিয়োগ করায় আমরা শুধু মডেলের নিজস্ব নেট এনার্জি পেয়েছি। অবশ্য Idle বাদ না দিলেও (Gross) সাশ্রয়ের শতাংশ একই আসে (~৮৫.৮%)।"</div>

<div class="qa"><strong>৪. স্যার: "Chest X-Ray-তে Patient-grouped split কীভাবে ও কেন করেছ?"</strong><br/>
উত্তর: "স্যার, একজন রোগীর অনেকগুলো এক্স-রে থাকতে পারে। র‍্যান্ডমলি ভাগ করলে একই রোগীর ছবি train এবং val দুই দিকেই পড়ে (Data Leakage) ও মডেল মুখস্থ করে ফেলে। তাই ২,৯২৮ জন রোগীর ID আলাদা করে ৯০/১০ ভাগ করেছি যাতে train ও val-এর মধ্যে ০ জন রোগী কমন থাকে।"</div>

<div class="qa"><strong>৫. স্যার: "ResNet-18 Chest X-Ray <code>S60+Q</code>-এ অ্যাকিউরেসি বেসলাইনের চেয়ে বাড়ল কীভাবে?"</strong><br/>
উত্তর: "স্যার, X-Ray-র অফিসিয়াল টেস্ট সেটে Normal ইমেজ বেশি। বড় ResNet-18 একটু ওভারফিট করছিল। ৬০% চ্যানেল কেটে দেওয়ায় ওভার-প্যারামিটারাইজেশন কমেছে (Regularization হয়েছে), ফলে Specificity ৬৩.১% থেকে ৬৭.৫%-এ উঠেছে এবং অ্যাকিউরেসি +১.৩৪% বেড়েছে।"</div>

<div class="qa"><strong>৬. স্যার: "কিন্তু MobileNetV2 X-Ray-তে INT8 করলে উল্টো খারাপ হলো কেন?"</strong><br/>
উত্তর: "স্যার, MobileNetV2-এর depthwise-separable লেয়ার ও ReLU6 রেঞ্জ খুব সরু। ট্রেনিং ছাড়া সরাসরি PTQ করলে কোয়ান্টাইজেশন নয়েজ বেড়ে সুস্থ রোগী চেনার ক্ষমতা (Specificity) ৪৪% পর্যন্ত নেমে যায়। তাই সেখানে FP32 <code>S60</code> ব্যবহার করা বা QAT করা নিরাপদ।"</div>

<div class="qa"><strong>৭. স্যার: "MACs-এর বদলে BitOPs কেন ভালো প্রক্সি?"</strong><br/>
উত্তর: "স্যার, MACs শুধু কয়টা গুণ-যোগ হচ্ছে তা গোনে—কিন্তু ৩২-বিট না ৮-বিট তা দেখে না। <code>BitOPs = MACs × w_bits × a_bits</code> বিট-উইডথকেও ধরে, তাই এর Spearman কোরিলেশন ০.৯৭১ থেকে ০.৯৯৬।"</div>

<div class="qa"><strong>৮. স্যার: "Break-even N* মানে কী এবং Q-এ এত দ্রুত (৪,১২৬ ছবিতে) খরচ উঠে আসে কেন?"</strong><br/>
উত্তর: "স্যার, মডেল ছোট করতে GPU-তে যে বিদ্যুৎ খরচ হয় (<code>E_comp</code>), সেটা CPU-তে প্রতি ছবির সঞ্চয় দিয়ে কত ছবি চালানোর পর উঠে আসবে তা-ই <code>N*</code>। <code>Q</code>-তে কোনো রি-ট্রেনিং লাগে না, তাই কম্প্রেশন খরচ খুব কম (০.৮৭–৩.২৩ kJ)—মাত্র ৪,১২৬ থেকে ১৭,৯৩৪টি ছবিতেই খরচ উঠে আসে!"</div>

<div class="qa"><strong>৯. স্যার: "৩টি Seed ও Holm–Bonferroni correction কেন নিলে?"</strong><br/>
উত্তর: "স্যার, এক সিডে ফল র‍্যান্ডম হতে পারে, তাই ৩টি স্বাধীন সিডের (৪২, ১২৩, ২০২৫) গড় ও ৯৫% কনফিডেন্স ইন্টারভাল নিয়েছি। একসাথে ৮টি ভ্যারিয়েন্ট তুলনা করলে False Positive হতে পারে বলে Holm–Bonferroni সংশোধন ব্যবহার করেছি।"</div>

<div class="qa"><strong>১০. স্যার: "বাংলাদেশের প্রেক্ষাপটে এর বাস্তব উপকার কী?"</strong><br/>
উত্তর: "স্যার, বাংলাদেশের গ্রিডে ৬২০ g CO<sub>2</sub>e/kWh হিসাবে কোনো ক্লিনিকে ১০ লাখ X-Ray চালাতে ResNet-18 বেসলাইনে ৯৫.৮ কেজি কার্বন নিঃসরণ হয়, কিন্তু <code>S60+Q</code> ব্যবহার করলে তা কমে মাত্র ১১.৭ কেজিতে নেমে আসে (প্রায় ৮৮% কম বিদ্যুৎ ও কার্বন)।"</div>

<h2>অধ্যায় ৬ — ১৩.১২.২৬ রিপোর্ট জমা ও প্রেজেন্টেশন চেকলিস্ট</h2>
<div class="box box-warn">
  <ul>
    <li><strong>১. প্রিন্ট করে জমা দেবেন (১৩.১২.২৬, দুপুর ১২:৪৫–১:৩০):</strong> <code>report/IEEE_Conference_Paper.pdf</code> (৮ পৃষ্ঠা, IEEE two-column, স্যারের সব ৮টি সেকশনসহ)।</li>
    <li><strong>২. প্রেজেন্টেশন স্লাইড (১০ মিনিট — ৩টি আপনি + ৩টি সুরাইয়া):</strong> Canva লাইভ লিংক <code>canva.com/d/-dCdZQ5MH-J_x1O</code> অথবা অফলাইন ব্যাকআপ <code>report/CSE478_Presentation_Canva.pdf</code>।</li>
    <li><strong>৩. আপনার ইংরেজি স্পিকিং স্ক্রিপ্ট (আলাদা PDF):</strong> <code>report/CSE478_Presentation_Script_Arif.pdf</code> — প্রিন্ট বা ফোনে দেখে সহজে রিহার্সাল করুন।</li>
    <li><strong>৪. নিরাপত্তা মনে রাখবেন:</strong> কখনো কারও সাথে বা অনলাইনে <code>kaggle_er_token</code> ফোল্ডারটি শেয়ার করবেন না (GitHub-এ এটি <code>.gitignore</code> দিয়ে বাদ রাখা হয়েছে)।</li>
  </ul>
</div>

</body>
</html>
"""


def main() -> None:
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(build_html(), encoding="utf-8")
    print(f"Wrote readable Bangla guide HTML: {OUT_HTML}")


if __name__ == "__main__":
    main()
