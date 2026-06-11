# ✦ 디자인회사 고객상담 챗봇

시각디자인 전문 스튜디오 **디자인회사**의 AI 고객상담 챗봇입니다.
OpenAI GPT 모델과 Streamlit을 기반으로 제작되었습니다.

## 주요 기능

- **상담 카테고리 선택** — 브랜딩, 편집, 패키지, 포스터 등 분야별 진입
- **빠른 질문 버튼** — 자주 묻는 6가지 질문 원클릭 전송
- **환영 메시지** — 첫 접속 시 안내 카드 자동 표시
- **대화 내용 저장** — 상담 내용을 `.txt` 파일로 다운로드
- **사이드바 회사 정보** — 서비스 목록, 연락처, 영업시간, SNS
- **커스텀 UI** — 다크 사이드바, 브랜드 컬러, Noto Sans KR 폰트
- **모델 선택** — gpt-4o-mini / gpt-4o (관리자 설정)
- **에러 처리** — 인증 오류, 한도 초과 등 사용자 친화적 안내

## 파일 구조

```
├── streamlit_app.py       # 메인 앱
├── config.py              # 회사 정보, 서비스, 시스템 프롬프트
├── requirements.txt       # 패키지 목록
└── .streamlit/
    └── secrets.toml       # API 키 (git 제외)
```

## 실행 방법

1. 패키지 설치

   ```bash
   pip install -r requirements.txt
   ```

2. API 키 설정 (선택)

   `.streamlit/secrets.toml` 파일을 만들면 앱 실행 시 자동으로 키가 로드됩니다.

   ```toml
   [openai]
   api_key = "sk-..."
   ```

   파일이 없으면 앱 사이드바에서 직접 입력할 수 있습니다.

3. 앱 실행

   ```bash
   streamlit run streamlit_app.py
   ```

## 회사 정보 수정

`config.py`에서 회사명, 서비스, 연락처, 시스템 프롬프트 등을 수정할 수 있습니다.
