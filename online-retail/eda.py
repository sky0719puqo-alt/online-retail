import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import io
import base64
import os

# Create directory for results if it doesn't exist
os.makedirs('online-retail', exist_ok=True)

# Load the dataset
try:
    df = pd.read_csv('Olist/online_retail_II.csv')
except FileNotFoundError:
    print("Error: 'Olist/online_retail_II.csv' not found. Make sure the file is in the 'Olist' directory.")
    exit()


# --- Start EDA ---

# 1. Basic Information
buffer = io.StringIO()
df.info(buf=buffer)
info_str = buffer.getvalue()

description = df.describe()

# 2. Missing Values
missing_values = df.isnull().sum()

# 3. Preprocessing
# Drop rows with missing CustomerID
df.dropna(subset=['Customer ID'], inplace=True)
# Convert Customer ID to integer
df['Customer ID'] = df['Customer ID'].astype(int)


# 4. Feature Engineering
# Calculate total price
df['TotalPrice'] = df['Quantity'] * df['Price']
# Convert InvoiceDate to datetime
df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])


# 5. Top 10 Customers by Total Price
top_10_customers = df.groupby('Customer ID')['TotalPrice'].sum().nlargest(10)

# 6. Top 10 Selling Products
top_10_products = df.groupby('Description')['Quantity'].sum().nlargest(10)

# 7. Monthly Sales
df['YearMonth'] = df['InvoiceDate'].dt.to_period('M')
monthly_sales = df.groupby('YearMonth')['TotalPrice'].sum()

# 8. DAU and MAU
df['Date'] = df['InvoiceDate'].dt.date
dau = df.groupby('Date')['Customer ID'].nunique()
mau = df.groupby('YearMonth')['Customer ID'].nunique()

# 9. Hour-Day Crosstab
df['Hour'] = df['InvoiceDate'].dt.hour
df['DayOfWeek'] = df['InvoiceDate'].dt.day_name()
hour_day_crosstab = pd.crosstab(df['Hour'], df['DayOfWeek'])
# Reorder columns for chronological day of week
days_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
# Some days might not be in the data, so filter for existing columns
ordered_days = [day for day in days_order if day in hour_day_crosstab.columns]
hour_day_crosstab = hour_day_crosstab[ordered_days]


# 10. Monthly Customer Retention
def get_cohort(df):
    df_copy = df.copy()
    df_copy['InvoiceMonth'] = df_copy['InvoiceDate'].dt.to_period('M')
    df_copy['CohortMonth'] = df_copy.groupby('Customer ID')['InvoiceMonth'].transform('min')
    return df_copy

def calculate_retention(df):
    cohort_data = df.groupby(['CohortMonth', 'InvoiceMonth'])['Customer ID'].nunique().reset_index()
    cohort_data['PeriodNumber'] = (cohort_data['InvoiceMonth'] - cohort_data['CohortMonth']).apply(lambda x: x.n)
    cohort_pivot = cohort_data.pivot_table(index='CohortMonth', columns='PeriodNumber', values='Customer ID')
    
    cohort_size = cohort_pivot.iloc[:, 0]
    retention_matrix = cohort_pivot.divide(cohort_size, axis=0)
    
    # The first column (period 0) is the acquisition, which should be 100%
    # But for the table, we show the raw number of acquired customers.
    retention_matrix.iloc[:, 0] = cohort_size
    retention_matrix.rename(columns={0: 'Acquisition'}, inplace=True)
    
    # acquisition_cohort is just the first column of the pivot table
    acquisition_cohort = cohort_size.to_frame('Acquisition')
    
    return retention_matrix, acquisition_cohort

df_cohort = get_cohort(df)
retention_matrix, acquisition_cohort = calculate_retention(df_cohort)


# --- Generate Plots ---
# Set default font for Korean
try:
    plt.rcParams['font.family'] = 'AppleGothic'
    plt.rcParams['axes.unicode_minus'] = False
except:
    print("AppleGothic font not found. Please install it for Korean characters in plots.")
    # Fallback to a default font if AppleGothic is not available
    plt.rcParams['font.family'] = 'sans-serif'


# Plot 1: Monthly Sales
plt.figure(figsize=(12, 6))
monthly_sales.plot(kind='bar')
plt.title('월별 총 매출')
plt.xlabel('월')
plt.ylabel('총 매출')
plt.xticks(rotation=45)
buf1 = io.BytesIO()
plt.savefig(buf1, format='png')
buf1.seek(0)
plot1_base64 = base64.b64encode(buf1.read()).decode('utf-8')
plt.close()


# Plot 2: Top 10 Selling Products
plt.figure(figsize=(12, 6))
top_10_products.plot(kind='bar')
plt.title('가장 많이 팔린 상위 10개 제품')
plt.xlabel('제품 설명')
plt.ylabel('총 판매 수량')
plt.xticks(rotation=45)
buf2 = io.BytesIO()
plt.savefig(buf2, format='png')
buf2.seek(0)
plot2_base64 = base64.b64encode(buf2.read()).decode('utf-8')
plt.close()

