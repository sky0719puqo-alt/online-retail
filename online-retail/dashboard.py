import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from collections import Counter

# --- 페이지 설정 ---
st.set_page_config(
    page_title="Online Retail 대시보드",
    page_icon="🛍️",
    layout="wide",
)

# --- 데이터 로딩 및 전처리 ---
@st.cache_data
def load_and_preprocess_data():
    """
    데이터를 로드하고 eda.py와 동일한 전처리 단계를 적용합니다.
    - `Online_Retail.xlsx` 파일 로드
    - CustomerID 결측치 제거
    - 중복 행 제거
    - 데이터 타입 변환 (CustomerID, InvoiceDate)
    - TotalPrice 파생 변수 생성
    """
    try:
        # CSV 파일을 읽어옵니다.
        df = pd.read_csv("Olist/online_retail_II.csv")
    except FileNotFoundError:
        st.error("`Olist/online_retail_II.csv` 파일을 찾을 수 없습니다. 파일 경로를 확인해주세요.")
        return pd.DataFrame() # 빈 데이터프레임 반환

    # CustomerID가 없는 행 제거
    df.dropna(subset=['Customer ID'], inplace=True)

    # 중복된 행 제거
    df.drop_duplicates(inplace=True)

    # 데이터 타입 변환
    df['Customer ID'] = df['Customer ID'].astype(int)
    df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])

    # TotalPrice 파생 변수 생성
    df['TotalPrice'] = df['Quantity'] * df['Price']
    
    # 분석에 필요한 추가 시간 관련 변수 생성
    df['Year'] = df['InvoiceDate'].dt.year
    df['Month'] = df['InvoiceDate'].dt.month
    df['YearMonth'] = df['InvoiceDate'].dt.to_period('M').astype(str)
    df['Hour'] = df['InvoiceDate'].dt.hour
    df['DayOfWeek'] = df['InvoiceDate'].dt.day_name()
    
    return df

df = load_and_preprocess_data()

if df.empty:
    st.stop()

# --- 사이드바 ---
st.sidebar.title("메뉴")
page = st.sidebar.radio("페이지 선택", ["메인", "매출 분석", "고객 및 상품 분석", "사용자 행동 분석"])

# --- 사이드바 필터 ---
st.sidebar.header("필터")

# 연도 필터
selected_year = st.sidebar.selectbox(
    '연도 선택',
    options=['전체'] + sorted(df['Year'].unique(), reverse=True)
)

# 국가 필터
country_list = ['전체'] + df['Country'].unique().tolist()
selected_country = st.sidebar.selectbox(
    '국가 선택',
    options=country_list
)

# 필터링된 데이터 생성
filtered_df = df.copy()
if selected_year != '전체':
    filtered_df = filtered_df[filtered_df['Year'] == selected_year]
if selected_country != '전체':
    filtered_df = filtered_df[filtered_df['Country'] == selected_country]


# --- 메인 페이지 ---
if page == "메인":
    st.title("🛍️ Online Retail 데이터 분석 대시보드")
    st.markdown("### 데이터 개요")
    st.dataframe(filtered_df.head())

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("총 매출", f"${filtered_df['TotalPrice'].sum():,.2f}")
    col2.metric("총 주문 건수", f"{filtered_df['Invoice'].nunique():,}")
    col3.metric("총 고객 수", f"{filtered_df['Customer ID'].nunique():,}")
    col4.metric("총 판매 상품 종류", f"{filtered_df['StockCode'].nunique():,}")

    st.markdown("### 데이터 검색")
    search_col = st.radio("검색할 컬럼 선택", ('Description', 'Invoice'))
    search_term = st.text_input(f"{search_col}에서 검색할 키워드를 입력하세요.", "")

    if search_term:
        search_result_df = filtered_df[filtered_df[search_col].astype(str).str.contains(search_term, case=False, na=False)]
        st.write(f"**'{search_term}' 검색 결과:**")
        st.dataframe(search_result_df)


# --- 매출 분석 페이지 ---
elif page == "매출 분석":
    st.title("📈 매출 분석")
    st.markdown(f"**필터:** 연도: `{selected_year}` | 국가: `{selected_country}`")

    tabs = st.tabs(["월별 총 매출", "상위 10개국 매출"])

    with tabs[0]:
        st.subheader("월별 총 매출")
        monthly_sales = filtered_df.groupby('YearMonth')['TotalPrice'].sum().reset_index()
        fig = px.line(monthly_sales, x='YearMonth', y='TotalPrice', title='월별 총 매출',
                      labels={'YearMonth': '월', 'TotalPrice': '총 매출'}, markers=True)
        fig.update_layout(xaxis_title='월', yaxis_title='총 매출 (USD)')
        st.plotly_chart(fig, use_container_width=True)

        with st.expander("데이터 보기"):
            st.dataframe(monthly_sales)

    with tabs[1]:
        st.subheader("상위 10개국 매출")
        # 국가별 필터가 '전체'일 때만 이 차트를 의미있게 보여줌
        if selected_country == '전체':
            country_sales = df.groupby('Country')['TotalPrice'].sum().nlargest(10).reset_index()
            fig = px.bar(country_sales, x='Country', y='TotalPrice', title='상위 10개국 매출',
                         labels={'Country': '국가', 'TotalPrice': '총 매출'})
            st.plotly_chart(fig, use_container_width=True)
            
            with st.expander("데이터 보기"):
                st.dataframe(country_sales)
        else:
            st.info("국가를 '전체'로 선택해야 상위 10개국 매출을 볼 수 있습니다.")


