"""
시세 비교 에이전트 (Price Comparison Agent)

역할: 국토교통부 실거래가 데이터를 기반으로 입력된 가격의 적정성을 평가합니다.
"""

from typing import Dict, List, Any, Optional
import requests
from datetime import datetime, timedelta
import statistics


class PriceAgent:
    """
    실거래가 데이터 기반 시세 비교 및 가격 적정성 분석 에이전트
    
    주요 기능:
    - 국토부 실거래가 API 조회
    - 시세 대비 입력 가격 비교
    - 가격 적정성 판단 및 협상 가이드
    """
    
    def __init__(self, api_key: str):
        """
        Args:
            api_key: 국토교통부 공공데이터포털 API 인증키
        """
        self.api_key = api_key
        self.base_url = "http://openapi.molit.go.kr/OpenAPI_ToolInstallPackage/service/rest/RTMSOBJSvc"
        
    def analyze_price(
        self, 
        address: str,
        property_type: str,
        area: float,
        deposit: int,
        monthly_rent: int = 0,
        contract_type: str = "전세"
    ) -> Dict[str, Any]:
        """
        입력된 가격이 시세에 적합한지 분석
        
        Args:
            address: 주소 (예: "서울시 강남구 역삼동")
            property_type: 물건 유형 ("아파트", "오피스텔", "빌라")
            area: 전용면적 (평)
            deposit: 보증금 (원)
            monthly_rent: 월세 (원, 전세의 경우 0)
            contract_type: "전세" or "월세"
            
        Returns:
            {
                "average_price": int,      # 평균 시세
                "price_diff": int,         # 차이 금액
                "price_diff_pct": float,   # 차이 비율 (%)
                "recommendation": str,     # "적정", "협상 권장", "재검토 필요"
                "score": int,              # 0-40 점
                "analysis_detail": str     # 상세 분석
            }
        """
        # 1. 실거래가 데이터 조회
        recent_transactions = self._fetch_real_transactions(
            address, property_type, area, contract_type
        )
        
        # 2. 데이터가 없는 경우 (MVP에서는 샘플 데이터 사용)
        if not recent_transactions:
            print(f"⚠️ 실거래가 데이터를 찾을 수 없습니다. 샘플 데이터로 분석합니다.")
            recent_transactions = self._get_sample_data(address, area)
        
        # 3. 평균 시세 계산
        average_price = self._calculate_average_price(recent_transactions)
        
        # 4. 가격 비교 분석
        price_diff = deposit - average_price
        price_diff_pct = (price_diff / average_price * 100) if average_price > 0 else 0
        
        # 5. 점수 및 추천 계산
        score, recommendation = self._calculate_score_and_recommendation(price_diff_pct)
        
        # 6. 상세 분석 텍스트 생성
        analysis_detail = self._generate_analysis_text(
            average_price, deposit, price_diff, price_diff_pct, 
            len(recent_transactions), contract_type
        )
        
        return {
            "average_price": average_price,
            "price_diff": price_diff,
            "price_diff_pct": round(price_diff_pct, 1),
            "recommendation": recommendation,
            "score": score,
            "analysis_detail": analysis_detail,
            "transaction_count": len(recent_transactions),
            "transactions": recent_transactions[:5]  # 최근 5건만 포함
        }
    
    def _fetch_real_transactions(
        self,
        address: str,
        property_type: str,
        area: float,
        contract_type: str
    ) -> List[Dict[str, Any]]:
        """
        국토부 실거래가 API 호출하여 최근 거래 내역 조회
        
        MVP 단계에서는 API 연동 구조만 구현하고 실제 호출은 생략
        (본선에서 완전 구현 예정)
        """
        # TODO: 실제 API 호출 로직 구현
        # 현재는 빈 리스트 반환 (샘플 데이터 사용)
        
        """
        실제 API 호출 예시 (참고용):
        
        params = {
            'serviceKey': self.api_key,
            'LAWD_CD': self._get_region_code(address),
            'DEAL_YMD': datetime.now().strftime('%Y%m'),
            'numOfRows': '100'
        }
        
        if property_type == "아파트":
            endpoint = f"{self.base_url}/getRTMSDataSvcAptTradeDev"
        elif property_type == "오피스텔":
            endpoint = f"{self.base_url}/getRTMSDataSvcOffiTrade"
        
        response = requests.get(endpoint, params=params)
        # ... XML 파싱 및 필터링
        """
        
        return []
    
    def _get_sample_data(self, address: str, area: float) -> List[Dict[str, Any]]:
        """
        샘플 실거래가 데이터 생성 (MVP용)
        
        실제 데이터가 없을 때 시연을 위한 가상 데이터
        """
        # 지역별 평당 평균 가격 (단위: 만원)
        region_prices = {
            "강남": 6000,
            "서초": 5800,
            "송파": 4500,
            "마포": 4200,
            "용산": 4800,
            "성동": 4000,
            "기타": 3500
        }
        
        # 주소에서 구 추출하여 기준 가격 설정
        base_price_per_pyeong = region_prices.get("기타", 3500)
        for region, price in region_prices.items():
            if region in address:
                base_price_per_pyeong = price
                break
        
        # 면적에 따른 총 가격 계산 (±10% 변동)
        import random
        random.seed(42)  # 재현 가능성을 위한 시드
        
        transactions = []
        for i in range(6):  # 최근 6개월 데이터
            variation = random.uniform(-0.1, 0.1)
            price = int(base_price_per_pyeong * area * 10000 * (1 + variation))
            
            month_ago = datetime.now() - timedelta(days=30 * i)
            transactions.append({
                "date": month_ago.strftime("%Y-%m"),
                "deposit": price,
                "area": area,
                "address": address
            })
        
        return transactions
    
    def _calculate_average_price(self, transactions: List[Dict[str, Any]]) -> int:
        """거래 내역에서 평균 가격 계산"""
        if not transactions:
            return 0
        
        prices = [t["deposit"] for t in transactions]
        return int(statistics.mean(prices))
    
    def _calculate_score_and_recommendation(self, price_diff_pct: float) -> tuple:
        """
        가격 차이 비율에 따른 점수(40점 만점)와 추천 계산
        
        점수 기준:
        - 시세와 ±5% 이내: 40점 (매우 적정)
        - ±10% 이내: 32점 (적정)
        - ±15% 이내: 24점 (협상 권장)
        - ±20% 이내: 16점 (재검토 필요)
        - 20% 초과: 8점 (위험)
        """
        abs_diff = abs(price_diff_pct)
        
        if abs_diff <= 5:
            return 40, "매우 적정한 가격입니다"
        elif abs_diff <= 10:
            return 32, "적정한 가격 범위입니다"
        elif abs_diff <= 15:
            if price_diff_pct > 0:
                return 24, "시세보다 높습니다. 협상을 권장합니다"
            else:
                return 24, "시세보다 낮습니다. 좋은 기회일 수 있으나 사유 확인 필요"
        elif abs_diff <= 20:
            if price_diff_pct > 0:
                return 16, "시세보다 상당히 높습니다. 재검토가 필요합니다"
            else:
                return 16, "시세보다 상당히 낮습니다. 주의가 필요합니다"
        else:
            if price_diff_pct > 0:
                return 8, "⚠️ 시세를 크게 벗어났습니다. 계약 진행 재고 권장"
            else:
                return 8, "⚠️ 시세를 크게 벗어났습니다. 전세사기 위험 주의"
    
    def _generate_analysis_text(
        self,
        average_price: int,
        input_price: int,
        price_diff: int,
        price_diff_pct: float,
        transaction_count: int,
        contract_type: str
    ) -> str:
        """가격 분석 결과를 읽기 쉬운 텍스트로 생성"""
        
        analysis = f"""
📊 **시세 분석 결과** ({contract_type})

• 최근 {transaction_count}건 거래 기준 평균: {average_price:,}원
• 입력하신 가격: {input_price:,}원
• 차이: {price_diff:,}원 ({'+' if price_diff > 0 else ''}{price_diff_pct:.1f}%)

"""
        
        if abs(price_diff_pct) <= 10:
            analysis += "✅ 시세와 거의 일치합니다. 합리적인 가격입니다."
        elif price_diff_pct > 10:
            negotiation_amount = int(abs(price_diff) * 0.5)
            analysis += f"💡 협상 팁: 약 {negotiation_amount:,}원 정도 낮춰서 "
            analysis += f"{input_price - negotiation_amount:,}원에 제안해보세요."
        else:
            analysis += "⚠️ 시세보다 낮은 가격입니다. 다음 사항을 확인하세요:\n"
            analysis += "   - 건물 상태나 입지에 특별한 문제가 있는지\n"
            analysis += "   - 임대인이 급하게 내놓은 매물인지\n"
            analysis += "   - 전세 사기 가능성은 없는지 (등기부등본 확인 필수)"
        
        return analysis.strip()
    
    def get_price_trend(self, address: str, property_type: str, months: int = 6) -> Dict[str, Any]:
        """
        최근 N개월간 가격 추이 분석
        
        Args:
            address: 주소
            property_type: 물건 유형
            months: 조회할 개월 수
            
        Returns:
            {"trend": "상승" | "하락" | "보합", "change_pct": float, "chart_data": List}
        """
        # MVP에서는 간단한 구현
        # 본선에서 실제 시계열 분석 구현 예정
        
        return {
            "trend": "보합",
            "change_pct": 0.0,
            "message": "최근 6개월간 가격이 안정적으로 유지되고 있습니다."
        }


