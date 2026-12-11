"""Generate a super-short, easy-to-memorize spoken English script PDF for Arif (Slides 1–4 & 8)."""
from __future__ import annotations

import base64
from io import BytesIO
from pathlib import Path
import fitz
from PIL import Image

ROOT = Path(r"D:\NNFS_Lab_Proposal")
CANVA_PDF = ROOT / "report" / "CSE478_Presentation_Canva.pdf"
OUT_HTML = Path(
    r"C:\Users\arifk\.gemini\antigravity\brain\702d81e1-b3c6-4f62-843c-7306d96f1f26\scratch\CSE478_Presentation_Script_Arif.html"
)


def render_slide_b64(doc: fitz.Document, page_1idx: int) -> str:
    pix = doc[page_1idx - 1].get_pixmap(dpi=95)
    im = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    buf = BytesIO()
    im.save(buf, format="JPEG", quality=85, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def build_html() -> str:
    doc = fitz.open(CANVA_PDF)
    s1 = render_slide_b64(doc, 1)
    s2 = render_slide_b64(doc, 2)
    s3 = render_slide_b64(doc, 3)
    s4 = render_slide_b64(doc, 4)
    s8 = render_slide_b64(doc, 8)
    doc.close()

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>CSE 478 Short Memorization Script — Md. Arif Khan</title>
<style>
  @page {{
    size: A4;
    margin: 11mm 12mm 11mm 12mm;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: "Segoe UI", "Nirmala UI", Arial, sans-serif;
    font-size: 9.8pt;
    line-height: 1.48;
    color: #1E293B;
    background: #FFFFFF;
  }}
  .header {{
    border: 1.5px solid #1B365D;
    border-top: 6px solid #1B365D;
    border-radius: 7px;
    padding: 9px 13px;
    margin-bottom: 10px;
    background: #F8FAFC;
  }}
  h1 {{
    font-size: 14.5pt;
    color: #1B365D;
    margin-bottom: 2px;
  }}
  .sub {{ font-size: 9pt; color: #475569; }}
  .slide-block {{
    border: 1px solid #CBD5E1;
    border-radius: 7px;
    padding: 9px 11px;
    margin-bottom: 9px;
    background: #FFFFFF;
    break-inside: avoid;
  }}
  .slide-top {{
    display: grid;
    grid-template-columns: 165px 1fr;
    gap: 11px;
    align-items: start;
  }}
  .thumb {{
    border: 1px solid #CBD5E1;
    border-radius: 4px;
    width: 100%;
    display: block;
  }}
  .badge-row {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 4px;
  }}
  .slide-name {{ font-size: 10.6pt; font-weight: 800; color: #1B365D; }}
  .time-tag {{
    font-size: 7.8pt;
    font-weight: 700;
    color: #FFFFFF;
    background: #0F766E;
    padding: 1.5px 7px;
    border-radius: 99px;
  }}
  ol.lines {{
    margin: 2px 0 5px 18px;
    color: #0F172A;
  }}
  ol.lines li {{
    margin-bottom: 3.5px;
    font-size: 9.8pt;
  }}
  .bn-hint {{
    padding: 4px 8px;
    background: #F0FDFA;
    border-left: 3px solid #0F766E;
    font-size: 8.6pt;
    color: #334155;
    font-family: "Nirmala UI", "Segoe UI", sans-serif;
  }}
  .qa-box {{
    border: 1px solid #CBD5E1;
    border-top: 4px solid #0F766E;
    border-radius: 7px;
    padding: 9px 12px;
    background: #F8FAFC;
    break-inside: avoid;
  }}
  .qa-box h2 {{ font-size: 10.8pt; color: #1B365D; margin-bottom: 5px; }}
  .qa-item {{ margin-bottom: 5px; font-size: 9.3pt; }}
  .qa-item:last-child {{ margin-bottom: 0; }}
  .qa-item strong {{ color: #1B365D; }}
</style>
</head>
<body>

<div class="header">
  <h1>Short &amp; Easy Presentation Script — Md. Arif Khan (ID: 22235103118)</h1>
  <div class="sub"><strong>Your Slides:</strong> Slide 1 (Welcome) &bull; Slides 2, 3, 4 (Your 3 Main Slides) &bull; Slide 8 (Thank You) &nbsp;|&nbsp; <strong>Speak slowly (~3–4 min total)</strong>, then hand over to <strong>Suraiya (Slides 5–7)</strong>.</div>
</div>

<div class="slide-block">
  <div class="badge-row">
    <div class="slide-name">Slide 1 — Welcome &amp; Team Intro</div>
    <div class="time-tag">~20 sec</div>
  </div>
  <div class="slide-top">
    <img class="thumb" src="{s1}" alt="Slide 1"/>
    <div>
      <ol class="lines">
        <li>"Assalamu Alaikum Sir and everyone. I am <strong>Md. Arif Khan</strong>, and my teammate is <strong>Suraiya Karim</strong>."</li>
        <li>"Our project title is: <strong>Does Neural Network Compression Actually Save Energy?</strong>"</li>
        <li>"I will present the first three slides, and Suraiya will present the last three."</li>
      </ol>
      <div class="bn-hint">বাংলায় মনে রাখুন: সালাম + দুজনের নাম + প্রজেক্টের নাম + প্রথম ৩ স্লাইড আমি, শেষ ৩ স্লাইড সুরাইয়া।</div>
    </div>
  </div>
</div>

<div class="slide-block">
  <div class="badge-row">
    <div class="slide-name">Slide 2 (Main 1) — Problem, Gap &amp; Questions</div>
    <div class="time-tag">~45 sec</div>
  </div>
  <div class="slide-top">
    <img class="thumb" src="{s2}" alt="Slide 2"/>
    <div>
      <ol class="lines">
        <li>"Most papers, like <strong>Shabir et al., 2025</strong>, only check file size or MACs. They never measure real energy."</li>
        <li>"On a normal CPU, setting weights to zero does not save energy, because the CPU still calculates them."</li>
        <li>"But <strong>INT8 quantization</strong> uses 8-bit math, which saves a lot of energy."</li>
        <li>"So we test five questions: how much energy pruning and INT8 save, if <strong>U50</strong> works, which metric predicts energy, break-even runs, and if results transfer to Chest X-Ray."</li>
      </ol>
      <div class="bn-hint">বাংলায় মনে রাখুন: আগের পেপারে এনার্জি মাপেনি → জিরো করলে কাজ কমে না, INT8-এ কমে → ৫টি প্রশ্ন।</div>
    </div>
  </div>
</div>

<div class="slide-block">
  <div class="badge-row">
    <div class="slide-name">Slide 3 (Main 2) — Method &amp; Hardware Energy Measurement</div>
    <div class="time-tag">~55 sec</div>
  </div>
  <div class="slide-top">
    <img class="thumb" src="{s3}" alt="Slide 3"/>
    <div>
      <ol class="lines">
        <li>"First, we trained <strong>ResNet-18</strong> and <strong>MobileNetV2</strong> on CIFAR-10 and Chest X-Ray across <strong>3 seeds</strong>. For X-Ray, we split <strong>2,928 patients</strong> by patient ID, so there is <strong>zero leakage</strong>."</li>
        <li>"Second, we made <strong>9 compression versions</strong>, giving <strong>108 models</strong> in total."</li>
        <li>"Third, we tested all models on an <strong>Intel Core i5 laptop CPU</strong> using the real <strong>Windows EMI energy counter</strong>—with <strong>324 runs</strong> and over <strong>424,000 images</strong>."</li>
        <li>"Fourth, we subtracted the laptop's idle power to get the exact net energy of each model."</li>
      </ol>
      <div class="bn-hint">বাংলায় মনে রাখুন: ১) ২ মডেল, ২ ডেটাসেট, ০ লিকেজ; ২) ১০৮ মডেল; ৩) আসল Windows EMI-তে ৩২৪ রান; ৪) Idle বাদ দিয়ে নেট এনার্জি।</div>
    </div>
  </div>
</div>

<div class="slide-block">
  <div class="badge-row">
    <div class="slide-name">Slide 4 (Main 3) — CIFAR-10 Results &amp; Handover</div>
    <div class="time-tag">~55 sec</div>
  </div>
  <div class="slide-top">
    <img class="thumb" src="{s4}" alt="Slide 4"/>
    <div>
      <ol class="lines">
        <li>"Here are our CIFAR-10 results."</li>
        <li>"First, <strong>INT8 alone (Q)</strong> saves <strong>70.3%</strong> energy on ResNet-18 and <strong>48.5%</strong> on MobileNetV2, with no retraining."</li>
        <li>"Second, <strong>S60+Q</strong> saves <strong>85.9%</strong> on ResNet-18—it runs <strong>7.6 times faster</strong> and shrinks from <strong>44.9 to 1.93 MB</strong>. On MobileNetV2, it saves <strong>64.4%</strong>."</li>
        <li>"Third, <strong>U50 fails</strong>—it saves only <strong>3.9%</strong> and <strong>0.4%</strong>, because the CPU still computes all the zeros."</li>
        <li>"Now, I invite <strong>Suraiya</strong> to explain our Chest X-Ray results and conclusions."</li>
      </ol>
      <div class="bn-hint">বাংলায় মনে রাখুন: বাম (Q: ৭০.৩% ও ৪৮.৫%) → মাঝ (S60+Q: ৮৫.৯% ও ৬৪.৪%) → ডান (U50: ৩.৯% ও ০.৪%, ব্যর্থ) → সুরাইয়াকে দিন।</div>
    </div>
  </div>
</div>

<div class="slide-block">
  <div class="badge-row">
    <div class="slide-name">Slide 8 — Thank You (After Suraiya finishes Slide 7)</div>
    <div class="time-tag">~10 sec</div>
  </div>
  <div class="slide-top">
    <img class="thumb" src="{s8}" alt="Slide 8"/>
    <div>
      <ol class="lines">
        <li>"Thank you Sir and everyone. We are ready for your questions."</li>
      </ol>
    </div>
  </div>
</div>

<div class="qa-box">
  <h2>4 Short 1-Line Answers for Easy Q&amp;A (Arif)</h2>
  <div class="qa-item"><strong>1. Why did U50 fail?</strong> &mdash; "Sir, U50 keeps the same matrix shape, so a normal CPU still multiplies the zeros."</div>
  <div class="qa-item"><strong>2. Did you measure real energy?</strong> &mdash; "Yes Sir, we used the Windows EMI hardware counter on our Intel i5 CPU, not software guesses."</div>
  <div class="qa-item"><strong>3. Why subtract idle power?</strong> &mdash; "Because Windows uses about 4.5 watts in the background, so subtracting it gives the model's true energy."</div>
  <div class="qa-item"><strong>4. What is patient-grouped split?</strong> &mdash; "We kept each patient's X-rays in only one split across 2,928 patients, so there is zero data leakage."</div>
</div>

</body>
</html>
"""


def main() -> None:
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(build_html(), encoding="utf-8")
    print(f"Wrote ultra-short Arif script HTML: {OUT_HTML}")


if __name__ == "__main__":
    main()
