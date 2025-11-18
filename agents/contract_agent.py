"""
계약 조건 분석 에이전트 (Contract Analysis Agent)

역할: 사용자와 대화하며 계약서 주요 조항을 확인하고 위험 요소를 탐지합니다.
"""

from typing import Dict, List, Any
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.schema import HumanMessage, SystemMessage


class ContractAgent:
    """
    계약서 조항을 분석하고 위험 요소를 판단하는 AI 에이전트
    
    주요 기능:
    - 특약사항 위험도 평가
    - 위약금 조항 적정성 검토
    - 임대인/임차인 권리 불균형 탐지
    """
    
    def __init__(self, api_key: str, model: str = "gpt-4o"):
        """
        Args:
            api_key: OpenAI API 키
            model: 사용할 GPT 모델 (기본값: gpt-4o)
        """
        self.llm = ChatOpenAI(
            api_key=api_key,
            model=model,
            temperature=0.3  # 일관된 분석을 위해 낮은 온도 설정
        )
        self.system_prompt = self._build_system_prompt()
    
    def _build_system_prompt(self) -> str:
        """계약 분석 전문가 페르소나를 위한 시스템 프롬프트"""
        return """당신은 20년 경력의 부동산 계약 전문 변호사입니다.
        
청년 임차인의 입장에서 계약서를 검토하고, 불리한 조항이나 위험 요소를 명확히 지적합니다.

주요 검토 항목:
1. 특약사항의 법적 유효성
2. 위약금 조항의 적정성 (일반적으로 월세 1개월분 수준)
3. 임대인의 과도한 권리 설정
4. 전세 사기 위험 신호 (시세 대비 높은 가격, 의심스러운 조건 등)
5. 계약 해지 조건의 공정성

분석 결과는 다음 형식으로 제공합니다:
- 위험도: HIGH/MEDIUM/LOW
- 문제점: 구체적인 조항과 이유
- 권고사항: 협상 방향 또는 대안

청년들이 이해하기 쉽도록 법률 용어를 쉽게 풀어서 설명합니다.
"""
    
    def analyze_contract(self, contract_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        계약 정보를 분석하여 위험도와 개선 방안을 제시
        
        Args:
            contract_info: {
                "deposit": int,          # 보증금
                "monthly_rent": int,     # 월세 (전세의 경우 0)
                "contract_type": str,    # "전세" or "월세"
                "special_terms": List[str],  # 특약사항 리스트
                "penalty_clause": str,   # 위약금 조항
                "contract_period": int   # 계약 기간 (개월)
            }
            
        Returns:
            {
                "risk_level": str,       # "HIGH", "MEDIUM", "LOW"
                "score": int,            # 0-30 점
                "warnings": List[str],   # 경고 메시지 리스트
                "issues": List[Dict],    # 문제점 상세
                "recommendations": List[str]  # 권고사항
            }
        """
        # 분석 프롬프트 구성
        analysis_prompt = self._create_analysis_prompt(contract_info)
        
        # LLM 호출
        messages = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=analysis_prompt)
        ]
        
        response = self.llm.invoke(messages)
        
        # 응답 파싱 및 구조화
        result = self._parse_llm_response(response.content, contract_info)
        
        return result
    
    def _create_analysis_prompt(self, contract_info: Dict[str, Any]) -> str:
        """계약 정보를 바탕으로 분석 프롬프트 생성"""
        prompt = f"""
다음 임대차 계약 조건을 검토해주세요:

### 기본 정보
- 계약 유형: {contract_info.get('contract_type', '전세')}
- 보증금: {contract_info.get('deposit', 0):,}원
- 월세: {contract_info.get('monthly_rent', 0):,}원
- 계약 기간: {contract_info.get('contract_period', 24)}개월

### 특약사항
"""
        special_terms = contract_info.get('special_terms', [])
        if special_terms:
            for i, term in enumerate(special_terms, 1):
                prompt += f"{i}. {term}\n"
        else:
            prompt += "(특약사항 없음)\n"
        
        penalty = contract_info.get('penalty_clause', '')
        if penalty:
            prompt += f"\n### 위약금 조항\n{penalty}\n"
        
        prompt += """

위 계약 조건을 분석하여 다음 형식으로 답변해주세요:

**위험도**: HIGH/MEDIUM/LOW 중 선택

**문제점** (있는 경우):
1. [조항명]: [문제 이유]
2. ...

**권고사항**:
1. [구체적인 협상 방향]
2. ...

**종합 의견**: 한두 문장으로 요약
"""
        return prompt
    
    def _parse_llm_response(self, response: str, contract_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        LLM 응답을 구조화된 데이터로 파싱
        
        실제 프로덕션에서는 더 정교한 파싱이 필요하지만,
        MVP에서는 간단한 키워드 기반 분석으로 구현
        """
        risk_level = "MEDIUM"  # 기본값
        if "HIGH" in response.upper():
            risk_level = "HIGH"
        elif "LOW" in response.upper():
            risk_level = "LOW"
        
        # 점수 계산 (30점 만점)
        score = 30  # 시작 점수
        if risk_level == "HIGH":
            score = 10
        elif risk_level == "MEDIUM":
            score = 20
        
        # 경고 메시지 추출 (간단한 휴리스틱)
        warnings = []
        
        # 위약금 체크
        penalty = contract_info.get('penalty_clause', '')
        if '10%' in penalty or '20%' in penalty:
            warnings.append("⚠️ 위약금 조항이 과도합니다. 일반적으로 1개월 월세 수준입니다.")
        
        # 특약사항 체크
        special_terms = contract_info.get('special_terms', [])
        for term in special_terms:
            if '반려동물' in term and '금지' in term:
                warnings.append("⚠️ 반려동물 금지 조항이 있습니다.")
            if '재계약 거절' in term:
                warnings.append("⚠️ 임대인의 일방적 재계약 거절권이 있습니다.")
        
        return {
            "risk_level": risk_level,
            "score": score,
            "warnings": warnings,
            "full_analysis": response,  # 전체 LLM 응답 보존
            "contract_info": contract_info
        }
    
    def check_special_term(self, term: str) -> Dict[str, Any]:
        """
        개별 특약사항의 위험도를 빠르게 판단
        
        Args:
            term: 특약사항 텍스트
            
        Returns:
            {"is_risky": bool, "reason": str, "recommendation": str}
        """
        dangerous_keywords = [
            "보증금의 10%", "보증금의 20%", "위약금", 
            "일방적", "거절권", "즉시 퇴거"
        ]
        
        is_risky = any(keyword in term for keyword in dangerous_keywords)
        
        if is_risky:
            return {
                "is_risky": True,
                "reason": "과도한 임대인 권리 또는 높은 페널티",
                "recommendation": "해당 조항 삭제 또는 완화 협상 권장"
            }
        
        return {
            "is_risky": False,
            "reason": "일반적인 조항으로 판단됨",
            "recommendation": "문제없음"
        }


# 사용 예시 (테스트용)
if __name__ == "__main__":
    import os
    from dotenv import load_dotenv
    
    load_dotenv()
    
    # 에이전트 초기화
    agent = ContractAgent(api_key=os.getenv("OPENAI_API_KEY", "test-key"))
    
    # 샘플 계약 정보
    sample_contract = {
        "deposit": 300000000,  # 3억
        "monthly_rent": 0,
        "contract_type": "전세",
        "special_terms": [
            "조기 퇴실 시 보증금의 10% 위약금",
            "반려동물 사육 금지",
            "임대인은 정당한 사유 없이 재계약을 거절할 수 있음"
        ],
        "penalty_clause": "임차인이 계약기간 중 계약을 해지할 경우 보증금의 10%를 위약금으로 지급",
        "contract_period": 24
    }
    
    print("=" * 60)
    print("계약 조건 분석 에이전트 테스트")
    print("=" * 60)
    
    result = agent.analyze_contract(sample_contract)
    
    print(f"\n위험도: {result['risk_level']}")
    print(f"점수: {result['score']}/30")
    print(f"\n경고 사항:")
    for warning in result['warnings']:
        print(f"  {warning}")
    
    print(f"\n전체 분석:")
    print(result['full_analysis'])