# Plot 3: MAU
plt.figure(figsize=(12, 6))
mau.plot(kind='bar')
plt.title('월별 활성 사용자 수 (MAU)')
plt.xlabel('월')
plt.ylabel('사용자 수')
plt.xticks(rotation=45)
buf3 = io.BytesIO()
plt.savefig(buf3, format='png')
buf3.seek(0)
plot3_base64 = base64.b64encode(buf3.read()).decode('utf-8')
plt.close()

# Plot 4: Hour-Day Heatmap
plt.figure(figsize=(12, 8))
sns.heatmap(hour_day_crosstab, cmap='viridis', annot=True, fmt='d')
plt.title('시간-요일별 구매 빈도')
plt.xlabel('요일')
plt.ylabel('시간')
buf4 = io.BytesIO()
plt.savefig(buf4, format='png')
buf4.seek(0)
plot4_base64 = base64.b64encode(buf4.read()).decode('utf-8')
plt.close()

# Plot 5: Retention Heatmap
plt.figure(figsize=(14, 9))
# Create a heatmap-friendly version of the retention matrix (percentages only)
retention_heatmap_data = retention_matrix.drop(columns=['Acquisition']).copy()
# Fill NaN with a value that indicates no data, maybe -1, and use a specific color for it
retention_heatmap_data.fillna(-1, inplace=True)
sns.heatmap(retention_heatmap_data, annot=True, fmt='.1%', cmap='viridis', vmin=0, vmax=retention_heatmap_data[retention_heatmap_data > 0].max().max())
plt.title('월별 구매 고객 리텐션')
plt.xlabel('코호트 이후 개월 수')
plt.ylabel('코호트 월')
buf5 = io.BytesIO()
plt.savefig(buf5, format='png')
buf5.seek(0)
plot5_base64 = base64.b64encode(buf5.read()).decode('utf-8')
plt.close()


# --- Generate Markdown Report ---
with open('online-retail/eda_results.md', 'w') as f:
    f.write("# 온라인 소매 데이터 EDA 결과\n\n")
    
    f.write("## 1. 데이터 기본 정보\n\n")
    f.write("```\n")
    f.write(info_str)
    f.write("\n```\n\n")
    
    f.write("## 2. 데이터 통계 요약\n\n")
    f.write(description.to_markdown())
    f.write("\n\n")
    
    f.write("## 3. 결측치 확인\n\n")
    f.write(missing_values.to_frame('결측치 수').to_markdown())
    f.write("\n\n")

    f.write("## 4. 상위 10명 고객 (총 구매액 기준)\n\n")
    f.write(top_10_customers.to_frame('총 구매액').to_markdown())
    f.write("\n\n")

    f.write("## 5. 가장 많이 팔린 상위 10개 제품\n\n")
    f.write(top_10_products.to_frame('총 판매 수량').to_markdown())
    f.write("\n\n")
    
    f.write("## 6. 월별 총 매출\n\n")
    f.write(f"![월별 총 매출](data:image/png;base64,{plot1_base64})\n\n")
    
    f.write("## 7. 가장 많이 팔린 상위 10개 제품 (시각화)\n\n")
    f.write(f"![가장 많이 팔린 상위 10개 제품](data:image/png;base64,{plot2_base64})\n\n")

    f.write("## 8. DAU/MAU\n\n")
    f.write("### 일별 활성 사용자 수 (DAU) - 샘플\n")
    f.write(dau.head(10).to_frame('사용자 수').to_markdown())
    f.write("\n\n")
    f.write("### 월별 활성 사용자 수 (MAU)\n")
    f.write(mau.to_frame('사용자 수').to_markdown())
    f.write("\n\n")
    f.write("### MAU 시각화\n")
    f.write(f"![월별 활성 사용자 수 (MAU)](data:image/png;base64,{plot3_base64})\n\n")

    f.write("## 9. 시간-요일 교차 분석\n\n")
    f.write("### 시간-요일 교차표\n")
    f.write(hour_day_crosstab.to_markdown())
    f.write("\n\n")
    f.write("### 시간-요일 히트맵\n")
    f.write(f"![시간-요일 히트맵](data:image/png;base64,{plot4_base64})\n\n")

    f.write("## 10. 월별 구매 고객 리텐션 분석\n\n")
    f.write("### 첫달 코호트 (Acquisition)\n")
    f.write("각 월별로 처음 구매한 고객의 수입니다.\n\n")
    f.write(acquisition_cohort.to_markdown())
    f.write("\n\n")
    f.write("### 리텐션 테이블\n")
    f.write("각 코호트의 월별 재방문율입니다. 'Acquisition' 열은 해당 월에 확보된 총 고객 수를 나타냅니다.\n\n")
    # Format the retention matrix for markdown output
    retention_matrix_md = retention_matrix.copy()
    retention_matrix_md['Acquisition'] = retention_matrix_md['Acquisition'].astype(int)
    for col in retention_matrix_md.columns:
        if col != 'Acquisition':
            retention_matrix_md[col] = (retention_matrix_md[col] * 100).map('{:.1f}%'.format).replace('nan%', '')
    f.write(retention_matrix_md.to_markdown())
    f.write("\n\n")
    f.write("### 리텐션 히트맵\n")
    f.write(f"![월별 구매 고객 리텐션](data:image/png;base64,{plot5_base64})\n\n")


print("EDA results saved to online-retail/eda_results.md")