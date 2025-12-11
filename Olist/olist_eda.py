import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os
import io

def run_eda():
    # --- 0. 데이터 로드 ---
    DATASET_DIR = 'Olist/dataset/'
    try:
        customers = pd.read_csv(os.path.join(DATASET_DIR, 'olist_customers_dataset.csv'))
        geolocation = pd.read_csv(os.path.join(DATASET_DIR, 'olist_geolocation_dataset.csv'))
        order_items = pd.read_csv(os.path.join(DATASET_DIR, 'olist_order_items_dataset.csv'))
        order_payments = pd.read_csv(os.path.join(DATASET_DIR, 'olist_order_payments_dataset.csv'))
        order_reviews = pd.read_csv(os.path.join(DATASET_DIR, 'olist_order_reviews_dataset.csv'))
        orders = pd.read_csv(os.path.join(DATASET_DIR, 'olist_orders_dataset.csv'))
        products = pd.read_csv(os.path.join(DATASET_DIR, 'olist_products_dataset.csv'))
        sellers = pd.read_csv(os.path.join(DATASET_DIR, 'olist_sellers_dataset.csv'))
        category_name_translation = pd.read_csv(os.path.join(DATASET_DIR, 'product_category_name_translation.csv'))
    except FileNotFoundError as e:
        return f"데이터 파일을 불러오는 중 오류가 발생했습니다: {e}"

    datasets = {
        "customers": customers,
        "geolocation": geolocation,
        "order_items": order_items,
        "order_payments": order_payments,
        "order_reviews": order_reviews,
        "orders": orders,
        "products": products,
        "sellers": sellers,
        "category_name_translation": category_name_translation
    }

    # 이미지 저장을 위한 디렉토리 생성
    if not os.path.exists('olist_images'):
        os.makedirs('olist_images')

    # --- 1. 각 데이터셋의 기본 정보 확인 ---
    md_report = "# Olist 데이터셋 EDA 결과\n\n"
    md_report += "## 1. 데이터셋 기본 정보\n\n"
    for name, df_info in datasets.items():
        md_report += f"### {name} 데이터셋\n"
        md_report += f"- **형태 (행, 열):** {df_info.shape}\n"
        
        buffer = io.StringIO()
        df_info.info(buf=buffer)
        md_report += "- **데이터 타입 및 결측치:**\n"
        md_report += f"```\n{buffer.getvalue()}\n```\n\n"

    # --- 데이터 병합 ---
    df = orders.merge(order_items, on='order_id', how='left')
    df = df.merge(order_payments, on='order_id', how='left')
    df = df.merge(order_reviews, on='order_id', how='left')
    df = df.merge(products, on='product_id', how='left')
    df = df.merge(customers, on='customer_id', how='left')
    df = df.merge(sellers, on='seller_id', how='left')
    df = df.merge(category_name_translation, on='product_category_name', how='left')

    # 날짜 데이터 변환
    for col in ['order_purchase_timestamp', 'order_approved_at', 'order_delivered_carrier_date', 'order_delivered_customer_date', 'order_estimated_delivery_date']:
        df[col] = pd.to_datetime(df[col], errors='coerce')

    # --- 2. 주문이 가장 많은 지역 분석 ---
    md_report += "## 2. 주문이 가장 많은 지역 분석\n\n"
    
    city_translation = {'sao paulo': '상파울루', 'rio de janeiro': '리우데자네이루', 'belo horizonte': '벨루오리존치', 'brasilia': '브라질리아', 'curitiba': '쿠리치바', 'campinas': '캄피나스', 'porto alegre': '포르투알레그리', 'salvador': '사우바도르', 'guarulhos': '과룰류스', 'sao bernardo do campo': '상베르나르두두캄푸'}
    top_cities = df['customer_city'].replace(city_translation).value_counts().nlargest(10)
    top_states = df['customer_state'].value_counts().nlargest(10)

    md_report += "### 상위 10개 도시 (주문 수 기준)\n"
    md_report += top_cities.to_markdown()
    md_report += "\n\n"
    
    md_report += "### 상위 10개 주 (주문 수 기준)\n"
    md_report += top_states.to_markdown()
    md_report += "\n\n"

    # 시각화
    plt.figure(figsize=(12, 6))
    sns.barplot(x=top_cities.index, y=top_cities.values, palette='viridis')
    plt.title('상위 10개 도시별 주문 수')
    plt.xlabel('도시')
    plt.ylabel('주문 수')
    plt.xticks(rotation=45)
    plt.tight_layout()
    city_plot_path = 'olist_images/top_10_cities.png'
    plt.savefig(city_plot_path)
    plt.close()
    md_report += f"![상위 10개 도시별 주문 수]({city_plot_path})\n\n"


    # --- 3. 월별/요일별 주문량 분석 ---
    md_report += "## 3. 월별/요일별 주문량 분석\n\n"
    df['order_month'] = df['order_purchase_timestamp'].dt.to_period('M')
    df['order_day_of_week'] = df['order_purchase_timestamp'].dt.day_name()
    
    day_translation = {'Monday': '월요일', 'Tuesday': '화요일', 'Wednesday': '수요일', 'Thursday': '목요일', 'Friday': '금요일', 'Saturday': '토요일', 'Sunday': '일요일'}
    df['order_day_of_week'] = df['order_day_of_week'].replace(day_translation)

    monthly_orders = df.groupby('order_month')['order_id'].nunique()
    daily_orders = df.groupby('order_day_of_week')['order_id'].nunique().reindex(['월요일', '화요일', '수요일', '목요일', '금요일', '토요일', '일요일'])

    # 시각화 (월별)
    plt.figure(figsize=(12, 6))
    monthly_orders.plot(kind='line')
    plt.title('월별 주문 수')
    plt.xlabel('월')
    plt.ylabel('주문 수')
    plt.tight_layout()
    monthly_plot_path = 'olist_images/monthly_orders.png'
    plt.savefig(monthly_plot_path)
    plt.close()
    md_report += f"![월별 주문 수]({monthly_plot_path})\n\n"
    md_report += "월별 주문량 데이터:\n"
    md_report += monthly_orders.to_markdown()
    md_report += "\n\n"

    # 시각화 (요일별)
    plt.figure(figsize=(10, 5))
    daily_orders.plot(kind='bar')
    plt.title('요일별 주문 수')
    plt.xlabel('요일')
    plt.ylabel('주문 수')
    plt.xticks(rotation=45)
    plt.tight_layout()
    daily_plot_path = 'olist_images/daily_orders.png'
    plt.savefig(daily_plot_path)
    plt.close()
    md_report += f"![요일별 주문 수]({daily_plot_path})\n\n"
    md_report += "요일별 주문량 데이터:\n"
    md_report += daily_orders.to_markdown()
    md_report += "\n\n"


    # --- 4. 고객 평점 분석 ---
    md_report += "## 4. 고객 평점 분석\n\n"
    review_scores = df['review_score'].value_counts().sort_index()
    
    md_report += "리뷰 점수 분포:\n"
    md_report += review_scores.to_markdown()
    md_report += "\n\n"

    # 시각화
    plt.figure(figsize=(8, 5))
    sns.countplot(x='review_score', data=df, palette='magma')
    plt.title('리뷰 점수 분포')
    plt.xlabel('리뷰 점수')
    plt.ylabel('개수')
    plt.tight_layout()
    review_score_path = 'olist_images/review_scores.png'
    plt.savefig(review_score_path)
    plt.close()
    md_report += f"![리뷰 점수 분포]({review_score_path})\n\n"


    # --- 5. 판매 상품 카테고리 분석 ---
    md_report += "## 5. 판매 상품 카테고리 분석\n\n"
    category_translation = {
        'bed_bath_table': '침구/욕실/테이블', 'health_beauty': '건강/미용', 'sports_leisure': '스포츠/레저', 
        'furniture_decor': '가구/장식', 'computers_accessories': '컴퓨터/액세서리', 'housewares': '생활용품', 
        'watches_gifts': '시계/선물', 'telephony': '전화', 'garden_tools': '정원용품', 'auto': '자동차'
    }
    df['product_category_name_english'] = df['product_category_name_english'].replace(category_translation)
    top_categories = df['product_category_name_english'].value_counts().nlargest(10)
    
    md_report += "### 상위 10개 상품 카테고리\n"
    md_report += top_categories.to_markdown()
    md_report += "\n\n"

    # 시각화
    plt.figure(figsize=(12, 6))
    sns.barplot(x=top_categories.index, y=top_categories.values, palette='crest')
    plt.title('상위 10개 상품 카테고리')
    plt.xlabel('상품 카테고리')
    plt.ylabel('주문 수')
    plt.xticks(rotation=75)
    plt.tight_layout()
    category_plot_path = 'olist_images/top_10_categories.png'
    plt.savefig(category_plot_path)
    plt.close()
    md_report += f"![상위 10개 상품 카테고리]({category_plot_path})\n\n"

    return md_report

if __name__ == '__main__':
    # 폰트 설정
    plt.rcParams['font.family'] = 'AppleGothic'
    plt.rcParams['axes.unicode_minus'] = False
    
    report = run_eda()
    with open('Olist_eda_results.md', 'w', encoding='utf-8') as f:
        f.write(report)
    print("EDA 분석이 완료되었고 'Olist_eda_results.md' 파일로 저장되었습니다.")