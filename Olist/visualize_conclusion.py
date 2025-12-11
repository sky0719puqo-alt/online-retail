
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

def visualize_conclusion():
    # --- 0. 데이터 로드 및 전처리 ---
    DATASET_DIR = 'Olist/dataset/'
    try:
        orders = pd.read_csv(os.path.join(DATASET_DIR, 'olist_orders_dataset.csv'))
    except FileNotFoundError as e:
        print(f"데이터 파일을 불러오는 중 오류가 발생했습니다: {e}")
        return

    # 날짜 데이터 변환
    orders['order_purchase_timestamp'] = pd.to_datetime(orders['order_purchase_timestamp'])

    # 이미지 저장을 위한 디렉토리 생성
    if not os.path.exists('olist_images'):
        os.makedirs('olist_images')

    # --- 1. 월별 주문량 시각화 (결론 강조) ---
    orders['order_month'] = orders['order_purchase_timestamp'].dt.to_period('M')
    monthly_orders = orders.groupby('order_month')['order_id'].nunique()
    
    # Period 객체를 문자열로 변환하여 x축 레이블 문제 해결
    monthly_orders.index = monthly_orders.index.astype(str)

    plt.figure(figsize=(15, 7))
    monthly_orders.plot(kind='line', marker='o', linestyle='-')
    
    plt.title('월별 주문량 변화 및 주요 특이사항', fontsize=16)
    plt.xlabel('연도-월', fontsize=12)
    plt.ylabel('주문 수', fontsize=12)
    plt.grid(True, which='both', linestyle='--', linewidth=0.5)
    plt.xticks(rotation=45)

    # 1. 성장 추세 강조
    plt.axvspan('2017-01', '2018-05', color='green', alpha=0.1)
    plt.text('2017-06', 1000, '꾸준한 성장세', fontsize=12, color='green')

    # 2. 블랙프라이데이 피크 강조
    plt.annotate('블랙프라이데이 피크\n(7544건)', 
                 xy=('2017-11', 7544), 
                 xytext=('2017-06', 8000),
                 arrowprops=dict(facecolor='black', shrink=0.05),
                 fontsize=12,
                 ha='center')

    # 3. 데이터 급감 구간 강조
    plt.axvspan('2018-08', '2018-10', color='red', alpha=0.1)
    plt.text('2018-08', 2000, '데이터 급감', fontsize=12, color='red', ha='center')

    plt.tight_layout()
    monthly_plot_path = 'olist_images/monthly_orders_conclusion.png'
    plt.savefig(monthly_plot_path)
    plt.close()

    # --- 2. 요일별 주문량 시각화 (결론 강조) ---
    orders['order_day_of_week'] = orders['order_purchase_timestamp'].dt.day_name()
    day_translation = {'Monday': '월요일', 'Tuesday': '화요일', 'Wednesday': '수요일', 'Thursday': '목요일', 'Friday': '금요일', 'Saturday': '토요일', 'Sunday': '일요일'}
    orders['order_day_of_week'] = orders['order_day_of_week'].replace(day_translation)
    daily_orders = orders.groupby('order_day_of_week')['order_id'].nunique().reindex(['월요일', '화요일', '수요일', '목요일', '금요일', '토요일', '일요일'])

    plt.figure(figsize=(12, 6))
    bars = daily_orders.plot(kind='bar', color=plt.cm.viridis(np.linspace(0, 1, len(daily_orders))))

    plt.title('요일별 주문량 패턴', fontsize=16)
    plt.xlabel('요일', fontsize=12)
    plt.ylabel('주문 수', fontsize=12)
    plt.xticks(rotation=0)

    # 1. 주초 주문 집중 강조
    for i in [0, 1]: # 월, 화
        bars.patches[i].set_edgecolor('red')
        bars.patches[i].set_linewidth(2)
    plt.text(0.5, 16500, '주초 주문 집중', ha='center', fontsize=12, bbox=dict(facecolor='white', alpha=0.5))

    # 2. 주말 주문 감소 강조
    for i in [5, 6]: # 토, 일
        bars.patches[i].set_edgecolor('blue')
        bars.patches[i].set_linewidth(2)
    plt.text(5.5, 10000, '주말 주문 감소', ha='center', fontsize=12, bbox=dict(facecolor='white', alpha=0.5))


    plt.tight_layout()
    daily_plot_path = 'olist_images/daily_orders_conclusion.png'
    plt.savefig(daily_plot_path)
    plt.close()
    
    print(f"결론 시각화 이미지가 다음 경로에 저장되었습니다:\n- {monthly_plot_path}\n- {daily_plot_path}")
    return monthly_plot_path, daily_plot_path

if __name__ == '__main__':
    # 폰트 설정
    plt.rcParams['font.family'] = 'AppleGothic'
    plt.rcParams['axes.unicode_minus'] = False
    
    visualize_conclusion()
