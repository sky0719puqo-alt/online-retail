
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

def visualize_category_prediction_analysis():
    # --- 0. 데이터 로드 및 병합 ---
    DATASET_DIR = 'Olist/dataset/'
    try:
        orders = pd.read_csv(os.path.join(DATASET_DIR, 'olist_orders_dataset.csv'))
        order_items = pd.read_csv(os.path.join(DATASET_DIR, 'olist_order_items_dataset.csv'))
        products = pd.read_csv(os.path.join(DATASET_DIR, 'olist_products_dataset.csv'))
        category_name_translation = pd.read_csv(os.path.join(DATASET_DIR, 'product_category_name_translation.csv'))
    except FileNotFoundError as e:
        print(f"데이터 파일을 불러오는 중 오류가 발생했습니다: {e}")
        return

    df = pd.merge(orders, order_items, on='order_id', how='left')
    df = df.merge(products, on='product_id', how='left')
    df = df.merge(category_name_translation, on='product_category_name', how='left')
    df.dropna(subset=['product_category_name_english', 'price', 'product_id'], inplace=True)

    # --- 1. 이전 분석의 핵심 결과 계산 ---
    category_concentration = df.groupby('product_category_name_english')['order_id'].nunique().sort_values(ascending=False)
    top_5_categories_names = category_concentration.head(5).index.tolist()
    best_selling_category_df = df[df['product_category_name_english'].isin(top_5_categories_names)]
    
    current_products = best_selling_category_df['product_id'].nunique()
    current_orders = best_selling_category_df['order_id'].nunique()
    
    # 10% 증가 시나리오
    expected_products = current_products * 1.1
    expected_orders = current_orders * 1.1

    # --- 2. 시각화 ---
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 7))
    fig.suptitle("'인기 카테고리' 상품 확장 시나리오 시각화", fontsize=18, y=1.02)

    # 서브플롯 1: 상품 수 변화
    bars1 = ax1.bar(['현재', '10% 증가 후'], [current_products, expected_products], 
                    color=['#4C72B0', '#79A2E1'], width=0.6)
    ax1.set_title('상품 수 변화 시나리오 (상위 5개 카테고리)', fontsize=14)
    ax1.set_ylabel('유니크 상품 수 (개)', fontsize=12)
    ax1.grid(axis='y', linestyle='--', alpha=0.7)
    for bar in bars1:
        yval = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2.0, yval + 150, f'{int(yval):,}', ha='center', va='bottom', fontsize=12)

    # 서브플롯 2: 주문량 변화
    bars2 = ax2.bar(['현재', '예상'], [current_orders, expected_orders], 
                    color=['#55A868', '#88D297'], width=0.6)
    ax2.set_title('예상 주문량 변화 (단순 추정)', fontsize=14)
    ax2.set_ylabel('유니크 주문 수 (건)', fontsize=12)
    ax2.grid(axis='y', linestyle='--', alpha=0.7)
    for bar in bars2:
        yval = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2.0, yval + 400, f'{int(yval):,}', ha='center', va='bottom', fontsize=12)

    plt.tight_layout()
    
    # 이미지 저장
    if not os.path.exists('olist_images'):
        os.makedirs('olist_images')
    plot_path = 'olist_images/category_prediction_visualization.png'
    plt.savefig(plot_path)
    plt.close() 
    
    print(f"분석 결과 시각화 자료가 다음 경로에 저장되었습니다:\n- {plot_path}")
    return plot_path

if __name__ == '__main__':
    # 폰트 설정
    plt.rcParams['font.family'] = 'AppleGothic'
    plt.rcParams['axes.unicode_minus'] = False
    
    visualize_category_prediction_analysis()