# --- 고객 및 상품 분석 페이지 ---
elif page == "고객 및 상품 분석":
    st.title("👥 고객 및 상품 분석")
    st.markdown(f"**필터:** 연도: `{selected_year}` | 국가: `{selected_country}`")

    tabs = st.tabs(["상위 10개 상품 판매량", "상위 10명 고객 구매액"])

    with tabs[0]:
        st.subheader("상위 10개 상품 판매량")
        top_products = filtered_df.groupby('Description')['Quantity'].sum().nlargest(10).sort_values().reset_index()
        fig = px.bar(top_products, y='Description', x='Quantity', orientation='h',
                     title='상위 10개 상품 판매량', labels={'Description': '상품 설명', 'Quantity': '총 판매 수량'})
        st.plotly_chart(fig, use_container_width=True)

        with st.expander("데이터 보기"):
            st.dataframe(top_products)

    with tabs[1]:
        st.subheader("상위 10명 고객 구매액")
        top_customers = filtered_df.groupby('Customer ID')['TotalPrice'].sum().nlargest(10).sort_values(ascending=True).reset_index()
        top_customers['Customer ID'] = top_customers['Customer ID'].astype(str)
        fig = px.bar(top_customers, y='Customer ID', x='TotalPrice', orientation='h',
                     title='상위 10명 고객 구매액', labels={'Customer ID': '고객 ID', 'TotalPrice': '총 구매액'})
        st.plotly_chart(fig, use_container_width=True)

        with st.expander("데이터 보기"):
            st.dataframe(top_customers)


