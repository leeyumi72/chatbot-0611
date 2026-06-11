import streamlit as st
from openai import OpenAI, AuthenticationError, RateLimitError

st.set_page_config(page_title="AI 챗봇", page_icon="💬")
st.title("💬 AI 챗봇")

# --- 사이드바 설정 ---
with st.sidebar:
    st.header("⚙️ 설정")

    # API 키: secrets.toml 우선, 없으면 입력창
    try:
        openai_api_key = st.secrets["openai"]["api_key"]
        st.success("API 키가 설정되어 있습니다.", icon="✅")
    except Exception:
        openai_api_key = st.text_input("OpenAI API Key", type="password",
                                       help="https://platform.openai.com/account/api-keys")

    # 모델 선택
    model = st.selectbox(
        "모델",
        ["gpt-4o-mini", "gpt-4o", "gpt-3.5-turbo"],
        index=0,
    )

    # 시스템 프롬프트
    system_prompt = st.text_area(
        "시스템 프롬프트",
        value="당신은 친절하고 유능한 AI 어시스턴트입니다. 한국어로 답변해주세요.",
        height=100,
    )

    # 대화 기록 제한
    max_history = st.slider("최근 대화 유지 개수", min_value=4, max_value=40, value=20, step=2)

    st.divider()

    # 대화 초기화
    if st.button("🗑️ 대화 초기화", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    # 메시지 수 표시
    msg_count = len(st.session_state.get("messages", []))
    st.caption(f"현재 대화: {msg_count}개 메시지")

# --- 메인 채팅 영역 ---
if not openai_api_key:
    st.info("왼쪽 사이드바에 OpenAI API 키를 입력해주세요.", icon="🗝️")
    st.stop()

client = OpenAI(api_key=openai_api_key)

if "messages" not in st.session_state:
    st.session_state.messages = []

# 기존 메시지 출력
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 사용자 입력
if prompt := st.chat_input("메시지를 입력하세요..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 최근 N개 메시지만 API에 전달
    recent = st.session_state.messages[-max_history:]
    api_messages = [{"role": "system", "content": system_prompt}] + [
        {"role": m["role"], "content": m["content"]} for m in recent
    ]

    try:
        stream = client.chat.completions.create(
            model=model,
            messages=api_messages,
            stream=True,
        )
        with st.chat_message("assistant"):
            response = st.write_stream(stream)
        st.session_state.messages.append({"role": "assistant", "content": response})

    except AuthenticationError:
        st.error("API 키가 올바르지 않습니다. 키를 확인해주세요.", icon="🔑")
    except RateLimitError:
        st.error("API 사용 한도를 초과했습니다. 잠시 후 다시 시도해주세요.", icon="⏳")
    except Exception as e:
        st.error(f"오류가 발생했습니다: {e}", icon="🚨")
