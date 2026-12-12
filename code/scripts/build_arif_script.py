"""Generate a well-balanced, easy-to-memorize spoken English script PDF for Arif (Slides 1–4 & 8)."""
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
<title>CSE 478 Balanced Presentation Script — Md. Arif Khan</title>
<style>
  @page {{
    size: A4;
    margin: 12mm 13mm 12mm 13mm;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: "Segoe UI", "Nirmala UI", Arial, sans-serif;
    font-size: 9.9pt;
    line-height: 1.5;
    color: #1E293B;
    background: #FFFFFF;
  }}
  .header {{
    border: 1.5px solid #1B365D;
    border-top: 6px solid #1B365D;
    border-radius: 7px;
    padding: 10px 14px;
    margin-bottom: 11px;
    background: #F8FAFC;
  }}
  h1 {{
    font-size: 14.8pt;
    color: #1B365D;
    margin-bottom: 3px;
  }}
  .sub {{ font-size: 9.1pt; color: #475569; }}
  .slide-block {{
    border: 1px solid #CBD5E1;
    border-radius: 7px;
    padding: 10px 12px;
    margin-bottom: 11px;
    background: #FFFFFF;
    break-inside: avoid;
  }}
  .slide-top {{
    display: grid;
    grid-template-columns: 170px 1fr;
    gap: 12px;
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
    margin-bottom: 5px;
  }}
  .slide-name {{ font-size: 10.8pt; font-weight: 800; color: #1B365D; }}
  .time-tag {{
    font-size: 7.9pt;
    font-weight: 700;
    color: #FFFFFF;
    background: #0F766E;
    padding: 2px 8px;
    border-radius: 99px;
  }}
  .cue {{
    font-size: 8.5pt;
    color: #0F766E;
    font-weight: 700;
    margin-bottom: 4px;
  }}
  ol.lines {{
    margin: 2px 0 6px 18px;
    color: #0F172A;
  }}
  ol.lines li {{
    margin-bottom: 4.5px;
    font-size: 9.8pt;
  }}
  .bn-hint {{
    padding: 4.5px 9px;
    background: #F0FDFA;
    border-left: 3px solid #0F766E;
    font-size: 8.7pt;
    color: #334155;
    font-family: "Nirmala UI", "Segoe UI", sans-serif;
  }}
  .qa-box {{
    border: 1px solid #CBD5E1;
    border-top: 4px solid #0F766E;
    border-radius: 7px;
    padding: 10px 13px;
    background: #F8FAFC;
    break-inside: avoid;
  }}
  .qa-box h2 {{ font-size: 11pt; color: #1B365D; margin-bottom: 6px; }}
  .qa-item {{ margin-bottom: 6px; font-size: 9.4pt; }}
  .qa-item:last-child {{ margin-bottom: 0; }}
  .qa-item strong {{ color: #1B365D; }}
</style>
</head>
<body>

<div class="header">
  <h1>Balanced &amp; Easy English Script — Md. Arif Khan (ID: 22235103118)</h1>
  <div class="sub"><strong>Your Slides:</strong> Slide 1 (Welcome) &bull; Main Slides 2, 3, 4 (Part 1) &bull; Slide 8 (Thank You) &nbsp;|&nbsp; <strong>Target Time:</strong> ~4.5 to 5 minutes (natural pace, easy short sentences) &nbsp;|&nbsp; Then hand over to <strong>Suraiya (Slides 5–7)</strong>.</div>
</div>

<div class="slide-block">
  <div class="badge-row">
    <div class="slide-name">Slide 1 — Welcome &amp; Team Introduction</div>
    <div class="time-tag">~25 sec</div>
  </div>
  <div class="slide-top">
    <img class="thumb" src="{s1}" alt="Slide 1"/>
    <div>
      <div class="cue">[Smile, look at Sir &amp; classmates]</div>
      <ol class="lines">
        <li>"Assalamu Alaikum Sir and everyone. Good afternoon. I am <strong>Md. Arif Khan</strong>, and my teammate is <strong>Suraiya Karim</strong>, supervised by <strong>Adnan Sakib Sir</strong>."</li>
        <li>"Today we are presenting our CSE 478 project: <strong>Does Neural Network Compression Actually Save Energy?</strong>"</li>
        <li>"We tested pruning and INT8 quantization of CNNs on a normal laptop CPU."</li>
        <li>"In our 10-minute talk, I will present the problem, methodology, and CIFAR-10 results in the first three slides, and then Suraiya will cover the Chest X-Ray results and conclusions."</li>
      </ol>
      <div class="bn-hint">মনে রাখার সূত্র: সালাম + দুজনের ও স্যারের নাম + প্রজেক্টের নাম + কেন CPU-তে পরীক্ষা করলাম + ৩ স্লাইড আপনি ও ৩ স্লাইড সুরাইয়া।</div>
    </div>
  </div>
</div>

<div class="slide-block">
  <div class="badge-row">
    <div class="slide-name">Slide 2 (Main Slide 1) — Problem, Literature Gap &amp; Research Questions</div>
    <div class="time-tag">~1 min 15 sec</div>
  </div>
  <div class="slide-top">
    <img class="thumb" src="{s2}" alt="Slide 2"/>
    <div>
      <div class="cue">[Point to "The gap", then "The issue", then quickly point across 1 to 5]</div>
      <ol class="lines">
        <li>"Let us start with why this problem matters. Today, pruning and quantization are widely used to make AI models smaller and greener."</li>
        <li>"However, most papers—including our base paper by <strong>Shabir et al., 2025</strong>—only report file size, parameter count, or MAC operations. They never measure real hardware energy."</li>
        <li>"The real issue is that hardware energy depends on how the CPU runs the model. If we just set weights to zero without shrinking tensor shapes, a dense CPU kernel still multiplies those zeros at full cost."</li>
        <li>"In contrast, <strong>INT8 quantization</strong> converts 32-bit floats to 8-bit integers, so SIMD instructions cut energy sharply even when MACs stay the same."</li>
        <li>"To test this fairly, we designed <strong>five research questions</strong> shown at the bottom: first, how much CPU energy INT8 and physical pruning actually save; second, whether 50% unstructured pruning <strong>U50</strong> works on a CPU; third, which cheap metric best predicts real energy; fourth, how many inferences pay back compression cost; and fifth, if CIFAR-10 findings transfer to Chest X-Ray."</li>
      </ol>
      <div class="bn-hint">মনে রাখার সূত্র: ১) আগের পেপারে (Shabir 2025) এনার্জি মাপা হয়নি; ২) জিরো করলেও CPU গুণ করে, কিন্তু INT8-এ কাজ কমে; ৩) নিচের ১–৫ প্রশ্ন সংক্ষেপে বলবেন।</div>
    </div>
  </div>
</div>

<div class="slide-block">
  <div class="badge-row">
    <div class="slide-name">Slide 3 (Main Slide 2) — Methodology &amp; Hardware Energy Measurement</div>
    <div class="time-tag">~1 min 25 sec</div>
  </div>
  <div class="slide-top">
    <img class="thumb" src="{s3}" alt="Slide 3"/>
    <div>
      <div class="cue">[Follow steps 1, 2, 3, and 4 from top to bottom on the left]</div>
      <ol class="lines">
        <li>"Now I will explain our experimental setup in four simple steps."</li>
        <li>"<strong>Step 1, Models and Datasets:</strong> We trained two contrasting CNNs—<strong>ResNet-18</strong> and <strong>MobileNetV2</strong>—across <strong>3 random seeds</strong> on two tasks: <strong>CIFAR-10</strong> for standard small images, and <strong>Chest X-Ray Pneumonia</strong> for medical imaging. For Chest X-Ray, we separated <strong>2,928 patients</strong> strictly by patient ID, so there is <strong>zero patient leakage</strong> between train and validation."</li>
        <li>"<strong>Step 2, Compression Variants:</strong> From each baseline <strong>B</strong>, we created 9 variants: 50% unstructured zeroing <strong>U50</strong>, physical filter pruning <strong>S20, S40, and S60</strong> using DepGraph, static FX INT8 quantization <strong>Q</strong>, and combined pruning plus quantization. That gave us <strong>108 models</strong> in total."</li>
        <li>"<strong>Step 3, Hardware Telemetry:</strong> Every model was tested with single-image inference on an <strong>Intel Core i5 laptop CPU</strong> using PyTorch's <code>onednn</code> backend. Instead of software estimates, we used the real <strong>Windows EMI hardware energy counter</strong> with a strict safety check (<code>--require-hw</code>). In total, we collected <strong>324 shuffled runs</strong> and <strong>424,660 inferences</strong>."</li>
        <li>"<strong>Step 4, Net Energy Formula:</strong> Before each session, we measured the laptop's idle power for 20 seconds and subtracted it using <code>(E_run - P_idle × T_run) / N</code>, and we checked significance using Holm-Bonferroni Welch <em>t</em>-tests."</li>
      </ol>
      <div class="bn-hint">মনে রাখার সূত্র: ১) ২ মডেল, ২ ডেটাসেট, ৩ সিড, ০ রোগী লিকেজ; ২) ৯ ধরন = ১০৮ মডেল; ৩) ল্যাপটপ CPU-তে Windows EMI দিয়ে ৩২৪ রান; ৪) Idle পাওয়ার বিয়োগ করে নেট এনার্জি।</div>
    </div>
  </div>
</div>

<div class="slide-block">
  <div class="badge-row">
    <div class="slide-name">Slide 4 (Main Slide 3) — CIFAR-10 Results, U50 Audit &amp; Handover</div>
    <div class="time-tag">~1 min 15 sec</div>
  </div>
  <div class="slide-top">
    <img class="thumb" src="{s4}" alt="Slide 4"/>
    <div>
      <div class="cue">[Point left card &rarr; middle card &rarr; right card, then pass smoothly to Suraiya]</div>
      <ol class="lines">
        <li>"Slide 4 shows our 3-seed CIFAR-10 results across the three main approaches."</li>
        <li>"Look at the <strong>left card (INT8 Alone)</strong>: static INT8 quantization (<strong>Q</strong>) requires zero retraining, yet cuts net CPU energy by <strong>70.3%</strong> on ResNet-18 with only a <strong>0.01%</strong> accuracy drop, and saves <strong>48.5%</strong> on MobileNetV2."</li>
        <li>"In the <strong>middle card (Combined S60+Q)</strong>, combining 60% physical filter pruning with INT8 gives the biggest savings. On ResNet-18, energy drops by <strong>85.9%</strong>—from <strong>202.3 down to 28.5 millijoules</strong> per image—making it <strong>7.6 times faster</strong> and shrinking size from <strong>44.9 MB to 1.93 MB</strong>. MobileNetV2 also saves <strong>64.4%</strong>."</li>
        <li>"Now compare that with the <strong>right card (Unstructured U50)</strong>: even after zeroing 50% of weights, U50 saves only <strong>3.9%</strong> on ResNet-18 and <strong>0.4%</strong> on MobileNetV2, which is not statistically significant, because dense CPU kernels still multiply all zeros."</li>
        <li>"So on CIFAR-10, real hardware savings come from INT8 and physical pruning—not unstructured zeroing. Next, <strong>Suraiya</strong> will walk you through our Chest X-Ray results and conclusions."</li>
      </ol>
      <div class="bn-hint">মনে রাখার সূত্র: বাম (Q: ৭০.৩% ও ৪৮.৫%) &rarr; মাঝ (S60+Q: ৮৫.৯%, ৭.৬× দ্রুত ও ৬৪.৪%) &rarr; ডান (U50: ৩.৯% ও ০.৪%, ব্যর্থ) &rarr; সুরাইয়াকে হ্যান্ডওভার।</div>
    </div>
  </div>
</div>

<div class="slide-block">
  <div class="badge-row">
    <div class="slide-name">Slide 8 — Thank You (After Suraiya finishes Slide 7)</div>
    <div class="time-tag">~15 sec</div>
  </div>
  <div class="slide-top">
    <img class="thumb" src="{s8}" alt="Slide 8"/>
    <div>
      <ol class="lines">
        <li>"Thank you Sir and everyone for your time. Across 108 models and 324 hardware-metered CPU runs, we are now happy to answer any questions."</li>
      </ol>
    </div>
  </div>
</div>

<div class="qa-box">
  <h2>Easy Spoken English Answers for Q&amp;A (If Sir Asks Arif)</h2>
  <div class="qa-item"><strong>1. Why did U50 fail to save CPU energy?</strong> &mdash; "Sir, U50 only sets weight values to zero without changing the tensor shape. Standard CPU kernels still multiply those zeros, so the real energy barely changes—only 0.4% to 3.9%."</div>
  <div class="qa-item"><strong>2. Did you really measure energy on hardware or just estimate it?</strong> &mdash; "We measured it directly using the Windows EMI hardware counter (<code>CPU:windows_emi</code>) on our Intel Core i5 CPU, and our code uses a <code>--require-hw</code> guard to block any software-estimated values."</div>
  <div class="qa-item"><strong>3. Why did you subtract idle power?</strong> &mdash; "Even when idle, Windows uses about 4.5 watts in the background. Subtracting the 20-second idle baseline isolates the exact energy used by the model itself."</div>
  <div class="qa-item"><strong>4. Why is patient-grouped split important for Chest X-Ray?</strong> &mdash; "If X-rays from the same patient appear in both training and validation, the model can memorize patient anatomy and show fake high accuracy. Splitting across 2,928 unique patients guarantees zero leakage."</div>
</div>

</body>
</html>
"""


def main() -> None:
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(build_html(), encoding="utf-8")
    print(f"Wrote balanced Arif script HTML: {OUT_HTML}")


if __name__ == "__main__":
    main()
