import os
import tempfile
import time
import cv2
from PIL import Image
import google.generativeai as genai
import streamlit as st

st.set_page_config(
    page_title="CyberQalqan — Цифрлық сараптама порталы",
    page_icon="🛡️",
    layout="wide",
)

if "keep_alive_ts" not in st.session_state:
  st.session_state["keep_alive_ts"] = time.time()

st.markdown(
    """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Manrope', sans-serif;
    }

    .stApp {
        background:
            radial-gradient(circle at 12% 10%, rgba(56, 189, 248, 0.16), transparent 34%),
            radial-gradient(circle at 88% 14%, rgba(99, 102, 241, 0.16), transparent 36%),
            linear-gradient(160deg, #f8fafc 0%, #eef2ff 52%, #e0f2fe 100%) !important;
    }

    .top-navbar {
        background: rgba(255, 255, 255, 0.92);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(37, 99, 235, 0.18);
        padding: 14px 22px;
        border-radius: 16px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 20px;
        font-size: 14px;
        color: #0f172a;
        box-shadow: 0 8px 24px rgba(15, 23, 42, 0.06);
        flex-wrap: wrap;
        gap: 12px;
    }
    .top-navbar a {
        color: #1d4ed8;
        text-decoration: none;
        font-weight: 800;
        border-bottom: 2px solid rgba(29, 78, 216, 0.25);
    }
    .top-navbar a:hover {
        color: #0284c7;
        border-bottom-color: #0284c7;
    }
    .phone-item {
        background: linear-gradient(135deg, #eff6ff 0%, #f0f9ff 100%);
        padding: 6px 12px;
        border-radius: 999px;
        border: 1px solid #bfdbfe;
        font-size: 12.5px;
        font-weight: 700;
        color: #1e3a8a;
        display: inline-block;
        margin: 2px 0;
    }

    .header-banner {
        position: relative;
        overflow: hidden;
        background: linear-gradient(120deg, #0f172a 0%, #1d4ed8 48%, #0284c7 100%);
        color: #ffffff;
        padding: 30px 32px;
        border-radius: 22px;
        margin-bottom: 22px;
        box-shadow: 0 16px 36px rgba(29, 78, 216, 0.28);
        border: 1px solid rgba(255, 255, 255, 0.22);
    }
    .header-banner::after {
        content: "";
        position: absolute;
        top: -55%;
        right: -12%;
        width: 340px;
        height: 340px;
        background: radial-gradient(circle, rgba(125, 211, 252, 0.35), transparent 70%);
        pointer-events: none;
    }
    .header-badge {
        display: inline-block;
        background: rgba(255, 255, 255, 0.16);
        border: 1px solid rgba(255, 255, 255, 0.28);
        color: #e0f2fe;
        padding: 5px 12px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 0.4px;
        margin-bottom: 10px;
    }
    .header-title {
        font-size: 34px;
        font-weight: 800;
        color: #ffffff;
        margin: 0;
        letter-spacing: -0.6px;
        text-shadow: 0 2px 12px rgba(0, 0, 0, 0.22);
    }
    .header-subtitle {
        font-size: 15.5px;
        color: #e0f2fe;
        margin-top: 8px;
        margin-bottom: 0;
        font-weight: 500;
    }

    div[data-testid="stTabs"] button {
        background: rgba(255, 255, 255, 0.78) !important;
        border: 1px solid #cbd5e1 !important;
        border-radius: 12px !important;
        padding: 10px 18px !important;
        font-weight: 700 !important;
        color: #1e293b !important;
        transition: all 0.2s ease !important;
    }
    div[data-testid="stTabs"] button[aria-selected="true"] {
        background: linear-gradient(120deg, #1d4ed8 0%, #0284c7 100%) !important;
        color: #ffffff !important;
        border-color: transparent !important;
        box-shadow: 0 8px 18px rgba(2, 132, 199, 0.28) !important;
    }

    div.stButton > button {
        background: linear-gradient(120deg, #1e3a8a 0%, #2563eb 55%, #0284c7 100%) !important;
        color: #ffffff !important;
        font-size: 15.5px !important;
        font-weight: 800 !important;
        padding: 13px 24px !important;
        border: none !important;
        border-radius: 12px !important;
        width: 100%;
        box-shadow: 0 8px 20px rgba(37, 99, 235, 0.30);
        transition: transform 0.2s ease, box-shadow 0.2s ease !important;
    }
    div.stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 12px 26px rgba(2, 132, 199, 0.42);
    }

    .score-hero {
        background: linear-gradient(135deg, #ffffff 0%, #f0f9ff 100%);
        border: 1px solid #bae6fd;
        border-left: 9px solid #0284c7;
        border-radius: 18px;
        padding: 22px 26px;
        margin-bottom: 16px;
        box-shadow: 0 12px 26px rgba(2, 132, 199, 0.12);
    }
    .score-label {
        font-size: 12.5px;
        font-weight: 800;
        color: #0369a1;
        text-transform: uppercase;
        letter-spacing: 0.7px;
    }
    .score-number {
        font-size: 44px;
        font-weight: 800;
        background: linear-gradient(90deg, #1e3a8a, #0284c7);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        line-height: 1.15;
        margin-top: 4px;
    }
    .score-bar-wrap {
        width: 100%;
        height: 10px;
        background: #e2e8f0;
        border-radius: 999px;
        overflow: hidden;
        margin-top: 12px;
    }
    .score-bar-fill {
        height: 100%;
        border-radius: 999px;
        background: linear-gradient(90deg, #10b981 0%, #f59e0b 50%, #ef4444 100%);
    }

    .verdict-ai {
        background: linear-gradient(135deg, #fef2f2 0%, #fee2e2 100%);
        border: 2px solid #ef4444;
        color: #991b1b;
        padding: 18px 20px;
        border-radius: 14px;
        font-weight: 800;
        font-size: 16px;
        margin-bottom: 16px;
        box-shadow: 0 8px 18px rgba(239, 68, 68, 0.14);
    }
    .verdict-effect {
        background: linear-gradient(135deg, #fffbeb 0%, #fef3c7 100%);
        border: 2px solid #f59e0b;
        color: #92400e;
        padding: 18px 20px;
        border-radius: 14px;
        font-weight: 800;
        font-size: 16px;
        margin-bottom: 16px;
        box-shadow: 0 8px 18px rgba(245, 158, 11, 0.14);
    }
    .verdict-real {
        background: linear-gradient(135deg, #f0fdf4 0%, #dcfce7 100%);
        border: 2px solid #16a34a;
        color: #166534;
        padding: 18px 20px;
        border-radius: 14px;
        font-weight: 800;
        font-size: 16px;
        margin-bottom: 16px;
        box-shadow: 0 8px 18px rgba(22, 163, 74, 0.14);
    }

    .report-card {
        background: rgba(255, 255, 255, 0.94);
        padding: 22px 24px;
        border-radius: 16px;
        border: 1px solid #cbd5e1;
        box-shadow: 0 8px 22px rgba(15, 23, 42, 0.06);
        margin-bottom: 20px;
    }

    [data-testid="stFileUploader"] section {
        border: 2px dashed #0284c7 !important;
        background: rgba(255, 255, 255, 0.85) !important;
        border-radius: 16px !important;
    }
</style>
""",
    unsafe_allow_html=True,
)

