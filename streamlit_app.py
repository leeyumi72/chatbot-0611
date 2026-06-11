import base64
import streamlit as st
from openai import OpenAI, AuthenticationError, RateLimitError
from datetime import datetime
from streamlit_js_eval import streamlit_js_eval
import config

st.set_page_config(
    page_title=f"{config.COMPANY_NAME} 고객상담",
    page_icon="✦",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@300;400;500;700&display=swap');

html, body, [class*="css"] { font-family: 'Noto Sans KR', sans-serif !important; }

#MainMenu, footer, header { visibility: hidden; }

.stApp { background-color: #F5F5F5; }

/* 사이드바 다크 테마 */
section[data-testid="stSidebar"] {
    background-color: #111111 !important;
}
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] .stSelectbox span,
section[data-testid="stSidebar"] .stSlider span {
    color: #AAAAAA !important;
}
section[data-testid="stSidebar"] hr {
    border-color: #333333;
}

/* 사이드바 버튼 */
section[data-testid="stSidebar"] .stButton > button {
    background-color: transparent;
    border: 1px solid #333333;
    color: #CCCCCC !important;
    border-radius: 6px;
    font-size: 0.82rem;
}
section[data-testid="stSidebar"] .stButton > button:hover {
    border-color: #FF3366;
    color: #FF3366 !important;
}

/* 빠른 질문 버튼 */
.main .stButton > button {
    background-color: #ffffff;
    border: 1px solid #DDDDDD;
    border-radius: 20px;
    color: #444444;
    font-size: 0.83rem;
    padding: 0.35rem 0.9rem;
    transition: all 0.15s;
    white-space: normal;
    height: auto;
    text-align: left;
}
.main .stButton > button:hover {
    border-color: #FF3366;
    color: #FF3366;
    background-color: #fff5f7;
}

/* 마이크 버튼 */
div[data-testid="stHorizontalBlock"]:has(.mic-marker) button {
    background: #FF3366 !important;
    border: none !important;
    border-radius: 50% !important;
    color: white !important;
    font-size: 1.5rem !important;
    width: 60px !important;
    height: 60px !important;
    padding: 0 !important;
    box-shadow: 0 4px 20px rgba(255,51,102,0.4) !important;
    transition: transform 0.15s, box-shadow 0.15s !important;
}
div[data-testid="stHorizontalBlock"]:has(.mic-marker) button:hover {
    transform: scale(1.08) !important;
    box-shadow: 0 6px 25px rgba(255,51,102,0.55) !important;
}

/* 음성 인식 중 펄스 애니메이션 */
@keyframes pulse {
    0%   { box-shadow: 0 0 0 0 rgba(255,51,102,0.5); }
    70%  { box-shadow: 0 0 0 16px rgba(255,51,102,0); }
    100% { box-shadow: 0 0 0 0 rgba(255,51,102,0); }
}
.mic-listening button {
    animation: pulse 1.2s infinite !important;
}

/* 이미지 첨부 영역 */
.image-preview-box {
    background: #ffffff;
    border: 1.5px dashed #DDDDDD;
    border-radius: 12px;
    padding: 0.8rem 1rem;
    margin-bottom: 0.5rem;
    display: flex;
    align-items: center;
    gap: 0.8rem;
}
[data-testid="stFileUploader"] {
    background: #ffffff;
    border: 1.5px dashed #DDDDDD;
    border-radius: 12px;
    padding: 0.4rem 0.8rem;
}
[data-testid="stFileUploader"] label { font-size: 0.82rem !important; color: #888 !important; }
[data-testid="stFileUploader"] section { padding: 0.3rem 0 !important; }
</style>
""", unsafe_allow_html=True)

# API 키 로드
try:
    openai_api_key = st.secrets["openai"]["api_key"]
except Exception:
    openai_api_key = None

model = "gpt-4o-mini"
max_history = 20

# ── 사이드바 ──────────────────────────────────────────
with st.sidebar:
    st.markdown(f"""
    <div style="padding:1.2rem 0 0.8rem;">
        <div style="font-size:1.3rem;font-weight:700;letter-spacing:-0.5px;">
            ✦ <span style="color:#FF3366;">디자인</span><span style="color:#FFFFFF;">회사</span>
        </div>
        <div style="font-size:0.65rem;letter-spacing:3px;color:#555;text-transform:uppercase;margin-top:4px;">
            design
        </div>
        <div style="font-size:0.65rem;letter-spacing:2px;color:#444;margin-top:3px;">
            {config.COMPANY_SLOGAN}
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.markdown('<p style="color:#FF3366;font-size:0.72rem;font-weight:700;letter-spacing:1.5px;text-transform:uppercase;margin-bottom:6px;">Services</p>', unsafe_allow_html=True)
    for svc in config.SERVICES:
        st.markdown(f'<p style="color:#BBBBBB;font-size:0.83rem;margin:2px 0;">· {svc}</p>', unsafe_allow_html=True)

    st.divider()

    st.markdown('<p style="color:#FF3366;font-size:0.72rem;font-weight:700;letter-spacing:1.5px;text-transform:uppercase;margin-bottom:6px;">Contact</p>', unsafe_allow_html=True)
    st.markdown(f'<p style="color:#BBBBBB;font-size:0.83rem;margin:3px 0;">📧 {config.COMPANY_EMAIL}</p>', unsafe_allow_html=True)
    st.markdown(f'<p style="color:#BBBBBB;font-size:0.83rem;margin:3px 0;">📞 {config.COMPANY_PHONE}</p>', unsafe_allow_html=True)
    st.markdown(f'<p style="color:#BBBBBB;font-size:0.83rem;margin:3px 0;">🕐 {config.COMPANY_HOURS}</p>', unsafe_allow_html=True)

    sns_links = "  ".join([f'<a href="{url}" style="color:#777;font-size:0.78rem;text-decoration:none;">{name}</a>' for name, url in config.COMPANY_SNS.items()])
    st.markdown(f'<p style="margin-top:6px;">{sns_links}</p>', unsafe_allow_html=True)

    st.divider()

    category = st.selectbox("상담 분야 선택", list(config.CATEGORIES.keys()))

    st.divider()

    col1, col2 = st.columns(2)
    with col1:
        if st.button("🗑️ 초기화", use_container_width=True):
            st.session_state.messages = []
            st.session_state.pop("quick_input", None)
            st.session_state.upload_key = st.session_state.get("upload_key", 0) + 1
            st.rerun()
    with col2:
        messages = st.session_state.get("messages", [])
        if messages:
            chat_text = f"[{config.COMPANY_NAME} 상담 내역]\n{datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
            for m in messages:
                role = "고객" if m["role"] == "user" else "상담봇"
                chat_text += f"[{role}]\n{m['content']}\n\n"
            st.download_button(
                "💾 저장",
                data=chat_text,
                file_name=f"상담_{datetime.now().strftime('%Y%m%d_%H%M')}.txt",
                mime="text/plain",
                use_container_width=True,
            )

    if not openai_api_key:
        st.divider()
        openai_api_key = st.text_input("🔑 OpenAI API Key", type="password", placeholder="sk-...")

    with st.expander("⚙️ 관리자"):
        model = st.selectbox("모델", ["gpt-4o-mini", "gpt-4o"])
        max_history = st.slider("대화 유지 개수", 4, 40, 20, 2)

# ── 메인 영역 ─────────────────────────────────────────
if not openai_api_key:
    st.info("왼쪽 사이드바에 OpenAI API 키를 입력하면 상담을 시작할 수 있습니다.", icon="🔑")
    st.stop()

client = OpenAI(api_key=openai_api_key)

if "messages" not in st.session_state:
    st.session_state.messages = []

# 헤더
st.markdown(f"""
<div style="text-align:center;padding:2rem 0 1.8rem;">
    <div style="font-size:2.2rem;font-weight:700;color:#111111;letter-spacing:-1.5px;">
        디자인<span style="color:#FF3366;">회사</span>
    </div>
    <div style="font-size:1rem;font-weight:300;color:#AAAAAA;letter-spacing:4px;text-transform:uppercase;margin-top:2px;">
        design
    </div>
    <div style="font-size:0.7rem;letter-spacing:3px;color:#AAAAAA;text-transform:uppercase;margin-top:8px;">
        {config.COMPANY_SLOGAN}
    </div>
    <div style="margin-top:12px;display:inline-block;background:#FF3366;color:white;font-size:0.72rem;padding:3px 12px;border-radius:20px;letter-spacing:1px;">
        {config.CATEGORIES.get(category, '')}
    </div>
</div>
""", unsafe_allow_html=True)

# 환영 메시지 + 빠른 질문
if not st.session_state.messages:
    st.markdown("""
    <div style="background:linear-gradient(135deg,#1a1a2e 0%,#16213e 100%);border-radius:16px;padding:1.8rem 2rem;margin-bottom:1.5rem;">
        <div style="font-size:1rem;font-weight:500;color:#FF3366;margin-bottom:0.6rem;">
            안녕하세요! 디자인회사 상담봇입니다 ✦
        </div>
        <div style="font-size:0.88rem;color:#BBBBBB;line-height:1.8;">
            브랜딩, 편집, 패키지, 포스터 등 시각디자인 전반에 대해 도움을 드릴 수 있습니다.<br>
            아래 자주 묻는 질문을 클릭하거나, 직접 입력해 상담을 시작해보세요.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<p style="font-size:0.78rem;color:#999999;margin-bottom:6px;">자주 묻는 질문</p>', unsafe_allow_html=True)
    cols = st.columns(2)
    for i, q in enumerate(config.QUICK_QUESTIONS):
        if cols[i % 2].button(q, key=f"quick_{i}"):
            st.session_state["quick_input"] = q
            st.rerun()

# 메시지 출력 (이미지 포함)
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if msg.get("image"):
            st.image(base64.b64decode(msg["image"]), width=280)
        if msg.get("content"):
            st.markdown(msg["content"])

# ── 입력 영역 ──────────────────────────────────────────
st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)

# 이미지 첨부
upload_key = st.session_state.get("upload_key", 0)
uploaded_file = st.file_uploader(
    "📎  이미지 첨부 (PNG · JPG · WEBP)",
    type=["png", "jpg", "jpeg", "webp"],
    label_visibility="visible",
    key=f"uploader_{upload_key}",
)

if uploaded_file:
    col_prev, col_clear = st.columns([5, 1])
    with col_prev:
        st.image(uploaded_file, width=180, caption=uploaded_file.name)
    with col_clear:
        st.markdown("<div style='padding-top:0.6rem'>", unsafe_allow_html=True)
        if st.button("✕", help="이미지 제거"):
            st.session_state.upload_key = upload_key + 1
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

# 마이크 버튼
listening = st.session_state.get("listening", False)
anim_class = "mic-listening" if listening else ""
st.markdown(f'<div class="{anim_class}">', unsafe_allow_html=True)
col_l, col_mic, col_r = st.columns([4, 1, 4])
with col_mic:
    st.markdown('<div class="mic-marker"></div>', unsafe_allow_html=True)
    mic_clicked = st.button("🎙️", help="음성으로 입력 (Chrome/Edge)")
st.markdown('</div>', unsafe_allow_html=True)

if listening:
    st.markdown("<p style='text-align:center;font-size:0.78rem;color:#FF3366;margin:0 0 0.5rem;'>듣고 있습니다... 말씀해주세요.</p>", unsafe_allow_html=True)

if mic_clicked and not listening:
    st.session_state.listening = True
    st.rerun()

if listening:
    stt_result = streamlit_js_eval(
        js_expressions="""
        new Promise((resolve) => {
            const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
            if (!SR) { resolve(null); return; }
            const r = new SR();
            r.lang = 'ko-KR';
            r.interimResults = false;
            r.onresult = (e) => resolve(e.results[0][0].transcript);
            r.onerror = () => resolve(null);
            r.start();
        })
        """,
        key="stt",
    )
    if stt_result is not None:
        st.session_state.listening = False
        if stt_result:
            st.session_state["quick_input"] = stt_result
        st.rerun()

# 채팅 입력 처리
pending = st.session_state.get("quick_input")
if pending:
    del st.session_state["quick_input"]
chat_input_value = st.chat_input("무엇이든 편하게 물어보세요...")
user_input = pending or chat_input_value

if user_input or (uploaded_file and not user_input):
    text = user_input or ""
    image_b64 = None
    mime_type = None

    if uploaded_file:
        image_b64 = base64.b64encode(uploaded_file.read()).decode()
        mime_type = uploaded_file.type
        st.session_state.upload_key = upload_key + 1  # 전송 후 초기화

    # 메시지 저장 및 표시
    new_msg = {"role": "user", "content": text, "image": image_b64, "mime_type": mime_type}
    st.session_state.messages.append(new_msg)
    with st.chat_message("user"):
        if image_b64:
            st.image(base64.b64decode(image_b64), width=280)
        if text:
            st.markdown(text)

    # API 메시지 구성 (이미지 포함 시 vision 형식)
    cat_ctx = f"\n\n[현재 상담 분야: {category}] {config.CATEGORIES.get(category, '')}"
    api_messages = [{"role": "system", "content": config.SYSTEM_PROMPT + cat_ctx}]
    for m in st.session_state.messages[-max_history:]:
        if m.get("image"):
            content = []
            if m["content"]:
                content.append({"type": "text", "text": m["content"]})
            content.append({
                "type": "image_url",
                "image_url": {"url": f"data:{m['mime_type']};base64,{m['image']}"}
            })
            api_messages.append({"role": m["role"], "content": content})
        else:
            api_messages.append({"role": m["role"], "content": m["content"]})

    # 이미지 첨부 시 vision 지원 모델 강제
    use_model = model if not image_b64 else ("gpt-4o" if model == "gpt-4o" else "gpt-4o-mini")

    try:
        stream = client.chat.completions.create(model=use_model, messages=api_messages, stream=True)
        with st.chat_message("assistant"):
            response = st.write_stream(stream)
        st.session_state.messages.append({"role": "assistant", "content": response, "image": None})
    except AuthenticationError:
        st.error("API 키가 올바르지 않습니다. 키를 확인해주세요.", icon="🔑")
    except RateLimitError:
        st.error("API 사용 한도를 초과했습니다. 잠시 후 다시 시도해주세요.", icon="⏳")
    except Exception as e:
        st.error(f"오류가 발생했습니다: {e}", icon="🚨")
