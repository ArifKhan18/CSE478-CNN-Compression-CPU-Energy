"""Generate a natural, everyday-English spoken presentation script PDF for Arif (Slides 1–4 & 8)."""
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
<title>CSE 478 Easy Everyday English Script — Md. Arif Khan</title>
<style>
  @page {{
    size: A4;
    margin: 12mm 13mm 12mm 13mm;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: "Segoe UI", "Nirmala UI", Arial, sans-serif;
    font-size: 9.8pt;
    line-height: 1.5;
    color: #1E293B;
    background: #FFFFFF;
  }}
  .header {{
    border: 1.5px solid #1B365D;
    border-top: 6px solid #1B365D;
    border-radius: 7px;
    padding: 10px 14px;
    margin-bottom: 10px;
    background: #F8FAFC;
  }}
  h1 {{
    font-size: 14.6pt;
    color: #1B365D;
    margin-bottom: 3px;
  }}
  .sub {{ font-size: 9pt; color: #475569; }}
  .tip-bar {{
    background: #EFF6FF;
    border-left: 4px solid #1B365D;
    padding: 7px 11px;
    margin-bottom: 10px;
    font-size: 9pt;
    color: #1E293B;
    font-family: "Nirmala UI", "Segoe UI", sans-serif;
    border-radius: 0 5px 5px 0;
  }}
  .slide-block {{
    border: 1px solid #CBD5E1;
    border-radius: 7px;
    padding: 9px 12px;
    margin-bottom: 10px;
    background: #FFFFFF;
    break-inside: avoid;
  }}
  .slide-top {{
    display: grid;
    grid-template-columns: 165px 1fr;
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
    margin-bottom: 4px;
  }}
  .slide-name {{ font-size: 10.6pt; font-weight: 800; color: #1B365D; }}
  .time-tag {{
    font-size: 7.8pt;
    font-weight: 700;
    color: #FFFFFF;
    background: #0F766E;
    padding: 2px 8px;
    border-radius: 99px;
  }}
  .cue {{
    font-size: 8.4pt;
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
    font-size: 9.7pt;
  }}
  .bn-hint {{
    padding: 5px 9px;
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
  .qa-box h2 {{ font-size: 10.8pt; color: #1B365D; margin-bottom: 6px; }}
  .qa-item {{ margin-bottom: 6px; font-size: 9.4pt; }}
  .qa-item:last-child {{ margin-bottom: 0; }}
  .qa-item strong {{ color: #1B365D; }}
</style>
</head>
<body>

<div class="header">
  <h1>Super Easy Spoken English Script — Md. Arif Khan (ID: 22235103118)</h1>
  <div class="sub"><strong>Your Slides:</strong> Slide 1 (Welcome) &bull; Slides 2, 3, 4 (Your 3 Main Slides) &bull; Slide 8 (Thank You) &nbsp;|&nbsp; <strong>Your Time:</strong> ~4.5 to 5 min &nbsp;|&nbsp; Next: <strong>Suraiya (Slides 5–7)</strong></div>
</div>

<div class="tip-bar">
  <strong>ভয় না পেয়ে বলার সহজ কৌশল:</strong> এখানে কোনো কঠিন বা ভারী ইংরেজি শব্দ রাখা হয়নি। মুখস্থ না করে বাংলা মানেটা মাথায় রেখে নিজের মতো ধীরে ধীরে সহজ ইংরেজিতে বলুন—ভালো হবেই!
</div>

<div class="slide-block">
  <div class="badge-row">
    <div class="slide-name">Slide 1 — Welcome &amp; Team Introduction</div>
    <div class="time-tag">~30 sec</div>
  </div>
  <div class="slide-top">
    <img class="thumb" src="{s1}" alt="Slide 1"/>
    <div>
      <div class="cue">[Smile, look at Sir and everyone]</div>
      <ol class="lines">
        <li>"Assalamu Alaikum Sir and everyone. Good afternoon."</li>
        <li>"I am <strong>Md. Arif Khan</strong>, and my teammate is <strong>Suraiya Karim</strong>. Our supervisor is <strong>Adnan Sakib Sir</strong>."</li>
        <li>"Today, our project topic is: <strong>Does Neural Network Compression Actually Save Energy?</strong>"</li>
        <li>"In simple words, we checked whether making an AI model smaller really saves electricity on a normal laptop CPU."</li>
        <li>"We have 10 minutes. I will present the first three slides, and then Suraiya will present the last three slides."</li>
      </ol>
      <div class="bn-hint"><strong>কী বলছেন (বাংলায়):</strong> সালাম দিয়ে দুজনের ও স্যারের নাম বললেন → সহজ কথায় বললেন AI মডেল ছোট করলে ল্যাপটপের বিদ্যুৎ আসলেই বাঁচে কি না সেটাই দেখেছেন → ৩+৩ স্লাইডের ভাগ বলে পরের স্লাইডে যাবেন।</div>
    </div>
  </div>
</div>

<div class="slide-block">
  <div class="badge-row">
    <div class="slide-name">Slide 2 (Main 1) — Problem, Literature Gap &amp; 5 Questions</div>
    <div class="time-tag">~1 min 20 sec</div>
  </div>
  <div class="slide-top">
    <img class="thumb" src="{s2}" alt="Slide 2"/>
    <div>
      <div class="cue">[Point to "The gap", then "The issue", then point across 1 to 5 at bottom]</div>
      <ol class="lines">
        <li>"Let us start with why this topic is important. Everyone wants smaller AI models that use less battery and electricity."</li>
        <li>"In many past papers—like our base paper <strong>Shabir et al., 2025</strong>—researchers compressed models and checked only file size or operation counts, called MACs."</li>
        <li>"They guessed that if the file is smaller, energy must be lower too. But they never actually measured real power on hardware."</li>
        <li>"Here is the problem we found: if you only turn weights into zeros without really removing them, a normal CPU still calculates those zeros. So no energy is saved."</li>
        <li>"On the other hand, <strong>8-bit quantization (INT8)</strong> uses small integer numbers instead of big decimal numbers, so the CPU really works less and saves energy."</li>
        <li>"So we tested <strong>five simple questions</strong> at the bottom: 1) How much energy INT8 and real pruning save; 2) Does U50 zeroing save energy; 3) Which number predicts energy best; 4) How fast it pays back its training cost; and 5) Do the results stay the same on Chest X-Ray images."</li>
      </ol>
      <div class="bn-hint"><strong>কী বলছেন (বাংলায়):</strong> আগের পেপারে আসল বিদ্যুৎ মাপেনি, শুধু অনুমান করেছে → ওজন <strong>0</strong> করলে CPU তবুও গুণ করে, কিন্তু INT8 ছোট সংখ্যায় কাজ করে বলে বিদ্যুৎ বাঁচে → নিচের ১ থেকে ৫ প্রশ্ন সহজ করে পড়ে দেবেন।</div>
    </div>
  </div>
</div>

<div class="slide-block">
  <div class="badge-row">
    <div class="slide-name">Slide 3 (Main 2) — Method &amp; Real Energy Measurement</div>
    <div class="time-tag">~1 min 25 sec</div>
  </div>
  <div class="slide-top">
    <img class="thumb" src="{s3}" alt="Slide 3"/>
    <div>
      <div class="cue">[Follow steps 1, 2, 3, and 4 from top to bottom on the left]</div>
      <ol class="lines">
        <li>"Now I will explain how we did the full experiment in four simple steps."</li>
        <li>"<strong>Step 1, Models and Datasets:</strong> We used two models—<strong>ResNet-18</strong>, which is a heavy model, and <strong>MobileNetV2</strong>, which is already a lightweight model."</li>
        <li>"We tested them on <strong>CIFAR-10</strong> normal photos and <strong>Chest X-Ray</strong> medical images. On X-Ray, we kept each of the <strong>2,928 patients</strong> in only one group, so the model cannot cheat by seeing the same patient twice."</li>
        <li>"<strong>Step 2, Nine Versions:</strong> We ran everything <strong>3 times</strong> to take a fair average. For each model, we made <strong>9 versions</strong>: normal model (B), 50% zeroed weights (U50), physically cutting 20%, 40%, and 60% of filters (S20, S40, S60), 8-bit INT8 (Q), and both combined. In total, we made <strong>108 models</strong>."</li>
        <li>"<strong>Step 3, Real Laptop Test:</strong> We tested all 108 models on a normal <strong>Intel Core i5 laptop CPU</strong>. Instead of guessing, we read the real built-in <strong>Windows energy meter</strong>—running <strong>324 tests</strong> and over <strong>424,000 images</strong>."</li>
        <li>"<strong>Step 4, Clean Net Energy:</strong> Even when nothing is running, Windows uses about 4.5 watts in the background. So we measured idle power for 20 seconds and subtracted it, leaving only our AI model's true energy."</li>
      </ol>
      <div class="bn-hint"><strong>কী বলছেন (বাংলায়):</strong> ১) ভারী ResNet-18 আর হালকা MobileNetV2 নিয়েছি, X-Ray-তে একই রোগী দুই দিকে রাখিনি; ২) ৩ বার করে ৯ ধরন = ১০৮ মডেল; ৩) ল্যাপটপের আসল Windows বিদ্যুৎ মিটারে ৩২৪ টেস্ট; ৪) ব্যাকগ্রাউন্ড বিদ্যুৎ বাদ দিয়ে আসল এনার্জি বের করেছি।</div>
    </div>
  </div>
</div>

<div class="slide-block">
  <div class="badge-row">
    <div class="slide-name">Slide 4 (Main 3) — CIFAR-10 Results &amp; Handover to Suraiya</div>
    <div class="time-tag">~1 min 15 sec</div>
  </div>
  <div class="slide-top">
    <img class="thumb" src="{s4}" alt="Slide 4"/>
    <div>
      <div class="cue">[Point left box &rarr; middle box &rarr; right box, then pass to Suraiya]</div>
      <ol class="lines">
        <li>"Now let us see what we found on CIFAR-10. Just look at the three boxes here."</li>
        <li>"First, look at the <strong>left box (INT8 Alone)</strong>: Just converting the model to 8-bit (<strong>Q</strong>)—with zero extra training—saves <strong>70.3%</strong> energy on ResNet-18, while accuracy drops by only <strong>0.01%</strong>. On MobileNetV2, it saves <strong>48.5%</strong>."</li>
        <li>"Second, look at the <strong>middle box (S60+Q)</strong>: When we physically cut 60% of the model and convert it to 8-bit, the savings are huge. ResNet-18 saves <strong>85.9%</strong> energy—dropping from <strong>202.3 down to 28.5 millijoules</strong> per image. It also runs <strong>7.6 times faster</strong> and shrinks from <strong>44.9 MB to under 2 MB</strong>. MobileNetV2 saves <strong>64.4%</strong>."</li>
        <li>"Third, look at the <strong>right box (U50 Fails)</strong>: Making 50% of weights zero saves only <strong>3.9%</strong> on ResNet-18 and <strong>0.4%</strong> on MobileNetV2. That is basically no real saving, because the CPU still calculates all those zeros."</li>
        <li>"So our main message is clear: INT8 and physical pruning really save power, while U50 does not. Now, I invite <strong>Suraiya</strong> to show our Chest X-Ray results and final conclusions."</li>
      </ol>
      <div class="bn-hint"><strong>কী বলছেন (বাংলায়):</strong> বাম বক্স (শুধু INT8-এ ৭০.৩% ও ৪৮.৫% বাঁচে) &rarr; মাঝের বক্স (<strong>S60+Q</strong>-তে ৮৫.৯% ও ৬৪.৪% বাঁচে, ৭.৬× দ্রুত) &rarr; ডান বক্স (<strong>U50</strong>-তে মাত্র ৩.৯% ও ০.৪%, কোনো কাজ হয় না) &rarr; এবার সুরাইয়াকে ডেকে দেবেন।</div>
    </div>
  </div>
</div>

<div class="slide-block">
  <div class="badge-row">
    <div class="slide-name">Slide 8 — Closing Line (After Suraiya finishes Slide 7)</div>
    <div class="time-tag">~10 sec</div>
  </div>
  <div class="slide-top">
    <img class="thumb" src="{s8}" alt="Slide 8"/>
    <div>
      <ol class="lines">
        <li>"Thank you Sir and everyone for listening. Now we are happy to answer any questions."</li>
      </ol>
    </div>
  </div>
</div>

<div class="qa-box">
  <h2>4 Super-Easy Spoken English Answers (If Sir Asks Arif)</h2>
  <div class="qa-item"><strong>1. Why did U50 fail to save energy?</strong> &mdash; "Sir, in U50 we only turned numbers into zeros, we did not make the matrix smaller. So the CPU still multiplied every zero, and energy did not drop."</div>
  <div class="qa-item"><strong>2. Did you really measure hardware energy?</strong> &mdash; "Yes Sir, we used the built-in Windows energy meter on our Intel Core i5 laptop, not any software guess."</div>
  <div class="qa-item"><strong>3. Why did you subtract idle power?</strong> &mdash; "Because Windows itself uses around 4.5 watts even when nothing is running. Removing that gives the exact energy of our AI model."</div>
  <div class="qa-item"><strong>4. Why did you separate patients on Chest X-Ray?</strong> &mdash; "Because one patient can have multiple X-rays. Keeping each patient in only one group stops the model from memorizing the patient."</div>
</div>

</body>
</html>
"""


def main() -> None:
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(build_html(), encoding="utf-8")
    print(f"Wrote super-easy Arif script HTML: {OUT_HTML}")


if __name__ == "__main__":
    main()
