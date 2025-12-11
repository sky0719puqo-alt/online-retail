
import pandas as pd
import numpy as np
import os

def analyze_prediction():
    # --- 0. 데이터 로드 및 병합 ---
    DATASET_DIR = 'Olist/dataset/'
    try:
        orders = pd.read_csv(os.path.join(DATASET_DIR, 'olist_orders_dataset.csv'))
        order_items = pd.read_csv(os.path.join(DATASET_DIR, 'olist_order_items_dataset.csv'))
        products = pd.read_csv(os.path.join(DATASET_DIR, 'olist_products_dataset.csv'))
    except FileNotFoundError as e:
        return f"데이터 파일을 불러오는 중 오류가 발생했습니다: {e}"

    df = pd.merge(orders, order_items, on='order_id', how='left')
    df = df.merge(products, on='product_id', how='left')
    df.dropna(subset=['price', 'product_id'], inplace=True)

    # --- 1. 가장 잘 팔리는 금액대 정의 및 데이터 필터링 ---
    q3 = df['price'].quantile(0.75)
    best_selling_price_range_df = df[df['price'] >= q3]
    
    # --- 2. 현재 상태 분석 ---
    # 현재 상품 수 (유니크 product_id)
    current_products = best_selling_price_range_df['product_id'].nunique()
    # 현재 주문 수 (유니크 order_id)
    current_orders = best_selling_price_range_df['order_id'].nunique()
    
    # --- 3. 기대 효과 추정 ---
    # 상품 1개당 평균 주문량
    avg_orders_per_product = current_orders / current_products
    
    # 상품 수를 10% 늘렸을 때, 증가하는 상품 수
    product_increase = current_products * 0.1
    
    # 예상되는 주문 증가량
    expected_order_increase = product_increase * avg_orders_per_product
    
    # 예상되는 주문 증가율
    expected_growth_rate = (expected_order_increase / current_orders) * 100

    # --- 4. 분석 결과 보고서 작성 ---
    summary = "## '인기 금액대' 상품 수 10% 증가 시 기대 효과 분석\n\n"
    summary += f"분석 대상은 가장 주문량이 많은 금액대인 **'상위 25%({q3:.0f} 헤알 이상)'** 입니다.\n\n"
    summary += "### 1. 전략의 의미와 잠재적 리스크\n\n"
    summary += "**의미:**\n"
    summary += "- '인기 금액대'의 상품 수를 늘리는 것은, **특정 예산을 정해두고 쇼핑하는 가격 민감도가 높은 고객층**을 공략하는 전략입니다.\n"
    summary += "- 고객이 원하는 가격대에서 더 많은 선택지를 제공함으로써, 해당 고객층의 구매 전환율을 높일 수 있는 잠재력을 가집니다.\n\n"
    summary += "**리스크:**\n"
    summary += "- 이전 분석에서 '카테고리'가 주문량에 더 지배적인 영향을 미치는 것으로 나타났습니다. 따라서, 새로 추가되는 상품들이 **인기 없는 카테고리에 속한다면 상품 수 증가 효과가 미미**할 수 있습니다.\n"
    summary += "- 즉, '인기 금액대'라는 조건과 함께 **'인기 카테고리'라는 조건을 동시에 만족시키는 상품을 늘려야** 성공 확률이 높아집니다.\n\n"
    
    summary += "### 2. 주문량 증가 기대 효과 (단순 추정)\n\n"
    summary += f"과거 데이터를 기반으로, '상위 25% 금액대'의 상품 수를 **10%** 늘렸을 때의 주문량 변화를 단순 추정한 결과입니다.\n\n"
    summary += "| 항목 | 현재 | 10% 증가 시 예상 | 증가율 |\n"
    summary += "|:---|---:|---:|---:|\n"
    summary += f"| 상품 수 (개) | {current_products:,} | {current_products + int(product_increase):,} | +10.0% |\n"
    summary += f"| 주문량 (건) | {current_orders:,} | {current_orders + int(expected_order_increase):,} | **약 +{expected_growth_rate:.2f}%** |\n\n"

    summary += "**결론:**\n"
    summary += f"> '상위 25%' 금액대의 상품 구성을 10% 늘리면, 주문량은 약 **{expected_growth_rate:.2f}%** 증가할 것으로 기대됩니다.\n\n"

    summary += "⚠️ **주의사항:**\n"
    summary += "- 이 수치는 새로 추가된 상품들이 기존 상품들의 **평균적인 인기를 유지한다는 가정 하에 계산된 단순 추정치**입니다.\n"
    summary += "- 시장 경쟁, 마케팅 활동, 신규 상품의 매력도 등 외부 요인에 따라 실제 결과는 달라질 수 있습니다.\n"
    summary += "- 따라서 이 결과는 전략 방향성을 검토하기 위한 **참고 자료**로 활용하는 것이 적합합니다.\n"

    return summary

if __name__ == '__main__':
    report = analyze_prediction()
    
    with open('prediction_analysis_results.md', 'w', encoding='utf-8') as f:
        f.write(report)
        
    print("기대 효과 분석이 완료되었고 'prediction_analysis_results.md' 파일로 저장되었습니다.")
