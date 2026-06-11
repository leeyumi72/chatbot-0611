# 💬 AI 챗봇

OpenAI GPT 모델을 활용한 Streamlit 챗봇 앱입니다.

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://chatbot-template.streamlit.app/)

## 주요 기능

- **모델 선택**: gpt-4o-mini / gpt-4o / gpt-3.5-turbo 중 선택 가능
- **시스템 프롬프트**: 챗봇 역할·성격을 자유롭게 설정
- **대화 초기화**: 버튼 한 번으로 새 대화 시작
- **API 키 보안**: `secrets.toml`에 저장하거나 앱에서 직접 입력
- **에러 처리**: 인증 오류, 한도 초과 등 사용자 친화적 안내
- **대화 기록 제한**: 최근 N개 메시지만 유지해 토큰 비용 절감
- **한국어 UI**: 사이드바에 모든 설정 통합

## 실행 방법

1. 패키지 설치

   ```bash
   pip install -r requirements.txt
   ```

2. (선택) API 키를 파일에 저장

   `.streamlit/secrets.toml` 파일을 만들고 아래 내용을 입력하세요.

   ```toml
   [openai]
   api_key = "sk-..."
   ```

3. 앱 실행

   ```bash
   streamlit run streamlit_app.py
   ```

   secrets.toml이 없으면 앱 사이드바에서 API 키를 직접 입력할 수 있습니다.
