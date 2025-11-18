"""
서울 집사 AI - FastAPI 서버 메인 엔트리포인트

MVP 단계에서는 기본 API 엔드포인트만 구현
본선에서 프론트엔드 연동 및 WebSocket 추가 예정
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional
import os
from dotenv import load_dotenv

# 환경변수 로드
load_dotenv()

# FastAPI 앱 생성
app = FastAPI(
    title="서울 집사 AI API",
    description="서울 청년 및 1인 가구를 위한 AI 주거 계약 길잡이",
    version="0.1.0 (MVP)"
)

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 프로덕션에서는 특정 도메인만 허용
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic 모델 정의
class AnalysisRequest(BaseModel):
    """주거 분석 요청 모델"""
    address: str = Field(..., description="물건 주소")
    deposit: int = Field(..., description="보증금 (원)", ge=0)
    monthly_rent: int = Field(0, description="월세 (원)", ge=0)
    contract_type: str = Field("전세", description="계약 유형 (전세/월세)")
    area: float = Field(..., description="전용면적 (평)", gt=0)
    property_type: str = Field("오피스텔", description="물건 유형")
    special_terms: List[str] = Field(default=[], description="특약사항 리스트")
    penalty_clause: Optional[str] = Field(None, description="위약금 조항")
    contract_period: int = Field(24, description="계약 기간 (개월)")
    workplace: Optional[str] = Field(None, description="직장 주소 (선택)")

    class Config:
        schema_extra = {
            "example": {
                "address": "서울시 강남구 역삼동 826-12",
                "deposit": 300000000,
                "monthly_rent": 0,
                "contract_type": "전세",
                "area": 20.0,
                "property_type": "오피스텔",
                "special_terms": [
                    "조기 퇴실 시 보증금의 10% 위약금",
                    "반려동물 사육 금지"
                ],
                "penalty_clause": "계약 해지 시 보증금의 10% 위약금",
                "contract_period": 24,
                "workplace": "서울시 종로구 세종대로 110"
            }
        }


class AnalysisResponse(BaseModel):
    """분석 결과 응답 모델"""
    total_score: int
    contract_score: int
    price_score: int
    location_score: int
    warnings: List[str]
    recommendation: str
    details: dict


# 루트 엔드포인트
@app.get("/")
async def root():
    """API 상태 확인"""
    return {
        "service": "서울 집사 AI",
        "version": "0.1.0 (MVP)",
        "status": "running",
        "description": "서울 청년 주거 계약 AI 분석 서비스",
        "endpoints": {
            "POST /analyze": "주거 조건 종합 분석",
            "GET /health": "서버 상태 확인",
            "GET /docs": "API 문서 (Swagger UI)"
        }
    }


# 건강 체크 엔드포인트
@app.get("/health")
async def health_check():
    """서버 건강 상태 확인"""
    return {
        "status": "healthy",
        "api_keys_configured": {
            "openai": bool(os.getenv("OPENAI_API_KEY")),
            "molit": bool(os.getenv("MOLIT_API_KEY")),
            "kakao": bool(os.getenv("KAKAO_API_KEY"))
        }
    }


# 주거 분석 엔드포인트
@app.post("/analyze", response_model=AnalysisResponse)
async def analyze_housing(request: AnalysisRequest):
    """
    주거 조건 종합 분석
    
    4개 AI 에이전트를 활용하여:
    1. 계약 조건 분석
    2. 시세 비교
    3. 입지 평가
    4. 종합 조언 생성
    """
    try:
        # 예선 MVP 단계에서는 간단한 모의 응답 반환
        # 본선에서 실제 LangGraph 워크플로우 연동 예정
        
        # TODO: 실제 에이전트 실행
        # from agents.contract_agent import ContractAgent
        # from agents.price_agent import PriceAgent
        # from agents.location_agent import LocationAgent
        # from graph.workflow import JipsaWorkflow
        
        # workflow = JipsaWorkflow(...)
        # result = workflow.run(request.dict())
        
        # 모의 응답 (시연용)
        mock_response = {
            "total_score": 68,
            "contract_score": 18,
            "price_score": 32,
            "location_score": 28,
            "warnings": [
                "⚠️ 위약금 조항이 과도합니다. 일반적으로 1개월 월세 수준입니다.",
                "⚠️ 시세보다 7% 높습니다."
            ],
            "recommendation": f"""
╔══════════════════════════════════════════════════════╗
║          🏠 서울 집사 AI 종합 분석 결과               ║
╚══════════════════════════════════════════════════════╝

📊 **종합 점수**: 68/100점

• 계약 조건: 18/30점
• 가격 적정성: 32/40점
• 입지: 28/30점

⚠️ **주의 사항**:
  ⚠️ 위약금 조항이 과도합니다. 일반적으로 1개월 월세 수준입니다.
  ⚠️ 시세보다 7% 높습니다.

✅ **AI 최종 의견**: 
   전반적으로 괜찮은 조건입니다.
   계약 조항 일부를 협상하면 더 좋겠습니다.
   가격 협상을 시도해보세요.

   위 사항들을 개선할 수 있다면 계약을 추천합니다.

---
💡 이 분석은 AI 기반 참고 자료이며, 최종 결정은 본인의 판단과 책임 하에 이루어져야 합니다.
""",
            "details": {
                "address": request.address,
                "contract_type": request.contract_type,
                "deposit": request.deposit
            }
        }
        
        return mock_response
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"분석 중 오류가 발생했습니다: {str(e)}"
        )


# 서버 실행
if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv("PORT", 8000))
    host = os.getenv("HOST", "0.0.0.0")
    debug = os.getenv("DEBUG", "True").lower() == "true"
    
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=debug
    )