# --- 사용자 행동 분석 페이지 ---
elif page == "사용자 행동 분석":
    st.title("📊 사용자 행동 분석")
    st.markdown(f"**필터:** 연도: `{selected_year}` | 국가: `{selected_country}`")
    
    tabs = st.tabs(["시간/요일별 주문", "사용자 지표 (DAU/MAU/ARPU)", "고객 리텐션"])

    with tabs[0]:
        st.subheader("시간대별/요일별 주문 건수")

        # 시간대별
        hourly_orders = filtered_df.groupby('Hour')['Invoice'].nunique().reset_index()
        fig_hour = px.bar(hourly_orders, x='Hour', y='Invoice', title='시간대별 주문 건수',
                          labels={'Hour': '시간', 'Invoice': '주문 건수'})
        st.plotly_chart(fig_hour, use_container_width=True)

        # 요일별
        daily_orders = filtered_df.groupby('DayOfWeek')['Invoice'].nunique().reset_index()
        days_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        daily_orders['DayOfWeek'] = pd.Categorical(daily_orders['DayOfWeek'], categories=days_order, ordered=True)
        daily_orders = daily_orders.sort_values('DayOfWeek')
        fig_day = px.bar(daily_orders, x='DayOfWeek', y='Invoice', title='요일별 주문 건수',
                         labels={'DayOfWeek': '요일', 'Invoice': '주문 건수'})
        st.plotly_chart(fig_day, use_container_width=True)
        
        st.subheader("시간-요일별 주문 히트맵")
        hour_day_crosstab = pd.crosstab(filtered_df['Hour'], filtered_df['DayOfWeek'], values=filtered_df['Invoice'], aggfunc='nunique').fillna(0)
        hour_day_crosstab = hour_day_crosstab[days_order] # 요일 순서 정렬
        fig_heatmap = go.Figure(data=go.Heatmap(
            z=hour_day_crosstab.values,
            x=hour_day_crosstab.columns,
            y=hour_day_crosstab.index,
            colorscale='Viridis'))
        fig_heatmap.update_layout(title='시간-요일별 주문 히트맵', xaxis_title='요일', yaxis_title='시간')
        st.plotly_chart(fig_heatmap, use_container_width=True)
        
        with st.expander("데이터 보기"):
            st.dataframe(hour_day_crosstab)

    with tabs[1]:
        st.subheader("사용자 지표 (DAU, MAU, ARPU)")
        
        # 날짜 형식으로 변환
        df_user = filtered_df.copy()
        df_user['Date'] = df_user['InvoiceDate'].dt.date
        
        # DAU와 MAU 계산
        dau = df_user.groupby('Date')['Customer ID'].nunique().reset_index()
        mau = df_user.groupby('YearMonth')['Customer ID'].nunique().reset_index()
        
        # ARPU 계산
        monthly_revenue = df_user.groupby('YearMonth')['TotalPrice'].sum().reset_index()
        arpu_df = pd.merge(monthly_revenue, mau, on='YearMonth')
        arpu_df['ARPU'] = arpu_df['TotalPrice'] / arpu_df['Customer ID']

        # DAU vs MAU
        avg_dau = dau['Customer ID'].mean()
        avg_mau = mau['Customer ID'].mean()
        
        fig_dau_mau = go.Figure(data=[
            go.Bar(name='평균 DAU', x=['User Activity'], y=[avg_dau]),
            go.Bar(name='평균 MAU', x=['User Activity'], y=[avg_mau])
        ])
        fig_dau_mau.update_layout(title='평균 DAU vs MAU', yaxis_title='평균 사용자 수')
        st.plotly_chart(fig_dau_mau, use_container_width=True)

        # 월별 ARPU
        fig_arpu = go.Figure()
        fig_arpu.add_trace(go.Scatter(x=arpu_df['YearMonth'], y=arpu_df['ARPU'], mode='lines+markers', name='ARPU'))
        fig_arpu.update_layout(title='월별 가입자당 평균 매출 (ARPU)', xaxis_title='월', yaxis_title='ARPU (USD)')
        st.plotly_chart(fig_arpu, use_container_width=True)

        with st.expander("데이터 보기"):
            st.write("ARPU 데이터")
            st.dataframe(arpu_df)
            st.write("DAU 데이터 (샘플)")
            st.dataframe(dau.head())
            st.write("MAU 데이터")
            st.dataframe(mau)
            
    with tabs[2]:
        st.subheader("월단위 고객 리텐션")

        # 국가 필터가 적용된 경우 리텐션 계산 (필터된 df 사용)
        retention_df = filtered_df.copy()
        retention_df['InvoiceMonth'] = retention_df['InvoiceDate'].dt.to_period('M')
        retention_df['CohortMonth'] = retention_df.groupby('Customer ID')['InvoiceMonth'].transform('min')
        
        def calculate_retention(df):
            cohort_data = df.groupby(['CohortMonth', 'InvoiceMonth'])['Customer ID'].nunique().reset_index()
            cohort_data['PeriodNumber'] = (cohort_data['InvoiceMonth'] - cohort_data['CohortMonth']).apply(lambda x: x.n)
            cohort_pivot = cohort_data.pivot_table(index='CohortMonth', columns='PeriodNumber', values='Customer ID')
            
            cohort_size = cohort_pivot.iloc[:, 0]
            # cohort_size를 사용하여 나눗셈을 수행하되, 0으로 나누는 경우를 방지
            retention_matrix = cohort_pivot.divide(cohort_size, axis=0)
            
            # 첫 번째 열을 'Acquisition'으로 명명하고, 재방문율 대신 코호트 크기(고객 수)를 표시
            retention_matrix.iloc[:, 0] = cohort_size
            retention_matrix.rename(columns={0: 'Acquisition'}, inplace=True)
            return retention_matrix

        retention_matrix = calculate_retention(retention_df)
        
        # 히트맵 시각화를 위한 데이터 준비 (Acquisition 열 제외)
        retention_heatmap_data = retention_matrix.drop(columns=['Acquisition']).astype(float)

        fig_retention = go.Figure(data=go.Heatmap(
            z=retention_heatmap_data.values,
            x=[f'+{i}개월' for i in range(1, len(retention_heatmap_data.columns) + 1)],
            y=retention_heatmap_data.index.astype(str),
            colorscale='Viridis',
            text=retention_heatmap_data.applymap(lambda x: f'{x:.1%}' if not pd.isna(x) else ''),
            texttemplate="%{text}",
            showscale=False
        ))
        fig_retention.update_layout(
            title=f'월별 고객 리텐션 ({selected_country})',
            xaxis_title='코호트 이후 경과 개월',
            yaxis_title='고객 확보 월(코호트)'
        )
        st.plotly_chart(fig_retention, use_container_width=True)
        
        with st.expander("리텐션 데이터 테이블 보기"):
            st.markdown("""
            - **Acquisition**: 해당 월에 처음으로 구매한 고객의 수입니다.
            - **+N개월**: 첫 구매 이후 N개월이 지난 시점에 다시 구매한 고객의 비율(%)입니다.
            """)
            # 표시용 테이블: 비율을 퍼센트로 변환하고 Acquisition은 정수로 표시
            display_retention = retention_matrix.copy()
            for col in display_retention.columns:
                if col != 'Acquisition':
                    display_retention[col] = (display_retention[col] * 100).map('{:.1f}%'.format).replace('nan%', '')
            display_retention['Acquisition'] = display_retention['Acquisition'].astype(int)
            st.dataframe(display_retention)