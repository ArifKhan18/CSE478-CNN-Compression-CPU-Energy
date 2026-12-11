"""Generate a dedicated, super-easy spoken English script PDF for Arif's slides (Slides 1, 2, 3, 4 & 8)."""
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
<title>CSE 478 Presentation Script — Md. Arif Khan (Slides 1, 2, 3, 4 & 8)</title>
<style>
  @page {{
    size: A4;
    margin: 14mm 14mm 14mm 14mm;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: "Segoe UI", "Nirmala UI", Arial, sans-serif;
    font-size: 10.2pt;
    line-height: 1.54;
    color: #1E293B;
    background: #FFFFFF;
  }}
  .header {{
    border: 2px solid #1B365D;
    border-top: 7px solid #1B365D;
    border-radius: 8px;
    padding: 13px 16px;
    margin-bottom: 13px;
    background: #F8FAFC;
  }}
  .pill {{
    display: inline-block;
    font-size: 8.3pt;
    font-weight: 700;
    color: #0F766E;
    background: #CCFBF1;
    padding: 2px 9px;
    border-radius: 99px;
    margin-bottom: 5px;
  }}
  h1 {{
    font-size: 16.5pt;
    color: #1B365D;
    margin-bottom: 4px;
  }}
  .sub {{
    font-size: 9.5pt;
    color: #475569;
  }}
  .tips {{
    background: #EFF6FF;
    border-left: 4px solid #1B365D;
    padding: 9px 12px;
    border-radius: 0 6px 6px 0;
    margin-bottom: 14px;
    font-size: 9.5pt;
    break-inside: avoid;
  }}
  .tips strong {{ color: #1B365D; }}
  .slide-block {{
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    padding: 11px 13px;
    margin-bottom: 13px;
    background: #FFFFFF;
    break-inside: avoid;
  }}
  .slide-top {{
    display: grid;
    grid-template-columns: 185px 1fr;
    gap: 12px;
    align-items: start;
  }}
  .thumb {{
    border: 1px solid #CBD5E1;
    border-radius: 5px;
    width: 100%;
    height: auto;
    display: block;
  }}
  .badge-row {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 5px;
  }}
  .slide-name {{
    font-size: 11.2pt;
    font-weight: 800;
    color: #1B365D;
  }}
  .time-tag {{
    font-size: 8.2pt;
    font-weight: 700;
    color: #FFFFFF;
    background: #0F766E;
    padding: 2px 8px;
    border-radius: 99px;
  }}
  .cue {{
    font-size: 8.6pt;
    color: #0F766E;
    font-weight: 700;
    margin-bottom: 5px;
  }}
  .speech {{
    font-size: 10.2pt;
    color: #0F172A;
    line-height: 1.56;
  }}
  .speech p {{ margin-bottom: 6px; }}
  .speech p:last-child {{ margin-bottom: 0; }}
  .bn-hint {{
    margin-top: 7px;
    padding: 5px 9px;
    background: #F8FAFC;
    border-left: 3px solid #0F766E;
    font-size: 9pt;
    color: #334155;
    font-family: "Nirmala UI", "Segoe UI", sans-serif;
  }}
  .qa-box {{
    border: 1px solid #CBD5E1;
    border-top: 4px solid #0F766E;
    border-radius: 7px;
    padding: 11px 13px;
    background: #F8FAFC;
    break-inside: avoid;
  }}
  .qa-box h2 {{
    font-size: 11.5pt;
    color: #1B365D;
    margin-bottom: 7px;
  }}
  .qa-item {{
    margin-bottom: 7px;
    font-size: 9.6pt;
  }}
  .qa-item strong {{ color: #1B365D; }}
  .page-break {{ page-break-before: always; }}
</style>
</head>
<body>

<div class="header">
  <div class="pill">CSE 478 (NNFS Lab) · Easy Spoken English Script · Part 1</div>
  <h1>10-Minute Presentation Script — Md. Arif Khan (ID: 22235103118)</h1>
  <div class="sub"><strong>Your Slides:</strong> Slide 1 (Welcome) &bull; Main Slides 2, 3, 4 (Part 1) &bull; Slide 8 (Thank You) &nbsp;|&nbsp; <strong>Your Target Time:</strong> ~4.5 to 5 minutes &nbsp;|&nbsp; <strong>Teammate (Slides 5–7):</strong> Suraiya Karim</div>
</div>

<div class="tips">
  <strong>How to deliver naturally (human style, no stress):</strong> Speak slowly and clearly. You do NOT need to memorize every single word—just keep the <strong>bold numbers</strong> in mind and look at the slide thumbnails while talking. Total presentation limit is <strong>10 minutes</strong>: finish your part cleanly in ~4.5 minutes and pass the floor to Suraiya for Slides 5–7.
</div>

<div class="slide-block">
  <div class="badge-row">
    <div class="slide-name">Slide 1 — Welcome &amp; Team Introduction</div>
    <div class="time-tag">~25 seconds</div>
  </div>
  <div class="slide-top">
    <img class="thumb" src="{s1}" alt="Slide 1"/>
    <div>
      <div class="cue">[Look at Sir &amp; audience, smile, and start]</div>
      <div class="speech">
        <p>"Assalamu Alaikum everyone, and thank you Sir for giving us the chance to present our CSE 478 lab project. My name is <strong>Md. Arif Khan</strong>, and my teammate is <strong>Suraiya Karim</strong>, supervised by <strong>Adnan Sakib Sir</strong>."</p>
        <p>"Today we will talk about a very practical question: <strong>Does Neural Network Compression Actually Save Energy?</strong> We tested pruning and INT8 quantization on a normal laptop CPU. I will cover the problem, methodology, and CIFAR-10 results in the first three slides, and then Suraiya will present the Chest X-Ray results and conclusions."</p>
      </div>
      <div class="bn-hint">বাংলা মনে রাখার সূত্র: সালাম দিয়ে দুজনের নাম ও সুপারভাইজার স্যারের নাম বলবেন, প্রজেক্টের মূল প্রশ্ন বলবেন, আর জানাবেন প্রথম ৩ স্লাইড আপনি এবং পরের ৩ স্লাইড সুরাইয়া বলবে।</div>
    </div>
  </div>
</div>

<div class="slide-block">
  <div class="badge-row">
    <div class="slide-name">Slide 2 (Main Slide 1) — Problem, Literature Gap &amp; Research Questions</div>
    <div class="time-tag">~1 min 20 sec</div>
  </div>
  <div class="slide-top">
    <img class="thumb" src="{s2}" alt="Slide 2"/>
    <div>
      <div class="cue">[Point to "The gap", then "The issue", then quickly sweep across steps 1 to 5 at bottom]</div>
      <div class="speech">
        <p>"First, why did we do this project? Most model compression papers—including our base paper by <strong>Shabir et al., 2025</strong>—only check file size or operation counts like MACs. They assume that if MACs drop, energy also drops. But they never actually measured energy on real hardware."</p>
        <p>"And here is the real problem on hardware: if you just set weights to zero without changing the tensor shape, a normal CPU still multiplies those zeros at full cost. On the other hand, <strong>INT8 quantization</strong> uses 8-bit integer math instead of 32-bit, so it saves huge energy even when MACs look the same."</p>
        <p>"To test this properly, we asked <strong>five simple questions</strong> shown at the bottom: first, how much CPU energy INT8 and physical pruning actually save; second, whether 50% unstructured pruning <strong>U50</strong> really saves energy; third, which cheap metric predicts energy best; fourth, how many runs it takes to pay back training energy; and fifth, whether results on CIFAR-10 also hold on Chest X-Ray images."</p>
      </div>
      <div class="bn-hint">বাংলা মনে রাখার সূত্র: (১) আগের পেপারে আসল এনার্জি মাপা হয়নি; (২) জিরো করলেও CPU গুণ করে, কিন্তু INT8-এ কাজ কমে; (৩) নিচের ১–৫ নম্বর প্রশ্নগুলো ছোট করে বলে যাবেন।</div>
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
      <div class="cue">[Walk calmly down numbers 1, 2, 3, and 4 on the left]</div>
      <div class="speech">
        <p>"Now let's look at how we ran the experiment in four clear steps."</p>
        <p>"<strong>Number 1, Models and Datasets:</strong> We trained two famous CNNs—<strong>ResNet-18</strong> and <strong>MobileNetV2</strong>—across <strong>three random seeds</strong> on two datasets: <strong>CIFAR-10</strong> for normal small images, and <strong>Chest X-Ray Pneumonia</strong> for medical diagnosis. On X-Ray, we separated <strong>2,928 patients</strong> strictly by patient ID so there is <strong>zero patient overlap</strong> between training and validation."</p>
        <p>"<strong>Number 2, Compression Variants:</strong> From each baseline, we built nine versions: baseline <strong>B</strong>, 50% unstructured zeroing <strong>U50</strong>, physical filter pruning <strong>S20, S40, and S60</strong> using DepGraph, static INT8 quantization <strong>Q</strong>, and combined pruning plus INT8. In total, that gave us <strong>108 models</strong> trained on Kaggle T4 GPUs."</p>
        <p>"<strong>Number 3, Hardware Telemetry:</strong> We ran every model on a normal <strong>Intel Core i5 laptop CPU</strong> using PyTorch's <code>onednn</code> backend. Instead of guessing power from formulas, we read the real <strong>Windows EMI hardware energy counter</strong> with a strict safety check so zero estimated rows were allowed. Overall, we ran <strong>324 shuffled runs</strong> covering over <strong>424,000 inferences</strong>."</p>
        <p>"<strong>Number 4, Net Energy Formula:</strong> Before each session, we measured the laptop's idle power for 20 seconds and subtracted it, as shown in the formula <code>(E_run - P_idle × T_run) / N</code>, so we only measure the neural network's own energy. Finally, we used Holm–Bonferroni statistical tests across the three seeds."</p>
      </div>
      <div class="bn-hint">বাংলা মনে রাখার সূত্র: ১–২–৩–৪ ধরে এগোবেন—(১) ২ মডেল, ২ ডেটাসেট, ০ রোগী লিকেজ; (২) ৯ ধরন = ১০৮ মডেল; (৩) ল্যাপটপ CPU-তে আসল Windows EMI মিটারে ৩২৪ রান; (৪) অলস পাওয়ার বাদ দিয়ে নেট এনার্জি হিসাব।</div>
    </div>
  </div>
</div>

<div class="slide-block">
  <div class="badge-row">
    <div class="slide-name">Slide 4 (Main Slide 3) — CIFAR-10 Results, U50 Audit &amp; Handover</div>
    <div class="time-tag">~1 min 20 sec</div>
  </div>
  <div class="slide-top">
    <img class="thumb" src="{s4}" alt="Slide 4"/>
    <div>
      <div class="cue">[Point left card -> middle card -> right card, then pass smoothly to Suraiya]</div>
      <div class="speech">
        <p>"Here are our CIFAR-10 results, and the difference between the three columns is very clear."</p>
        <p>"Look at the <strong>left box</strong> first: just applying <strong>static INT8 quantization (Q)</strong>—with zero retraining—cuts net CPU energy by <strong>70.3%</strong> on ResNet-18 with almost zero accuracy loss (just <strong>0.01%</strong>), and <strong>48.5%</strong> on MobileNetV2."</p>
        <p>"Next, in the <strong>middle box</strong>, when we combine 60% physical pruning with INT8 (<strong>S60+Q</strong>), ResNet-18 saves <strong>85.9% energy</strong>—dropping from <strong>202.3 down to 28.5 millijoules</strong> per image, running <strong>7.6 times faster</strong>, and shrinking from <strong>44.9 MB to just 1.93 MB</strong>. MobileNetV2 also saves <strong>64.4%</strong>."</p>
        <p>"Now look at the <strong>right box</strong>: 50% unstructured pruning (<strong>U50</strong>) only saves <strong>3.9%</strong> on ResNet-18 and <strong>0.4%</strong> on MobileNetV2. Statistically, that is not significant at all, because standard dense CPU kernels still compute all those zero weights."</p>
        <p>"So on normal images, real INT8 and physical pruning win big, while unstructured pruning fails to save CPU energy. Now I would like to invite <strong>Suraiya</strong> to present our Chest X-Ray clinical results and final findings."</p>
      </div>
      <div class="bn-hint">বাংলা মনে রাখার সূত্র: বাম কার্ড (`Q`: ৭০.৩% ও ৪৮.৫% সাশ্রয়) → মাঝের কার্ড (`S60+Q`: ৮৫.৯% ও ৬৪.৪% সাশ্রয়, ৭.৬× দ্রুত) → ডান কার্ড (`U50`: মাত্র ৩.৯% ও ০.৪%, ব্যর্থ!) → শেষে সুরাইয়াকে ডেকে দেবেন।</div>
    </div>
  </div>
</div>

<div class="slide-block">
  <div class="badge-row">
    <div class="slide-name">Slide 8 — Thank You &amp; Quick Spoken English Answers for Q&amp;A</div>
    <div class="time-tag">~15 sec + Q&amp;A</div>
  </div>
  <div class="slide-top">
    <img class="thumb" src="{s8}" alt="Slide 8"/>
    <div>
      <div class="cue">[After Suraiya finishes Slide 7, both say closing line]</div>
      <div class="speech">
        <p>"Thank you Sir and everyone for listening. We are now happy to answer any questions."</p>
      </div>
      <div class="bn-hint">নিচে স্যারের সম্ভাব্য প্রশ্নের ৪টি সহজ ইংরেজি উত্তর দেওয়া হলো—দরকার হলে এখান থেকে দেখে বলবেন।</div>
    </div>
  </div>
</div>

<div class="qa-box">
  <h2>Quick Easy Spoken English Q&amp;A Backup (For Arif)</h2>
  <div class="qa-item"><strong>1. Why did U50 fail to save energy even after zeroing 50% of weights?</strong><br/>"Sir, U50 only turns weight values into zeros, but the matrix shapes stay the same. Standard CPU kernels still multiply those zeros, so the real energy barely changes—only 0.4% to 3.9%."</div>
  <div class="qa-item"><strong>2. Did you really measure energy on hardware or just estimate it?</strong><br/>"We measured it directly using Windows Energy Metering Interface (<code>CPU:windows_emi</code>) hardware counters on our Intel Core i5 CPU, and we added a <code>--require-hw</code> check in our code so estimated rows are blocked."</div>
  <div class="qa-item"><strong>3. Why did you subtract idle power?</strong><br/>"Even when idle, Windows uses about 4.5 watts in the background. Subtracting that 20-second idle baseline isolates the exact energy used by the neural network alone."</div>
  <div class="qa-item"><strong>4. Why is patient-grouped splitting important for Chest X-Ray?</strong><br/>"If images from the same patient appear in both training and validation, the model can memorize patient anatomy and give fake high accuracy. Splitting across 2,928 unique patient IDs guarantees zero leakage."</div>
</div>

</body>
</html>
"""


def main() -> None:
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(build_html(), encoding="utf-8")
    print(f"Wrote Arif script HTML: {OUT_HTML}")


if __name__ == "__main__":
    main()
