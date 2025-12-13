
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
import platform

# ==================================
# 한글 폰트 설정
# ==================================
try:
    if platform.system() == 'Windows':
        font_family = 'Malgun Gothic'
    elif platform.system() == 'Darwin': # macOS
        font_family = 'AppleGothic'
    else: # Linux
        # 기본 sans-serif 폰트 사용
        font_family = 'sans-serif'
except Exception as e:
    font_family = 'sans-serif'


def load_data():
    """데이터를 로드하고 기본 전처리를 수행합니다."""
    try:
        df = pd.read_csv('Olist/online_retail_II.csv')
    except FileNotFoundError:
        st.error("오류: 'Olist/online_retail_II.csv' 파일을 찾을 수 없습니다. 파일이 'Olist' 디렉토리에 있는지 확인하세요.")
        return None

    # CustomerID 결측치 제거 및 타입 변환
    df.dropna(subset=['Customer ID'], inplace=True)
    df['Customer ID'] = df['Customer ID'].astype(int)

    # TotalPrice 계산
    df['TotalPrice'] = df['Quantity'] * df['Price']
    # InvoiceDate를 datetime으로 변환
    df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
    
    return df

def main():
    """Streamlit 대시보드의 메인 함수입니다."""
    st.set_page_config(layout="wide")
    st.title("온라인 소매 데이터 대시보드")

    df = load_data()

    if df is not None:
        # ==================================
        # 사이드바 필터
        # ==================================
        st.sidebar.header("필터")
        
        # 날짜 범위 필터
        min_date = df['InvoiceDate'].min().date()
        max_date = df['InvoiceDate'].max().date()
        start_date, end_date = st.sidebar.date_input(
            "날짜 범위 선택",
            [min_date, max_date],
            min_value=min_date,
            max_value=max_date
        )
        
        # 날짜 필터 적용
        mask = (df['InvoiceDate'].dt.date >= start_date) & (df['InvoiceDate'].dt.date <= end_date)
        filtered_df = df.loc[mask]

        # 국가 선택 필터
        all_countries = filtered_df['Country'].unique()
        selected_countries = st.sidebar.multiselect(
            "국가 선택",
            all_countries,
            default=filtered_df['Country'].value_counts().nlargest(5).index.tolist() # 상위 5개 국가 기본 선택
        )

        if selected_countries:
            filtered_df = filtered_df[filtered_df['Country'].isin(selected_countries)]
        
        if filtered_df.empty:
            st.warning("선택한 조건에 해당하는 데이터가 없습니다.")
            return

        # ==================================
        # 데이터 개요
        # ==================================
        st.header("데이터 개요")
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("총 매출", f"${filtered_df['TotalPrice'].sum():,.0f}")
        col2.metric("총 주문 건수", f"{filtered_df['Invoice'].nunique():,}")
        col3.metric("총 고객 수", f"{filtered_df['Customer ID'].nunique():,}")
        col4.metric("총 판매 상품 종류", f"{filtered_df['Description'].nunique():,}")

        st.dataframe(filtered_df.head())

        # ==================================
        # 시각화
        # ==================================
        st.header("데이터 시각화")

        # 월별 매출
        filtered_df['YearMonth'] = filtered_df['InvoiceDate'].dt.to_period('M').astype(str)
        monthly_sales = filtered_df.groupby('YearMonth')['TotalPrice'].sum().reset_index()
        fig_monthly = px.bar(monthly_sales, x='YearMonth', y='TotalPrice', title='월별 총 매출')
        fig_monthly.update_layout(font_family=font_family)
        
        # 상위 10개 판매 제품
        top_10_products = filtered_df.groupby('Description')['Quantity'].sum().nlargest(10).reset_index()
        fig_products = px.bar(top_10_products, x='Quantity', y='Description', orientation='h', title='가장 많이 팔린 상위 10개 제품')
        fig_products.update_layout(yaxis={'categoryorder':'total ascending'}, font_family=font_family)

        # 두 차트를 나란히 표시
        col_chart1, col_chart2 = st.columns(2)
        with col_chart1:
            st.plotly_chart(fig_monthly, use_container_width=True)
        with col_chart2:
            st.plotly_chart(fig_products, use_container_width=True)

        # 시간-요일 히트맵
        filtered_df['Hour'] = filtered_df['InvoiceDate'].dt.hour
        filtered_df['DayOfWeek'] = filtered_df['InvoiceDate'].dt.day_name()
        hour_day_crosstab = pd.crosstab(filtered_df['Hour'], filtered_df['DayOfWeek'])
        days_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        ordered_days = [day for day in days_order if day in hour_day_crosstab.columns]
        hour_day_crosstab = hour_day_crosstab[ordered_days]
        fig_heatmap = go.Figure(data=go.Heatmap(
            z=hour_day_crosstab.values,
            x=hour_day_crosstab.columns,
            y=hour_day_crosstab.index,
            colorscale='Viridis'
        ))
        fig_heatmap.update_layout(title='시간-요일별 구매 빈도', font_family=font_family)

        # 월별 활성 사용자 수 (MAU)
        filtered_df['YearMonth'] = filtered_df['InvoiceDate'].dt.to_period('M').astype(str)
        mau = filtered_df.groupby('YearMonth')['Customer ID'].nunique().reset_index()
        fig_mau = px.bar(mau, x='YearMonth', y='Customer ID', title='월별 활성 사용자 수 (MAU)')
        fig_mau.update_layout(font_family=font_family)

        col_chart3, col_chart4 = st.columns(2)
        with col_chart3:
            st.plotly_chart(fig_heatmap, use_container_width=True)
        with col_chart4:
            st.plotly_chart(fig_mau, use_container_width=True)
        

if __name__ == "__main__":
    main()