# 사용 예시 (테스트용)
if __name__ == "__main__":
    import os
    from dotenv import load_dotenv
    
    load_dotenv()
    
    # 에이전트 초기화
    agent = PriceAgent(api_key=os.getenv("MOLIT_API_KEY", "test-key"))
    
    print("=" * 60)
    print("시세 비교 에이전트 테스트")
    print("=" * 60)
    
    # 테스트 케이스 1: 강남 오피스텔
    result1 = agent.analyze_price(
        address="서울시 강남구 역삼동",
        property_type="오피스텔",
        area=20.0,  # 20평
        deposit=300000000,  # 3억
        contract_type="전세"
    )
    
    print("\n[테스트 1] 강남구 역삼동 오피스텔 20평, 전세 3억")
    print(f"평균 시세: {result1['average_price']:,}원")
    print(f"가격 차이: {result1['price_diff_pct']}%")
    print(f"점수: {result1['score']}/40")
    print(f"추천: {result1['recommendation']}")
    print(f"\n{result1['analysis_detail']}")
    
    print("\n" + "=" * 60)
    
    # 테스트 케이스 2: 마포구 빌라 (시세보다 낮은 케이스)
    result2 = agent.analyze_price(
        address="서울시 마포구 상암동",
        property_type="빌라",
        area=15.0,
        deposit=150000000,  # 1.5억
        contract_type="전세"
    )
    
    print("\n[테스트 2] 마포구 상암동 빌라 15평, 전세 1.5억")
    print(f"평균 시세: {result2['average_price']:,}원")
    print(f"가격 차이: {result2['price_diff_pct']}%")
    print(f"점수: {result2['score']}/40")
    print(f"추천: {result2['recommendation']}")
    print(f"\n{result2['analysis_detail']}")
