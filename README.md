# 🏠 서울 집사 AI (Seoul Jipsa AI)

> **서울 청년 및 1인 가구를 위한 AI 주거 계약 길잡이**  
> 2025 새싹 해커톤 쓱싹 - 팀 수상한디

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![LangChain](https://img.shields.io/badge/LangChain-0.1+-green.svg)](https://www.langchain.com/)
[![LangGraph](https://img.shields.io/badge/LangGraph-Latest-orange.svg)](https://github.com/langchain-ai/langgraph)

---

## 📋 프로젝트 개요

서울 청년들이 전월세 계약 시 겪는 **정보 비대칭 문제**를 해결하는 AI 멀티에이전트 시스템입니다.

### 핵심 기능
- 🤖 **대화형 계약서 분석**: 위험 조항 자동 탐지
- 💰 **실거래가 기반 시세 비교**: 국토부 공공데이터 활용
- 📍 **입지 종합 분석**: 교통, 편의시설 평가
- 🎯 **AI 종합 조언**: 멀티에이전트 협업을 통한 최종 판단

---

## 🏗️ 시스템 아키텍처


![아키텍처 구조도](./architecture.png)



---

## 🤖 4개 AI 에이전트 시스템

| 에이전트 | 역할 | 주요 기술 |
|---------|------|----------|
| **계약 조건 분석** | 계약서 조항 검토, 위험 요소 탐지 | LangChain + GPT-4o |
| **시세 비교** | 실거래가 기반 가격 적정성 평가 | Vector Store + RAG |
| **입지 분석** | 교통·편의시설 접근성 평가 | 카카오 API + 거리 계산 |
| **종합 조언** | 3개 에이전트 결과 통합 판단 | LangGraph Orchestration |

---

## 🛠️ 기술 스택

### AI/ML Framework
- **LangChain**: 에이전트 구현 및 프롬프트 관리
- **LangGraph**: 멀티에이전트 워크플로우 오케스트레이션
- **OpenAI GPT-4o**: 자연어 이해 및 생성
- **FAISS**: 벡터 저장소 (실거래가 데이터 검색)

### Backend
- **FastAPI**: REST API 서버
- **Python 3.11+**: 메인 개발 언어
- **Pydantic**: 데이터 검증

### Data Sources
- 국토교통부 실거래가 공개시스템 API
- 서울 열린데이터광장
- 카카오 로컬 API
- 서울시 TOPIS

---

## 📁 프로젝트 구조

```
seoul-jipsa-ai/
├── agents/                    # 4개 에이전트 구현
│   ├── __init__.py
│   ├── contract_agent.py      # 계약 조건 분석 에이전트
│   ├── price_agent.py         # 시세 비교 에이전트
│   ├── location_agent.py      # 입지 분석 에이전트
│   └── advisor_agent.py       # 종합 조언 에이전트
│
├── graph/                     # LangGraph 워크플로우
│   ├── __init__.py
│   └── workflow.py            # 에이전트 통합 그래프
│
├── api/                       # 외부 API 연동
│   ├── __init__.py
│   ├── molit_api.py          # 국토부 실거래가 API
│   └── kakao_api.py          # 카카오 로컬 API
│
├── utils/                     # 유틸리티 함수
│   ├── __init__.py
│   └── helpers.py
│
├── data/                      # 데이터 저장
│   └── sample_data.json
│
├── tests/                     # 테스트 코드
│   └── test_agents.py
│
├── docs/                      # 문서
│   ├── architecture.md
│   └── api_guide.md
│
├── main.py                    # FastAPI 서버 엔트리포인트
├── requirements.txt           # 의존성 패키지
├── architecture.png           # 아키텍처 시각화 이미지
├── .env.example              # 환경변수 예시
├── .gitignore
└── README.md
```

---

## 🚀 빠른 시작

### 1. 저장소 클론
```bash
git clone https://github.com/YOUR_USERNAME/seoul-jipsa-ai.git
cd seoul-jipsa-ai
```

### 2. 가상환경 설정
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

### 3. 패키지 설치
```bash
pip install -r requirements.txt
```

### 4. 환경변수 설정
```bash
cp .env.example .env
# .env 파일에 API 키 입력
```

### 5. 서버 실행
```bash
python main.py
```

서버가 `http://localhost:8000` 에서 실행됩니다.

---

## 📊 사용 예시

### API 요청 예시
```python
import requests

# 주거 분석 요청
response = requests.post("http://localhost:8000/analyze", json={
    "address": "서울시 강남구 역삼동",
    "deposit": 300000000,  # 3억
    "rent_type": "전세",
    "area": 20,
    "special_terms": ["조기 퇴실 시 보증금의 10% 위약금"]
})

result = response.json()
print(f"AI 종합 점수: {result['total_score']}/100")
print(f"AI 조언: {result['advice']}")
```

### 응답 예시
```json
{
  "total_score": 68,
  "contract_score": 18,
  "price_score": 32,
  "location_score": 28,
  "warnings": [
    "⚠️ 위약금 조항이 과도합니다. 일반적으로 1개월 월세 수준입니다."
  ],
  "price_analysis": {
    "average_price": 280000000,
    "difference": "+7%",
    "recommendation": "협상 권장"
  },
  "location_analysis": {
    "nearest_station": "역삼역 (도보 8분)",
    "convenience_stores": 15,
    "hospitals": 3
  },
  "advice": "위약금 조항을 협상하고, 보증금을 2억 9천으로 낮춘다면 계약을 추천합니다."
}
```

---

## 🔑 API 키 설정

다음 API 키들이 필요합니다:

1. **OpenAI API Key**
   - https://platform.openai.com/api-keys

2. **국토교통부 실거래가 API**
   - https://www.data.go.kr/

3. **카카오 REST API Key**
   - https://developers.kakao.com/

`.env` 파일에 다음과 같이 설정:
```
OPENAI_API_KEY=your_openai_key
MOLIT_API_KEY=your_molit_key
KAKAO_API_KEY=your_kakao_key
```

---

## 📈 개발 로드맵

### ✅ Phase 1 - 예선 (현재)
- [x] 기획서 작성
- [x] 프로젝트 구조 설계
- [ ] 4개 에이전트 뼈대 구현
- [ ] LangGraph 워크플로우 구축
- [ ] README 및 문서화

### 🚧 Phase 2 - 본선 (12/1-12/2)
- [ ] 공공데이터 API 완전 연동
- [ ] Vector DB 실거래가 데이터 임베딩
- [ ] 프론트엔드 챗봇 UI 구현
- [ ] 카카오맵 시각화
- [ ] 통합 테스트 및 시연 준비

### 🎯 Phase 3 - 확장 (추후)
- [ ] 사용자 인증 시스템
- [ ] 분석 이력 저장 기능
- [ ] 모바일 앱 개발
- [ ] 서울시 공공 플랫폼 연계

---

## 🏆 2025 새싹 해커톤 출품작

**팀명**: 수상한디  
**팀원**: 정서진, 김나연, 변희연, 이유정, 오지수  
**주제**: AI와 함께 만드는 새로운 변화

### 차별화 포인트
1. ✅ **개인정보 보호**: 계약서 업로드 불필요, 대화만으로 분석
2. ✅ **멀티에이전트**: LangGraph 기반 4개 전문 에이전트 협업
3. ✅ **실용성**: 실제 공공데이터 기반 객관적 분석
4. ✅ **사회적 가치**: 청년 주거 안정 및 전세사기 예방

---

## 📝 라이선스

MIT License

---

## 👥 팀 수상한디

문의: [GitHub Issues](https://github.com/YOUR_USERNAME/seoul-jipsa-ai/issues)

**함께 만드는 안전한 청년 주거 🏠**
