
import pandas as pd
import numpy as np

def analyze_category_prediction():
    # --- 0. 데이터 로드 및 병합 ---
    DATASET_DIR = 'Olist/dataset/'
    try:
        orders = pd.read_csv(os.path.join(DATASET_DIR, 'olist_orders_dataset.csv'))
        order_items = pd.read_csv(os.path.join(DATASET_DIR, 'olist_order_items_dataset.csv'))
        products = pd.read_csv(os.path.join(DATASET_DIR, 'olist_products_dataset.csv'))
        category_name_translation = pd.read_csv(os.path.join(DATASET_DIR, 'product_category_name_translation.csv'))
    except FileNotFoundError as e:
        return f"데이터 파일을 불러오는 중 오류가 발생했습니다: {e}"

    df = pd.merge(orders, order_items, on='order_id', how='left')
    df = df.merge(products, on='product_id', how='left')
    df = df.merge(category_name_translation, on='product_category_name', how='left')
    df.dropna(subset=['product_category_name_english', 'price', 'product_id'], inplace=True)

    # --- 1. 가장 잘 팔리는 카테고리 정의 및 데이터 필터링 ---
    category_concentration = df.groupby('product_category_name_english')['order_id'].nunique().sort_values(ascending=False)
    top_5_categories_names = category_concentration.head(5).index.tolist()
    
    best_selling_category_df = df[df['product_category_name_english'].isin(top_5_categories_names)]
    
    # --- 2. 현재 상태 분석 ---
    # 현재 상품 수
    current_products = best_selling_category_df['product_id'].nunique()
    # 현재 주문 수
    current_orders = best_selling_category_df['order_id'].nunique()
    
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
    summary = "## '인기 카테고리' 상품 수 10% 증가 시 기대 효과 분석\n\n"
    summary += f"분석 대상은 가장 주문량이 많은 **상위 5개 카테고리** 입니다.\n"
    summary += f"({', '.join(top_5_categories_names)})\n\n"
    
    summary += "### 1. 전략의 의미와 잠재적 리스크\n\n"
    summary += "**의미:**\n"
    summary += "- '인기 카테고리'의 상품 수를 늘리는 것은, 이전 분석에서 확인된 **가장 지배적인 구매 요인인 '카테고리'에 직접적으로 대응**하는 핵심 전략입니다.\n"
    summary += "- 고객들이 이미 높은 관심을 보이고 있는 상품군 내에서 선택의 폭을 넓혀줌으로써, **가장 확실한 수요층을 공략**하고 이탈을 방지하는 효과를 기대할 수 있습니다.\n\n"
    summary += "**리스크:**\n"
    summary += "- 리스크가 비교적 적은 전략이지만, 단순히 상품 수만 늘리는 것은 위험할 수 있습니다. 신규 상품의 품질, 가격 경쟁력 등이 기존 상품과 비슷하거나 더 뛰어나야 합니다.\n"
    summary += "- 지나치게 많은 상품은 오히려 고객의 선택을 어렵게 하는 '선택의 역설'을 유발할 수 있으므로, 효과적인 상품 추천 및 필터링 기능이 중요해집니다.\n\n"

    summary += "### 2. 주문량 증가 기대 효과 (단순 추정)\n\n"
    summary += f"과거 데이터를 기반으로, '상위 5개 카테고리'의 상품 수를 **10%** 늘렸을 때의 주문량 변화를 단순 추정한 결과입니다.\n\n"
    summary += "| 항목 | 현재 | 10% 증가 시 예상 | 증가율 |\n"
    summary += "|:---|---:|---:|---:|\n"
    summary += f"| 상품 수 (개) | {current_products:,} | {current_products + int(product_increase):,} | +10.0% |\n"
    summary += f"| 주문량 (건) | {current_orders:,} | {current_orders + int(expected_order_increase):,} | **약 +{expected_growth_rate:.2f}%** |\n\n"

    summary += "**결론:**\n"
    summary += f"> '상위 5개' 카테고리의 상품 구성을 10% 늘리면, 주문량은 약 **{expected_growth_rate:.2f}%** 증가할 것으로 기대됩니다.\n\n"

    summary += "⚠️ **주의사항:**\n"
    summary += "- 이 수치는 새로 추가된 상품들이 기존 상품들의 **평균적인 인기를 유지한다는 가정 하에 계산된 단순 추정치**입니다.\n"
    summary += "- 시장 경쟁, 마케팅 활동, 신규 상품의 매력도 등 외부 요인에 따라 실제 결과는 달라질 수 있습니다.\n"
    summary += "- 따라서 이 결과는 전략 방향성을 검토하기 위한 **참고 자료**로 활용하는 것이 적합합니다.\n"

    return summary

if __name__ == '__main__':
    # 폰트 설정
    import os
    report = analyze_category_prediction()
    
    with open('category_prediction_analysis_results.md', 'w', encoding='utf-8') as f:
        f.write(report)
        
    print("기대 효과 분석이 완료되었고 'category_prediction_analysis_results.md' 파일로 저장되었습니다.")
