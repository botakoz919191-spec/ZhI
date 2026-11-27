import os
import re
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
    @import url('https://fonts.googleapis.com/css2?family=Manrope:wght@500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Manrope', sans-serif !important;
        font-size: 16.5px !important;
        color: #0f172a;
    }

    .stApp {
        background:
            radial-gradient(circle at 8% 8%, rgba(37, 99, 235, 0.14), transparent 36%),
            radial-gradient(circle at 92% 12%, rgba(14, 165, 233, 0.14), transparent 38%),
            linear-gradient(180deg, #f1f5f9 0%, #e2e8f0 100%) !important;
    }

    .block-container {
        padding-top: 1.4rem !important;
        padding-bottom: 2.5rem !important;
        max-width: 1280px !important;
    }

    .top-navbar {
        background: #ffffff;
        border: 1px solid #cbd5e1;
        border-bottom: 3px solid #1e3a8a;
        padding: 16px 24px;
        border-radius: 16px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 22px;
        font-size: 15px !important;
        color: #0f172a;
        box-shadow: 0 8px 20px rgba(15, 23, 42, 0.06);
        flex-wrap: wrap;
        gap: 14px;
    }
    .top-navbar a {
        color: #1d4ed8;
        text-decoration: none;
        font-weight: 800;
        font-size: 15.5px;
    }
    .phone-item {
        background: #eff6ff;
        padding: 7px 14px;
        border-radius: 10px;
        border: 1px solid #93c5fd;
        font-size: 14px !important;
        font-weight: 700;
        color: #1e3a8a;
        display: inline-block;
        margin: 2px;
    }

    .header-banner {
        position: relative;
        overflow: hidden;
        background: linear-gradient(125deg, #0b192c 0%, #172554 45%, #1d4ed8 100%);
        color: #ffffff;
        padding: 36px 38px;
        border-radius: 22px;
        margin-bottom: 24px;
        box-shadow: 0 18px 38px rgba(15, 23, 42, 0.22);
        border: 1px solid rgba(147, 197, 253, 0.35);
    }
    .header-banner::after {
        content: "";
        position: absolute;
        top: -40%;
        right: -8%;
        width: 360px;
        height: 360px;
        background: radial-gradient(circle, rgba(56, 189, 248, 0.28), transparent 70%);
        pointer-events: none;
    }
    .header-badge {
        display: inline-block;
        background: rgba(56, 189, 248, 0.18);
        border: 1px solid rgba(125, 211, 252, 0.55);
        color: #e0f2fe;
        padding: 6px 14px;
        border-radius: 999px;
        font-size: 13px !important;
        font-weight: 800;
        letter-spacing: 0.6px;
        margin-bottom: 12px;
    }
    .header-title {
        font-size: 42px !important;
        font-weight: 800 !important;
        color: #ffffff !important;
        margin: 0 !important;
        letter-spacing: -0.6px;
        line-height: 1.15;
    }
    .header-subtitle {
        font-size: 18px !important;
        color: #dbeafe !important;
        margin-top: 10px !important;
        margin-bottom: 0 !important;
        font-weight: 500;
        line-height: 1.5;
    }

    div[data-testid="stTabs"] button {
        background: #ffffff !important;
        border: 1.5px solid #cbd5e1 !important;
        border-radius: 14px !important;
        padding: 13px 22px !important;
        font-size: 16px !important;
        font-weight: 800 !important;
        color: #1e293b !important;
        box-shadow: 0 4px 10px rgba(15, 23, 42, 0.04);
    }
    div[data-testid="stTabs"] button[aria-selected="true"] {
        background: linear-gradient(120deg, #172554 0%, #1d4ed8 100%) !important;
        color: #ffffff !important;
        border-color: #1d4ed8 !important;
        box-shadow: 0 10px 22px rgba(29, 78, 216, 0.28) !important;
    }

    div.stButton > button {
        background: linear-gradient(120deg, #172554 0%, #1d4ed8 60%, #0284c7 100%) !important;
        color: #ffffff !important;
        font-size: 17px !important;
        font-weight: 800 !important;
        padding: 15px 28px !important;
        border: none !important;
        border-radius: 14px !important;
        width: 100%;
        box-shadow: 0 10px 22px rgba(29, 78, 216, 0.28);
        transition: transform 0.18s ease, box-shadow 0.18s ease !important;
    }
    div.stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 14px 28px rgba(2, 132, 199, 0.38);
    }

    .score-hero {
        background: #ffffff;
        border: 1.5px solid #93c5fd;
        border-left: 10px solid #1d4ed8;
        border-radius: 20px;
        padding: 26px 30px;
        margin-bottom: 18px;
        box-shadow: 0 12px 28px rgba(15, 23, 42, 0.08);
    }
    .score-label {
        font-size: 14px !important;
        font-weight: 800;
        color: #1e40af;
        text-transform: uppercase;
        letter-spacing: 0.8px;
    }
    .score-number {
        font-size: 54px !important;
        font-weight: 800 !important;
        color: #172554 !important;
        line-height: 1.1;
        margin-top: 6px;
    }
    .score-bar-wrap {
        width: 100%;
        height: 13px;
        background: #e2e8f0;
        border-radius: 999px;
        overflow: hidden;
        margin-top: 14px;
    }
    .score-bar-fill {
        height: 100%;
        border-radius: 999px;
        background: linear-gradient(90deg, #16a34a 0%, #eab308 50%, #dc2626 100%);
    }

    .verdict-ai {
        background: #fef2f2;
        border: 2px solid #dc2626;
        color: #991b1b;
        padding: 20px 24px;
        border-radius: 16px;
        font-weight: 800;
        font-size: 17.5px !important;
        margin-bottom: 18px;
        box-shadow: 0 8px 20px rgba(220, 38, 38, 0.12);
    }
    .verdict-effect {
        background: #fffbeb;
        border: 2px solid #d97706;
        color: #92400e;
        padding: 20px 24px;
        border-radius: 16px;
        font-weight: 800;
        font-size: 17.5px !important;
        margin-bottom: 18px;
        box-shadow: 0 8px 20px rgba(217, 119, 6, 0.12);
    }
    .verdict-real {
        background: #f0fdf4;
        border: 2px solid #16a34a;
        color: #166534;
        padding: 20px 24px;
        border-radius: 16px;
        font-weight: 800;
        font-size: 17.5px !important;
        margin-bottom: 18px;
        box-shadow: 0 8px 20px rgba(22, 163, 74, 0.12);
    }
    .verdict-error {
        background: #fef2f2;
        border: 2px solid #dc2626;
        color: #7f1d1d;
        padding: 20px 24px;
        border-radius: 16px;
        font-weight: 800;
        font-size: 17.5px !important;
        margin-bottom: 18px;
    }

    .report-card {
        background: #ffffff;
        padding: 26px 28px;
        border-radius: 18px;
        border: 1.5px solid #cbd5e1;
        box-shadow: 0 10px 24px rgba(15, 23, 42, 0.06);
        margin-bottom: 22px;
    }
    .report-card h4 {
        font-size: 19px !important;
        font-weight: 800 !important;
        margin-top: 0 !important;
        color: #172554 !important;
    }
    .report-card p {
        font-size: 17px !important;
        line-height: 1.7 !important;
        color: #1e293b !important;
        margin-bottom: 0 !important;
    }

    [data-testid="stFileUploader"] section {
        border: 2.5px dashed #1d4ed8 !important;
        background: #ffffff !important;
        border-radius: 18px !important;
        padding: 18px !important;
    }
    [data-testid="stFileUploader"] label,
    [data-testid="stFileUploader"] span,
    [data-testid="stFileUploader"] small {
        font-size: 15.5px !important;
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

MODELS_LIST = [
    "gemini-2.5-flash",
    "gemini-3.8-flash",
    "gemini-2.0-flash",
]

FORENSIC_RULES = """
Сіз — заңдық дәлелділік деңгейінде жұмыс істейтін қатаң әрі жан-жақты цифрлық криминалист-сарапшысыз.
Жылдамдықтан гөрі дәлдік пен жан-жақты тексеру ең басты орында. Жаттанды сөздермен жауап бермеңіз.

ЕҢ МАҢЫЗДЫ ЕРЕЖЕ — ЖАРТЫЛАЙ ЖИ ӨҢДЕУДІ (ШАШ, КИІМ, БЕТ, ФОН, МӘТІН) ҚАТЕСІЗ АНЫҚТАУ:
- Егер адамның бейнесінде тек шаш үлгісі/түсі/көлемі, киім/жака/мата, бет ретуші, фон немесе тақтадағы жазу ЖИ арқылы өзгертіліп, қалған бөлігі шынайы күйінде қалса да, бұл ЖИ АРАЛАСУЫ болып саналады! Мұндай жағдайда пайызды ЕШҚАШАН 0%-ке түсірмеңіз.
- Өзгертілген аймақтың көлеміне және ЖИ іздерінің айқындығына қарай пайызды нақты қойыңыз (мысалы, бір элементті өзгерту/монтаж әдетте 15%–65% аралығында, ал толық генерация/deepfake 65%–100% аралығында болуы мүмкін — нақты байқалған дәлелге сүйеніңіз).

ЖАН-ЖАҚТЫ ТЕКСЕРУ ТІЗІМІ (ӘРҚАЙСЫСЫН БӨЛЕК ҚАРАҢЫЗ):
1. **Шаш және шаш жиегі**: талшықтардың бірігуі, шаш пен маңдай/құлақ/мойын/иық шекарасындағы ореол, жасанды жылтыр немесе біркелкі текстура.
2. **Киім, жака және мата**: жаканың пішіні, тігіс сызықтары, матаның табиғи қатпары, түс ауысуы және денемен/фонмен жапсарласу жиегі.
3. **Бет, көз және анатомия**: тері кедір-бұдыры, көз/қабақ/ерін/тіс/құлақ/саусақ симметриясы мен ретушь/синтез іздері.
4. **Жарық, көлеңке және кеңістік**: жарық көзінің бағыты, көлеңкелердің бағыты мен жұмсақтығы, фонмен үйлесімділігі.
5. **Мәтіндер мен жазулар**: тақтадағы, экрандағы, плакаттағы немесе қағаздағы әріптердің тұтастығы, бұрмалануы немесе ауысуы.
6. **Видео**: кадрлар арасындағы қимыл үзілісі, бет/шаш/киім/фонның кадр сайын құбылуы немесе монтаж іздері.
7. **Аудио**: дауыстың синтетикалық/клондалған белгілері, интонация/тыныс алудың табиғилығы, дыбыстың кесілуі/склейкасы, фондық шудың үзілуі.

ЗАҢДЫҚ ДӘЛДІК:
- Құқықтық сұрақтарда қате немесе расталмаған бап нөмірін айтпай, нақты құқықтық қағидаттар мен ресми сараптама/органдар (Adilet, 102, 1414) арқылы тексеру қажеттігін ашық көрсетіңіз.

ПАЙЫЗ ШКАЛАСЫ (0-ден 100-ге дейінгі ЖИ / синтетикалық өзгеріс пайызы):
- 0% - 5%: Ешқандай ЖИ/монтаж/клондау белгісі мүлдем байқалмайтын таза түсірілім/жазба.
- 6% - 50%: Ішінара ЖИ өңдеу немесе монтаж (шаш, киім/жака, бет түзету, такта жазуының өзгеруі, фон/эффект/склейка).
- 51% - 100%: Басым немесе толық ЖИ генерациясы, deepfake, жасанды бейне/сахна немесе синтетикалық/клондалған аудио.

ЖАУАП ФОРМАТЫН ДӘЛ САҚТАҢЫЗ:
SCORE: [0 мен 100 арасындағы сан]
VERDICT: [Қысқа әрі нақты қорытынды]
REASON: [Шаш, киім/жака, бет/анатомия, жарық/көлеңке, мәтін/тақта, видео/аудио бойынша нақты табылған дәлелдер және қажет болса заңдық/сараптамалық ескертпе]
"""


def run_with_progress(task_fn):
  status_box = st.empty()
  prog_bar = st.progress(0)
  steps = [
      (12, "### Терең талдау — 12% (Бастапқы тексеру және дайындық)"),
      (38, "### Терең талдау — 38% (Деталдар, бет, шаш және киім талдануда)"),
      (68, "### Терең талдау — 68% (Жарық, мәтін/монтаж және акустика тексерілуде)"),
  ]
  for pct_val, label_txt in steps[:2]:
    status_box.markdown(label_txt)
    prog_bar.progress(pct_val)
    time.sleep(0.18)

  status_box.markdown(steps[2][1])
  prog_bar.progress(steps[2][0])
  result = task_fn()

  status_box.markdown("### Терең талдау — 100% (Қорытынды тексерілді)")
  prog_bar.progress(100)
  time.sleep(0.15)
  status_box.empty()
  prog_bar.empty()
  return result


def compress_image(pil_img, max_size=(1600, 1600)):
  img_copy = pil_img.copy()
  img_copy.thumbnail(max_size, Image.Resampling.LANCZOS)
  return img_copy


def extract_frames_from_video(video_bytes, max_frames=16):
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
  score = None
  verdict = "Сараптама қорытындысы"
  reason = res_text

  score_match = re.search(
      r"SCORE\s*:\s*([0-9]+(?:\.[0-9]+)?)", res_text, flags=re.IGNORECASE
  )
  if score_match:
    try:
      score = max(0.0, min(100.0, float(score_match.group(1))))
    except Exception:
      score = None

  verdict_match = re.search(
      r"VERDICT\s*:\s*(.+)", res_text, flags=re.IGNORECASE
  )
  if verdict_match:
    verdict = verdict_match.group(1).splitlines()[0].strip()

  reason_match = re.search(
      r"REASON\s*:\s*(.+)", res_text, flags=re.IGNORECASE | re.DOTALL
  )
  if reason_match:
    reason = reason_match.group(1).strip()

  lower_txt = reason.lower()
  ai_markers = [
      "жи",
      "жасанды интеллект",
      "синтетика",
      "deepfake",
      "дипфейк",
      "монтаж",
      "өңделген",
      "өзгертілген",
      "өзгерген",
      "клондау",
      "бұрмаланған",
      "ауыстырылған",
  ]
  no_ai_phrases = [
      "өзгеріс жоқ",
      "өзгертілмеген",
      "жи белгісі жоқ",
      "монтаж жоқ",
      "клондау белгісі жоқ",
  ]

  if score is None:
    if any(m in lower_txt for m in ai_markers) and not any(
        p in lower_txt for p in no_ai_phrases
    ):
      pct_in_text = re.search(r"([1-9][0-9]?|100)\s*%", reason)
      score = float(pct_in_text.group(1)) if pct_in_text else 45.0
    else:
      score = 0.0
  elif score == 0.0 and any(m in lower_txt for m in ai_markers):
    if not any(p in lower_txt for p in no_ai_phrases):
      pct_in_text = re.search(r"([1-9][0-9]?|100)\s*%", reason)
      score = float(pct_in_text.group(1)) if pct_in_text else 35.0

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
      if resp and resp.text:
        return resp.text, None
    except Exception as e:
      last_err = str(e)
      continue

  return None, f"⚠️ API қатесі: {last_err}"


def analyze_visual_media(pil_imgs, media_type="фото"):
  first_prompt = (
      f"{FORENSIC_RULES}\n"
      f"1-КЕЗЕҢ (Алғашқы толық сканерлеу — {media_type}):\n"
      "Шаш, киім/жака, бет/көз/саусақ, жарық/көлеңке, мәтін/тақта және"
      " кадрлардың әрқайсысын жеке тексеріп, барлық ықтимал ЖИ немесе"
      " монтаж белгілерін тізіп шығыңыз."
  )
  first_res, err = run_gemini(first_prompt, pil_imgs=pil_imgs)
  if err:
    return None, "Сараптама орындалмады", err

  second_prompt = (
      f"{FORENSIC_RULES}\n"
      f"2-КЕЗЕҢ (Қайта тексеру және қателікке жол бермеу — {media_type}):\n"
      "1-кезеңдегі талдауды өз бетінше қайта тексеріңіз. Шаш немесе киім"
      " сияқты жеке элемент өзгертіліп, қалғаны шынайы болып тұрса да,"
      " сол өзгерісті есепке алып, пайызды (0–100) және негіздемені"
      " нақтылаңыз.\n\n"
      f"1-КЕЗЕҢ НӘТИЖЕСІ:\n{first_res}"
  )
  final_res, err2 = run_gemini(second_prompt, pil_imgs=pil_imgs)
  if err2:
    return parse_score_verdict_reason(first_res)
  return parse_score_verdict_reason(final_res)


def analyze_audio_file(uploaded_audio):
  tmp_path = None
  uploaded_remote = None
  try:
    suffix = os.path.splitext(uploaded_audio.name)[1] or ".wav"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
      tmp.write(uploaded_audio.getvalue())
      tmp_path = tmp.name

    uploaded_remote = genai.upload_file(path=tmp_path)
    audio_prompt = (
        f"{FORENSIC_RULES}\n"
        "Материал түрі: АУДИО (терең акустикалық және клондау сараптамасы).\n"
        "Дауыстың табиғилығын, ЖИ синтез/клондау белгілерін, сөз/фраза"
        " арасындағы склейка немесе монтаж іздерін, тыныс алу мен фондық"
        " шуды өте мұқият әрі қателіксіз талдаңыз."
    )
    res_text, err = run_gemini(audio_prompt, file_part=uploaded_remote)
    if err:
      return None, "Сараптама орындалмады", err
    return parse_score_verdict_reason(res_text)
  except Exception as e:
    return None, "Сараптама орындалмады", f"Аудио сараптау қатесі: {e}"
  finally:
    if tmp_path and os.path.exists(tmp_path):
      os.unlink(tmp_path)
    if uploaded_remote is not None:
      try:
        genai.delete_file(uploaded_remote.name)
      except Exception:
        pass


def render_followup_qa(
    section_key,
    pct,
    verdict,
    reason,
    pil_imgs=None,
    audio_bytes=None,
    audio_name="audio.wav",
):
  st.markdown("### 🔁 Осы сараптама бойынша сұрақ қою (техникалық және заңдық)")
  history_key = f"followup_qa_{section_key}"
  if history_key not in st.session_state:
    st.session_state[history_key] = []

  for item in st.session_state[history_key]:
    with st.chat_message(item["role"]):
      st.markdown(item["content"])

  q_text = st.text_input(
      "Кез келген сұрағыңызды жазыңыз (шаш/киім/бет/мәтін деталдары, ЖИ"
      " пайызы, дауыс клондау немесе заңдық мәселе):",
      key=f"followup_input_{section_key}",
  )
  if st.button("Сұрақты жіберу", key=f"followup_btn_{section_key}"):
    if q_text.strip():
      clean_q = q_text.strip()
      st.session_state[history_key].append({"role": "user", "content": clean_q})
      hist_block = "\n".join(
          f"{m['role']}: {m['content']}"
          for m in st.session_state[history_key][-6:]
      )

      def _answer_followup():
        tmp_audio_path = None
        remote_audio = None
        try:
          extra_file = None
          if audio_bytes is not None and not pil_imgs:
            ext = os.path.splitext(audio_name)[1] or ".wav"
            with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tf:
              tf.write(audio_bytes)
              tmp_audio_path = tf.name
            remote_audio = genai.upload_file(path=tmp_audio_path)
            extra_file = remote_audio

          followup_prompt = (
              f"{FORENSIC_RULES}\n"
              "Қолданушы осы нақты сараптамаға қатысты терең сұрақ қойып"
              " отыр. Жаттанды жауап бермей, дәл сұрақтың мәніне жауап"
              " беріңіз.\n"
              "Алдыңғы сараптама деректері:\n"
              f"- Пайыз: {pct if pct is not None else 'Белгісіз'}%\n"
              f"- Қорытынды: {verdict}\n"
              f"- Негіздеме: {reason}\n"
              f"Сұрақ-жауап тарихы:\n{hist_block}\n\n"
              f"Қазіргі сұрақ: {clean_q}"
          )
          ans, err = run_gemini(
              followup_prompt, pil_imgs=pil_imgs, file_part=extra_file
          )
          return ans if not err else err
        finally:
          if tmp_audio_path and os.path.exists(tmp_audio_path):
            os.unlink(tmp_audio_path)
          if remote_audio is not None:
            try:
              genai.delete_file(remote_audio.name)
            except Exception:
              pass

      reply = run_with_progress(_answer_followup)
      st.session_state[history_key].append(
          {"role": "assistant", "content": reply}
      )
      st.rerun()
    else:
      st.warning("Алдымен сұрағыңызды жазыңыз.")


def render_forensic_result(
    pct,
    verdict,
    reason,
    section_key="default",
    pil_imgs=None,
    audio_bytes=None,
    audio_name="audio.wav",
):
  if pct is None:
    st.markdown(
        f'<div class="verdict-error">❌ {verdict}</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        f"""
        <div class="report-card">
            <h4>🔍 Техникалық мәлімет:</h4>
            <p>{reason}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    return

  st.markdown(
      f"""
        <div class="score-hero">
            <div class="score-label">ЖИ / Синтетикалық өзгеріс көрсеткіші</div>
            <div class="score-number">{pct:.0f}%</div>
            <div class="score-bar-wrap">
                <div class="score-bar-fill" style="width: {pct:.0f}%;"></div>
            </div>
        </div>
        """,
      unsafe_allow_html=True,
  )

  if pct > 50.0:
    st.markdown(
        f'<div class="verdict-ai">⚠️ ҚОРЫТЫНДЫ: {verdict} (ЖИ / Монтаж:'
        f' {pct:.0f}%)</div>',
        unsafe_allow_html=True,
    )
  elif pct > 5.0:
    st.markdown(
        f'<div class="verdict-effect">⚡ ҚОРЫТЫНДЫ: {verdict} (Өңдеу / Эффект'
        f' / Өзгеріс: {pct:.0f}%)</div>',
        unsafe_allow_html=True,
    )
  else:
    st.markdown(
        f'<div class="verdict-real">✅ ҚОРЫТЫНДЫ: {verdict} (ЖИ: {pct:.0f}% |'
        f' Шынайылық: {100 - pct:.0f}%)</div>',
        unsafe_allow_html=True,
    )

  st.markdown(
      f"""
        <div class="report-card">
            <h4>🔍 Сараптамалық негіздеме:</h4>
            <p>{reason}</p>
        </div>
        """,
      unsafe_allow_html=True,
  )

  render_followup_qa(
      section_key,
      pct,
      verdict,
      reason,
      pil_imgs=pil_imgs,
      audio_bytes=audio_bytes,
      audio_name=audio_name,
  )


st.markdown(
    """
<div class="header-banner">
    <div class="header-badge">⚖️ ЦИФРЛЫҚ КРИМИНАЛИСТИКА ЖӘНЕ ЖАЛҒАН КОНТЕНТТЕН ҚОРҒАУ</div>
    <h1 class="header-title">🛡️ CyberQalqan</h1>
    <p class="header-subtitle">Кез келген фото, видео және аудио материалдарды нақты сараптау порталы</p>
</div>
""",
    unsafe_allow_html=True,
)

tab1, tab2, tab3, tab4 = st.tabs([
    "🖼️ Фото тексеру",
    "🎥 Видео сараптау",
    "🎙️ Аудио тексеру",
    "💬 Сарапшы сұрақ-жауап",
])

with tab1:
  st.markdown("## 🖼️ Фотосуретті тексеру")
  uploaded_photo = st.file_uploader(
      "Файлдарды осында сүйреп әкеліп тастаңыз",
      type=["jpg", "jpeg", "png", "webp", "bmp"],
      key="photo_upload",
  )
  if uploaded_photo:
    pil_img = Image.open(uploaded_photo)
    st.image(pil_img, caption="Жүктелген фотосурет", width=380)
    if st.button("Фотоны сараптау", key="photo_btn"):
      pct, verdict, reason = run_with_progress(
          lambda: analyze_visual_media([pil_img], media_type="фотосурет")
      )
      st.session_state["photo_result"] = (pct, verdict, reason)
      st.session_state["photo_imgs"] = [pil_img]
      st.session_state.pop("followup_qa_photo", None)

  if "photo_result" in st.session_state:
    render_forensic_result(
        *st.session_state["photo_result"],
        section_key="photo",
        pil_imgs=st.session_state.get("photo_imgs"),
    )

with tab2:
  st.markdown("## 🎥 Видео сараптау")
  uploaded_video = st.file_uploader(
      "Файлдарды осында сүйреп әкеліп тастаңыз",
      type=["mp4", "mov", "avi", "mkv", "webm"],
      key="video_upload",
  )
  if uploaded_video:
    st.video(uploaded_video)
    if st.button("Видеоны сараптау", key="video_btn"):
      frames_holder = []

      def _proc_video():
        frames = extract_frames_from_video(
            uploaded_video.getvalue(), max_frames=16
        )
        frames_holder.extend(frames)
        if not frames:
          return None
        return analyze_visual_media(frames, media_type="видео кадрлары")

      res = run_with_progress(_proc_video)
      if res:
        st.session_state["video_result"] = res
        st.session_state["video_imgs"] = frames_holder
        st.session_state.pop("followup_qa_video", None)
      else:
        st.error("Видеодан кадрларды оқу мүмкін болмады.")

  if "video_result" in st.session_state:
    render_forensic_result(
        *st.session_state["video_result"],
        section_key="video",
        pil_imgs=st.session_state.get("video_imgs"),
    )

with tab3:
  st.markdown("## 🎙️ Аудио сараптау")
  uploaded_audio = st.file_uploader(
      "Файлдарды осында сүйреп әкеліп тастаңыз",
      type=["mp3", "wav", "m4a", "ogg", "aac"],
      key="audio_upload",
  )
  if uploaded_audio:
    st.audio(uploaded_audio)
    if st.button("Аудионы сараптау", key="audio_btn"):
      raw_audio = uploaded_audio.getvalue()
      audio_fname = uploaded_audio.name
      pct, verdict, reason = run_with_progress(
          lambda: analyze_audio_file(uploaded_audio)
      )
      st.session_state["audio_result"] = (pct, verdict, reason)
      st.session_state["audio_bytes"] = raw_audio
      st.session_state["audio_name"] = audio_fname
      st.session_state.pop("followup_qa_audio", None)

  if "audio_result" in st.session_state:
    render_forensic_result(
        *st.session_state["audio_result"],
        section_key="audio",
        pil_imgs=None,
        audio_bytes=st.session_state.get("audio_bytes"),
        audio_name=st.session_state.get("audio_name", "audio.wav"),
    )

with tab4:
  st.markdown("## 💬 Сарапшы консультациясы")
  if "consult_history" not in st.session_state:
    st.session_state["consult_history"] = [{
        "role": "assistant",
        "content": (
            "Сәлеметсіз бе! Фото, видео, аудиодағы ЖИ/монтаж немесе дауыс"
            " клондау белгілері, сондай-ақ цифрлық контент пен құқықтық"
            " мәселелер бойынша кез келген сұрағыңызды қойыңыз."
        ),
    }]

  for m in st.session_state["consult_history"]:
    with st.chat_message(m["role"]):
      st.markdown(m["content"])

  if q := st.chat_input("Сұрағыңызды жазыңыз...", key="consult_input"):
    st.session_state["consult_history"].append({"role": "user", "content": q})
    with st.chat_message("user"):
      st.markdown(q)

    with st.chat_message("assistant"):
      hist_txt = "\n".join(
          f"{item['role']}: {item['content']}"
          for item in st.session_state["consult_history"][-6:]
      )
      ans, err = run_with_progress(
          lambda: run_gemini(
              f"{FORENSIC_RULES}\nДиалог тарихы:\n{hist_txt}\nСұрақ: {q}"
          )
      )
      out = ans if not err else err
      st.markdown(out)
      st.session_state["consult_history"].append(
          {"role": "assistant", "content": out}
      )
