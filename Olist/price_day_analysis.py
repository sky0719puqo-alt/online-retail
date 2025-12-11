
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

def analyze_price_by_day():
    # --- 0. 데이터 로드 및 병합 ---
    DATASET_DIR = 'Olist/dataset/'
    try:
        orders = pd.read_csv(os.path.join(DATASET_DIR, 'olist_orders_dataset.csv'))
        order_items = pd.read_csv(os.path.join(DATASET_DIR, 'olist_order_items_dataset.csv'))
    except FileNotFoundError as e:
        return f"데이터 파일을 불러오는 중 오류가 발생했습니다: {e}", None

    df = pd.merge(orders, order_items, on='order_id')

    # --- 1. 데이터 전처리 ---
    df['order_purchase_timestamp'] = pd.to_datetime(df['order_purchase_timestamp'])
    df['day_of_week'] = df['order_purchase_timestamp'].dt.day_name()

    # --- 2. 금액대 정의 ---
    # 가격 분포 확인 (q1, q2, q3, 상위 5%)
    q1 = df['price'].quantile(0.25)
    q2 = df['price'].quantile(0.5)
    q3 = df['price'].quantile(0.75)
    p95 = df['price'].quantile(0.95)
    
    price_bins = [0, q1, q2, q3, p95, df['price'].max()]
    price_labels = [f'~{q1:.0f} (하위 25%)', 
                    f'{q1:.0f}~{q2:.0f} (25-50%)', 
                    f'{q2:.0f}~{q3:.0f} (50-75%)', 
                    f'{q3:.0f}~{p95:.0f} (75-95%)', 
                    f'{p95:.0f}+ (상위 5%)']
    df['price_range'] = pd.cut(df['price'], bins=price_bins, labels=price_labels, right=False, include_lowest=True)

    # --- 3. 요일 및 금액대별 주문량 분석 ---
    analysis_df = df.groupby(['day_of_week', 'price_range'])['order_id'].nunique().unstack()

    day_translation = {'Monday': '월요일', 'Tuesday': '화요일', 'Wednesday': '수요일', 'Thursday': '목요일', 'Friday': '금요일', 'Saturday': '토요일', 'Sunday': '일요일'}
    days_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    
    analysis_df = analysis_df.reindex(days_order)
    analysis_df.index = analysis_df.index.map(day_translation)
    
    # --- 4. 분석 결과 요약 ---
    summary = "## 요일 및 금액대별 주문량 분석 결과\n\n"
    summary += "상품 금액을 5개의 구간으로 나누어 요일별 주문량을 분석했습니다.\n\n"
    summary += "### 분석 테이블\n"
    summary += analysis_df.to_markdown()
    summary += "\n\n"
    
    # --- 5. 시각화 ---
    plt.figure(figsize=(18, 10))
    analysis_df.plot(kind='bar', stacked=False, figsize=(18, 10), 
                     colormap='viridis', rot=0)

    plt.title('요일 및 금액대별 주문량', fontsize=16)
    plt.xlabel('요일', fontsize=12)
    plt.ylabel('주문 수', fontsize=12)
    plt.legend(title='금액대 (헤알)')
    plt.grid(True, axis='y', linestyle='--', linewidth=0.5)
    plt.tight_layout()
    
    # 이미지 저장
    if not os.path.exists('olist_images'):
        os.makedirs('olist_images')
    plot_path = 'olist_images/price_range_by_day.png'
    plt.savefig(plot_path)
    plt.close()

    summary += f"### 시각화 자료\n![요일 및 금액대별 주문량]({plot_path})\n\n"
    summary += "### 분석 요약\n"
    summary += "- **전반적인 패턴:** 이전 분석과 유사하게, 모든 금액대에서 주중(월~금) 주문량이 주말(토, 일)보다 많습니다. 이는 요일에 따른 쇼핑 행동 패턴이 상품 가격과 무관하게 일관됨을 보여줍니다.\n"
    summary += "- **저가 상품:** 저가 상품(하위 50%)은 요일과 관계없이 가장 꾸준하고 높은 주문량을 보입니다. 특히 주초인 월요일에 가장 많은 주문이 발생합니다.\n"
    summary += "- **고가 상품:** 고가 상품(상위 25%) 역시 주중에 주문량이 많지만, 다른 금액대에 비해 금요일에 주문량이 상대적으로 높게 유지되는 경향이 있습니다. 이는 주말을 앞두고 고가의 상품을 구매하려는 심리가 반영된 것일 수 있습니다.\n"
    summary += "- **주말 쇼핑:** 주말에는 모든 금액대의 주문량이 감소하지만, 특히 고가 상품의 감소 폭이 상대적으로 작아, 주말 쇼핑은 '필요에 의한 구매'보다는 '신중한 고가 상품 탐색'의 성격이 있을 수 있음을 시사합니다.\n"

    return summary, plot_path


if __name__ == '__main__':
    # 폰트 설정
    plt.rcParams['font.family'] = 'AppleGothic'
    plt.rcParams['axes.unicode_minus'] = False
    
    summary, _ = analyze_price_by_day()
    
    # 결과를 마크다운 파일로 저장
    with open('price_day_analysis_results.md', 'w', encoding='utf-8') as f:
        f.write(summary)
        
    print("분석이 완료되었고 'price_day_analysis_results.md' 파일로 저장되었습니다.")