st.markdown(
    """
<div class="top-navbar">
    <div>🏛️ <b>Әділет министрлігі:</b> <a href="https://www.gov.kz/memleket/entities/adilet" target="_blank">gov.kz/adilet</a></div>
    <div>
        🛡️ <b>Шұғыл байланыс:</b>
        <span class="phone-item">📞 <b>102</b> (Полиция)</span>
        <span class="phone-item">☎️ <b>1414</b> (eGov)</span>
        <span class="phone-item">🆘 <b>111</b> (Балалар құқығы)</span>
        <span class="phone-item">⛑️ <b>150</b> (Дағдарыс орталығы)</span>
    </div>
</div>
""",
    unsafe_allow_html=True,
)

GEMINI_KEY = st.secrets.get("GEMINI_KEY", "")
if GEMINI_KEY:
  genai.configure(api_key=GEMINI_KEY)

MODELS_LIST = ["gemini-2.5-flash", "gemini-1.5-flash"]

FORENSIC_RULES = """
Сіз заңдық және криминалистикалық сараптама жүргізетін әмбебап цифрлық сарапшысыз.
Берілген кез келген материалды (адам, жануар, табиғат, нысан, оқиға, қимыл, фон, аудио) алдын ала шектеусіз, бейтарап әрі мұқият тексеріңіз.
Мақсат: жалған монтаж, синтетикалық генерация, құқыққа қайшы жалған көріністер немесе жалған айыптауларға себеп болатын өзгерістерді анықтау.

ПАЙЫЗ ШКАЛАСЫ (0-ден 100-ге дейінгі ЖИ / синтетикалық өзгеріс пайызы):
- 0% - 5%: Таза шынайы түсірілім немесе өте жеңіл табиғи/камера эффектісі.
- 10% - 50%: Ішінара өзгеріс немесе монтаж (фонды ауыстыру, сүзгі/эффект қосу, ішінара өңдеу немесе аудионың бір бөлігін өзгерту).
- 51% - 100%: Толық ЖИ генерациясы, deepfake, жалған оқиға/қимыл монтажы немесе синтетикалық аудио.

ЖАУАП ФОРМАТЫН ДӘЛ САҚТАҢЫЗ:
SCORE: [0 мен 100 арасындағы сан]
VERDICT: [Қысқа әрі нақты қорытынды]
REASON: [Материалдағы нақты байқалған визуалдық немесе акустикалық дәлелдер]
"""


