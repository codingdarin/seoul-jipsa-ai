"""
LangGraph 워크플로우 (Multi-Agent Orchestration)

4개 에이전트를 순차적으로 실행하고 결과를 통합하는 오케스트레이터
"""

from typing import Dict, Any, TypedDict, Annotated
from langgraph.graph import StateGraph, END
import operator


# 상태 정의: 각 에이전트가 공유하는 데이터
class AgentState(TypedDict):
    """워크플로우 상태"""
    # 입력 데이터
    address: str
    deposit: int
    monthly_rent: int
    contract_type: str
    area: float
    property_type: str
    special_terms: list
    penalty_clause: str
    contract_period: int
    workplace: str
    
    # 각 에이전트 결과
    contract_analysis: Dict[str, Any]
    price_analysis: Dict[str, Any]
    location_analysis: Dict[str, Any]
    
    # 최종 결과
    total_score: int
    final_recommendation: str
    warnings: Annotated[list, operator.add]  # 누적되는 경고 메시지


class JipsaWorkflow:
    """
    서울 집사 AI의 멀티에이전트 워크플로우
    
    실행 순서:
    1. 계약 조건 분석 에이전트
    2. 시세 비교 에이전트  
    3. 입지 분석 에이전트
    4. 종합 조언 생성
    """
    
    def __init__(
        self,
        contract_agent,
        price_agent,
        location_agent,
        openai_api_key: str
    ):
        """
        Args:
            contract_agent: ContractAgent 인스턴스
            price_agent: PriceAgent 인스턴스
            location_agent: LocationAgent 인스턴스
            openai_api_key: OpenAI API 키 (종합 조언용)
        """
        self.contract_agent = contract_agent
        self.price_agent = price_agent
        self.location_agent = location_agent
        self.openai_api_key = openai_api_key
        
        # LangGraph 워크플로우 구축
        self.workflow = self._build_workflow()
        self.app = self.workflow.compile()
    
    def _build_workflow(self) -> StateGraph:
        """LangGraph 워크플로우 정의"""
        
        workflow = StateGraph(AgentState)
        
        # 노드 추가: 각 에이전트를 노드로 등록
        workflow.add_node("analyze_contract", self._run_contract_agent)
        workflow.add_node("analyze_price", self._run_price_agent)
        workflow.add_node("analyze_location", self._run_location_agent)
        workflow.add_node("generate_final_advice", self._generate_final_advice)
        
        # 엣지 정의: 실행 순서 설정
        workflow.set_entry_point("analyze_contract")
        workflow.add_edge("analyze_contract", "analyze_price")
        workflow.add_edge("analyze_price", "analyze_location")
        workflow.add_edge("analyze_location", "generate_final_advice")
        workflow.add_edge("generate_final_advice", END)
        
        return workflow
    
    def _run_contract_agent(self, state: AgentState) -> AgentState:
        """1단계: 계약 조건 분석"""
        print("🤖 [1/4] 계약 조건 분석 중...")
        
        contract_info = {
            "deposit": state["deposit"],
            "monthly_rent": state["monthly_rent"],
            "contract_type": state["contract_type"],
            "special_terms": state.get("special_terms", []),
            "penalty_clause": state.get("penalty_clause", ""),
            "contract_period": state.get("contract_period", 24)
        }
        
        result = self.contract_agent.analyze_contract(contract_info)
        
        state["contract_analysis"] = result
        state["warnings"] = result.get("warnings", [])
        
        return state
    
    def _run_price_agent(self, state: AgentState) -> AgentState:
        """2단계: 시세 비교 분석"""
        print("🤖 [2/4] 시세 비교 분석 중...")
        
        result = self.price_agent.analyze_price(
            address=state["address"],
            property_type=state.get("property_type", "오피스텔"),
            area=state.get("area", 20.0),
            deposit=state["deposit"],
            monthly_rent=state["monthly_rent"],
            contract_type=state["contract_type"]
        )
        
        state["price_analysis"] = result
        
        # 시세 관련 경고 추가
        if abs(result["price_diff_pct"]) > 15:
            if result["price_diff_pct"] > 0:
                state["warnings"].append(
                    f"⚠️ 시세보다 {result['price_diff_pct']:.1f}% 높습니다."
                )
            else:
                state["warnings"].append(
                    f"⚠️ 시세보다 {abs(result['price_diff_pct']):.1f}% 낮습니다. 사유 확인 필요."
                )
        
        return state
    
    def _run_location_agent(self, state: AgentState) -> AgentState:
        """3단계: 입지 분석"""
        print("🤖 [3/4] 입지 분석 중...")
        
        result = self.location_agent.analyze_location(
            address=state["address"],
            workplace=state.get("workplace"),
            radius=500
        )
        
        state["location_analysis"] = result
        
        # 입지 관련 경고 추가
        if result["score"] < 15:
            state["warnings"].append(
                "⚠️ 입지가 다소 불편할 수 있습니다."
            )
        
        return state
    
    def _generate_final_advice(self, state: AgentState) -> AgentState:
        """4단계: 종합 조언 생성"""
        print("🤖 [4/4] 종합 조언 생성 중...")
        
        # 총점 계산 (100점 만점)
        contract_score = state["contract_analysis"]["score"]  # 30점
        price_score = state["price_analysis"]["score"]        # 40점
        location_score = state["location_analysis"]["score"]  # 30점
        
        total_score = contract_score + price_score + location_score
        
        # 최종 추천 생성
        recommendation = self._create_recommendation(
            total_score,
            state["contract_analysis"],
            state["price_analysis"],
            state["location_analysis"],
            state["warnings"]
        )
        
        state["total_score"] = total_score
        state["final_recommendation"] = recommendation
        
        return state
    
    def _create_recommendation(
        self,
        total_score: int,
        contract_result: Dict,
        price_result: Dict,
        location_result: Dict,
        warnings: list
    ) -> str:
        """
        종합 점수와 각 에이전트 결과를 바탕으로 최종 추천 생성
        
        점수 구간별 추천:
        - 80점 이상: 강력 추천
        - 60-79점: 추천 (단, 개선 사항 제시)
        - 40-59점: 조건부 추천 (협상 필요)
        - 40점 미만: 재검토 권장
        """
        
        recommendation = f"""
╔══════════════════════════════════════════════════════╗
║          🏠 서울 집사 AI 종합 분석 결과               ║
╚══════════════════════════════════════════════════════╝

📊 **종합 점수**: {total_score}/100점

• 계약 조건: {contract_result['score']}/30점
• 가격 적정성: {price_result['score']}/40점
• 입지: {location_result['score']}/30점

"""
        
        # 경고 사항
        if warnings:
            recommendation += "⚠️ **주의 사항**:\n"
            for warning in warnings:
                recommendation += f"  {warning}\n"
            recommendation += "\n"
        
        # 점수별 최종 의견
        if total_score >= 80:
            recommendation += """
✅ **AI 최종 의견**: 
   매우 좋은 조건입니다! 계약을 추천합니다.
   단, 계약서에 서명하기 전 반드시 등기부등본을 확인하세요.
"""
        elif total_score >= 60:
            recommendation += """
✅ **AI 최종 의견**: 
   전반적으로 괜찮은 조건입니다.
"""
            if contract_result['score'] < 20:
                recommendation += "   계약 조항 일부를 협상하면 더 좋겠습니다.\n"
            if price_result['score'] < 30:
                recommendation += "   가격 협상을 시도해보세요.\n"
            if location_result['score'] < 20:
                recommendation += "   입지가 다소 아쉬우니 실제 방문해보시기 바랍니다.\n"
            
            recommendation += "\n   위 사항들을 개선할 수 있다면 계약을 추천합니다."
        
        elif total_score >= 40:
            recommendation += """
⚠️ **AI 최종 의견**: 
   조건부 추천입니다. 다음 사항들을 반드시 개선한 후 계약하세요:
"""
            if contract_result['score'] < 15:
                recommendation += "   1. 불리한 계약 조항 삭제 또는 수정\n"
            if price_result['score'] < 25:
                recommendation += "   2. 보증금/월세 협상 (시세 대비 과도함)\n"
            if location_result['score'] < 15:
                recommendation += "   3. 입지의 불편함 감수 가능 여부 재검토\n"
        
        else:
            recommendation += """
🚨 **AI 최종 의견**: 
   현재 조건으로는 계약을 권장하지 않습니다.
   다른 매물을 찾아보시거나, 대폭적인 조건 개선이 필요합니다.
   
   특히 점수가 낮은 항목을 중점적으로 검토하세요.
   필요시 부동산 전문가나 법률 상담을 받으시기 바랍니다.
"""
        
        recommendation += """
---
💡 이 분석은 AI 기반 참고 자료이며, 최종 결정은 본인의 판단과 책임 하에 이루어져야 합니다.
   중요한 계약이므로 전문가 상담을 병행하시기 바랍니다.
"""
        
        return recommendation.strip()
    
    def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        워크플로우 실행
        
        Args:
            input_data: 사용자 입력 데이터
            
        Returns:
            최종 분석 결과
        """
        # 초기 상태 설정
        initial_state = {
            "address": input_data.get("address", ""),
            "deposit": input_data.get("deposit", 0),
            "monthly_rent": input_data.get("monthly_rent", 0),
            "contract_type": input_data.get("contract_type", "전세"),
            "area": input_data.get("area", 20.0),
            "property_type": input_data.get("property_type", "오피스텔"),
            "special_terms": input_data.get("special_terms", []),
            "penalty_clause": input_data.get("penalty_clause", ""),
            "contract_period": input_data.get("contract_period", 24),
            "workplace": input_data.get("workplace", ""),
            "warnings": []
        }
        
        # 워크플로우 실행
        print("\n" + "="*60)
        print("🚀 서울 집사 AI 분석 시작")
        print("="*60 + "\n")
        
        final_state = self.app.invoke(initial_state)
        
        print("\n" + "="*60)
        print("✅ 분석 완료!")
        print("="*60 + "\n")
        
        # 결과 정리
        return {
            "total_score": final_state["total_score"],
            "contract_score": final_state["contract_analysis"]["score"],
            "price_score": final_state["price_analysis"]["score"],
            "location_score": final_state["location_analysis"]["score"],
            "warnings": final_state["warnings"],
            "recommendation": final_state["final_recommendation"],
            "contract_analysis": final_state["contract_analysis"],
            "price_analysis": final_state["price_analysis"],
            "location_analysis": final_state["location_analysis"]
        }


# 사용 예시 (테스트용)
if __name__ == "__main__":
    import os
    import sys
    from dotenv import load_dotenv
    
    # 상위 디렉토리의 agents 모듈 임포트를 위한 경로 추가
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    
    from agents.contract_agent import ContractAgent
    from agents.price_agent import PriceAgent
    from agents.location_agent import LocationAgent
    
    load_dotenv()
    
    # 에이전트 초기화
    contract_agent = ContractAgent(
        api_key=os.getenv("OPENAI_API_KEY", "test-key")
    )
    price_agent = PriceAgent(
        api_key=os.getenv("MOLIT_API_KEY", "test-key")
    )
    location_agent = LocationAgent(
        kakao_api_key=os.getenv("KAKAO_API_KEY", "test-key")
    )
    
    # 워크플로우 생성
    workflow = JipsaWorkflow(
        contract_agent=contract_agent,
        price_agent=price_agent,
        location_agent=location_agent,
        openai_api_key=os.getenv("OPENAI_API_KEY", "test-key")
    )
    
    # 테스트 데이터
    test_input = {
        "address": "서울시 강남구 역삼동 826-12",
        "deposit": 300000000,  # 3억
        "monthly_rent": 0,
        "contract_type": "전세",
        "area": 20.0,
        "property_type": "오피스텔",
        "special_terms": [
            "조기 퇴실 시 보증금의 10% 위약금",
            "반려동물 사육 금지"
        ],
        "penalty_clause": "임차인이 계약기간 중 계약을 해지할 경우 보증금의 10%를 위약금으로 지급",
        "contract_period": 24,
        "workplace": "서울시 종로구 세종대로 110"
    }
    
    # 실행
    result = workflow.run(test_input)
    
    # 결과 출력
    print(result["recommendation"])