def run_with_progress(task_fn):
  status_box = st.empty()
  prog_bar = st.progress(0)
  status_box.markdown("**Тексерілуде — 15%**")
  prog_bar.progress(15)
  time.sleep(0.08)
  status_box.markdown("**Тексерілуде — 45%**")
  prog_bar.progress(45)
  result = task_fn()
  status_box.markdown("**Тексерілуде — 80%**")
  prog_bar.progress(80)
  time.sleep(0.08)
  status_box.markdown("**Тексерілуде — 100%**")
  prog_bar.progress(100)
  time.sleep(0.12)
  status_box.empty()
  prog_bar.empty()
  return result


def compress_image(pil_img, max_size=(1024, 1024)):
  img_copy = pil_img.copy()
  img_copy.thumbnail(max_size, Image.Resampling.LANCZOS)
  return img_copy


def extract_frames_from_video(video_bytes, max_frames=8):
  frames = []
  tmp_path = None
  try:
    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as tmp:
      tmp.write(video_bytes)
      tmp_path = tmp.name

    cap = cv2.VideoCapture(tmp_path)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if total_frames <= 0:
      cap.release()
      return frames

    step = max(1, total_frames // max_frames)
    for i in range(0, total_frames, step):
      cap.set(cv2.CAP_PROP_POS_FRAMES, i)
      ret, frame = cap.read()
      if ret:
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        frames.append(Image.fromarray(rgb_frame))
      if len(frames) >= max_frames:
        break
    cap.release()
  finally:
    if tmp_path and os.path.exists(tmp_path):
      os.unlink(tmp_path)
  return frames


def parse_score_verdict_reason(res_text):
  score = 0.0
  verdict = "Сараптама қорытындысы"
  reason = res_text

  if "SCORE:" in res_text:
    try:
      score_line = res_text.split("SCORE:", 1)[1].splitlines()[0].strip()
      cleaned = "".join(c for c in score_line if c.isdigit() or c == ".")
      if cleaned:
        score = max(0.0, min(100.0, float(cleaned)))
    except Exception:
      pass

  if "VERDICT:" in res_text:
    verdict = res_text.split("VERDICT:", 1)[1].splitlines()[0].strip()

  if "REASON:" in res_text:
    reason = res_text.split("REASON:", 1)[1].strip()

  return score, verdict, reason


def run_gemini(prompt_text, pil_imgs=None, file_part=None):
  if not GEMINI_KEY:
    return (
        None,
        "⚠️ Gemini API кілті (GEMINI_KEY) Streamlit Secrets бөлімінде"
        " көрсетілмеген!",
    )

  last_err = ""
  for m_name in MODELS_LIST:
    try:
      model = genai.GenerativeModel(m_name)
      contents = [prompt_text]
      if pil_imgs:
        for img in pil_imgs:
          contents.append(compress_image(img))
      if file_part is not None:
        contents.append(file_part)

      resp = model.generate_content(contents)
      if resp and resp.
