# Olist 데이터셋 EDA 결과

## 1. 데이터셋 기본 정보

### customers 데이터셋
- **형태 (행, 열):** (99441, 5)
- **데이터 타입 및 결측치:**
```
<class 'pandas.core.frame.DataFrame'>
RangeIndex: 99441 entries, 0 to 99440
Data columns (total 5 columns):
 #   Column                    Non-Null Count  Dtype 
---  ------                    --------------  ----- 
 0   customer_id               99441 non-null  object
 1   customer_unique_id        99441 non-null  object
 2   customer_zip_code_prefix  99441 non-null  int64 
 3   customer_city             99441 non-null  object
 4   customer_state            99441 non-null  object
dtypes: int64(1), object(4)
memory usage: 3.8+ MB

```

### geolocation 데이터셋
- **형태 (행, 열):** (1000163, 5)
- **데이터 타입 및 결측치:**
```
<class 'pandas.core.frame.DataFrame'>
RangeIndex: 1000163 entries, 0 to 1000162
Data columns (total 5 columns):
 #   Column                       Non-Null Count    Dtype  
---  ------                       --------------    -----  
 0   geolocation_zip_code_prefix  1000163 non-null  int64  
 1   geolocation_lat              1000163 non-null  float64
 2   geolocation_lng              1000163 non-null  float64
 3   geolocation_city             1000163 non-null  object 
 4   geolocation_state            1000163 non-null  object 
dtypes: float64(2), int64(1), object(2)
memory usage: 38.2+ MB

```

### order_items 데이터셋
- **형태 (행, 열):** (112650, 7)
- **데이터 타입 및 결측치:**
```
<class 'pandas.core.frame.DataFrame'>
RangeIndex: 112650 entries, 0 to 112649
Data columns (total 7 columns):
 #   Column               Non-Null Count   Dtype  
---  ------               --------------   -----  
 0   order_id             112650 non-null  object 
 1   order_item_id        112650 non-null  int64  
 2   product_id           112650 non-null  object 
 3   seller_id            112650 non-null  object 
 4   shipping_limit_date  112650 non-null  object 
 5   price                112650 non-null  float64
 6   freight_value        112650 non-null  float64
dtypes: float64(2), int64(1), object(4)
memory usage: 6.0+ MB

```

### order_payments 데이터셋
- **형태 (행, 열):** (103886, 5)
- **데이터 타입 및 결측치:**
```
<class 'pandas.core.frame.DataFrame'>
RangeIndex: 103886 entries, 0 to 103885
Data columns (total 5 columns):
 #   Column                Non-Null Count   Dtype  
---  ------                --------------   -----  
 0   order_id              103886 non-null  object 
 1   payment_sequential    103886 non-null  int64  
 2   payment_type          103886 non-null  object 
 3   payment_installments  103886 non-null  int64  
 4   payment_value         103886 non-null  float64
dtypes: float64(1), int64(2), object(2)
memory usage: 4.0+ MB

```

### order_reviews 데이터셋
- **형태 (행, 열):** (99224, 7)
- **데이터 타입 및 결측치:**
```
<class 'pandas.core.frame.DataFrame'>
RangeIndex: 99224 entries, 0 to 99223
Data columns (total 7 columns):
 #   Column                   Non-Null Count  Dtype 
---  ------                   --------------  ----- 
 0   review_id                99224 non-null  object
 1   order_id                 99224 non-null  object
 2   review_score             99224 non-null  int64 
 3   review_comment_title     11568 non-null  object
 4   review_comment_message   40977 non-null  object
 5   review_creation_date     99224 non-null  object
 6   review_answer_timestamp  99224 non-null  object
dtypes: int64(1), object(6)
memory usage: 5.3+ MB

```

### orders 데이터셋
- **형태 (행, 열):** (99441, 8)
- **데이터 타입 및 결측치:**
```
<class 'pandas.core.frame.DataFrame'>
RangeIndex: 99441 entries, 0 to 99440
Data columns (total 8 columns):
 #   Column                         Non-Null Count  Dtype 
---  ------                         --------------  ----- 
 0   order_id                       99441 non-null  object
 1   customer_id                    99441 non-null  object
 2   order_status                   99441 non-null  object
 3   order_purchase_timestamp       99441 non-null  object
 4   order_approved_at              99281 non-null  object
 5   order_delivered_carrier_date   97658 non-null  object
 6   order_delivered_customer_date  96476 non-null  object
 7   order_estimated_delivery_date  99441 non-null  object
dtypes: object(8)
memory usage: 6.1+ MB

```

### products 데이터셋
- **형태 (행, 열):** (32951, 9)
- **데이터 타입 및 결측치:**
```
<class 'pandas.core.frame.DataFrame'>
RangeIndex: 32951 entries, 0 to 32950
Data columns (total 9 columns):
 #   Column                      Non-Null Count  Dtype  
---  ------                      --------------  -----  
 0   product_id                  32951 non-null  object 
 1   product_category_name       32341 non-null  object 
 2   product_name_lenght         32341 non-null  float64
 3   product_description_lenght  32341 non-null  float64
 4   product_photos_qty          32341 non-null  float64
 5   product_weight_g            32949 non-null  float64
 6   product_length_cm           32949 non-null  float64
 7   product_height_cm           32949 non-null  float64
 8   product_width_cm            32949 non-null  float64
dtypes: float64(7), object(2)
memory usage: 2.3+ MB

```

### sellers 데이터셋
- **형태 (행, 열):** (3095, 4)
- **데이터 타입 및 결측치:**
```
<class 'pandas.core.frame.DataFrame'>
RangeIndex: 3095 entries, 0 to 3094
Data columns (total 4 columns):
 #   Column                  Non-Null Count  Dtype 
---  ------                  --------------  ----- 
 0   seller_id               3095 non-null   object
 1   seller_zip_code_prefix  3095 non-null   int64 
 2   seller_city             3095 non-null   object
 3   seller_state            3095 non-null   object
dtypes: int64(1), object(3)
memory usage: 96.8+ KB

```

### category_name_translation 데이터셋
- **형태 (행, 열):** (71, 2)
- **데이터 타입 및 결측치:**
```
<class 'pandas.core.frame.DataFrame'>
RangeIndex: 71 entries, 0 to 70
Data columns (total 2 columns):
 #   Column                         Non-Null Count  Dtype 
---  ------                         --------------  ----- 
 0   product_category_name          71 non-null     object
 1   product_category_name_english  71 non-null     object
dtypes: object(2)
memory usage: 1.2+ KB

```

## 2. 주문이 가장 많은 지역 분석

### 상위 10개 도시 (주문 수 기준)
| customer_city   |   count |
|:----------------|--------:|
| 상파울루            |   18875 |
| 리우데자네이루         |    8311 |
| 벨루오리존치          |    3299 |
| 브라질리아           |    2500 |
| 쿠리치바            |    1827 |
| 캄피나스            |    1757 |
| 포르투알레그리         |    1675 |
| 사우바도르           |    1544 |
| 과룰류스            |    1415 |
| 상베르나르두두캄푸       |    1131 |

### 상위 10개 주 (주문 수 기준)
| customer_state   |   count |
|:-----------------|--------:|
| SP               |   50265 |
| RJ               |   15518 |
| MG               |   13819 |
| RS               |    6573 |
| PR               |    6043 |
| SC               |    4345 |
| BA               |    4091 |
| DF               |    2516 |
| GO               |    2466 |
| ES               |    2360 |

![상위 10개 도시별 주문 수](olist_images/top_10_cities.png)

## 3. 월별/요일별 주문량 분석

![월별 주문 수](olist_images/monthly_orders.png)

월별 주문량 데이터:
| order_month   |   order_id |
|:--------------|-----------:|
| 2016-09       |          4 |
| 2016-10       |        324 |
| 2016-12       |          1 |
| 2017-01       |        800 |
| 2017-02       |       1780 |
| 2017-03       |       2682 |
| 2017-04       |       2404 |
| 2017-05       |       3700 |
| 2017-06       |       3245 |
| 2017-07       |       4026 |
| 2017-08       |       4331 |
| 2017-09       |       4285 |
| 2017-10       |       4631 |
| 2017-11       |       7544 |
| 2017-12       |       5673 |
| 2018-01       |       7269 |
| 2018-02       |       6728 |
| 2018-03       |       7211 |
| 2018-04       |       6939 |
| 2018-05       |       6873 |
| 2018-06       |       6167 |
| 2018-07       |       6292 |
| 2018-08       |       6512 |
| 2018-09       |         16 |
| 2018-10       |          4 |

![요일별 주문 수](olist_images/daily_orders.png)

요일별 주문량 데이터:
| order_day_of_week   |   order_id |
|:--------------------|-----------:|
| 월요일                 |      16196 |
| 화요일                 |      15963 |
| 수요일                 |      15552 |
| 목요일                 |      14761 |
| 금요일                 |      14122 |
| 토요일                 |      10887 |
| 일요일                 |      11960 |

## 4. 고객 평점 분석

리뷰 점수 분포:
|   review_score |   count |
|---------------:|--------:|
|              1 |   15428 |
|              2 |    4162 |
|              3 |    9894 |
|              4 |   22319 |
|              5 |   66343 |

![리뷰 점수 분포](olist_images/review_scores.png)

## 5. 판매 상품 카테고리 분석

### 상위 10개 상품 카테고리
| product_category_name_english   |   count |
|:--------------------------------|--------:|
| 침구/욕실/테이블                       |   11988 |
| 건강/미용                           |   10032 |
| 스포츠/레저                          |    9004 |
| 가구/장식                           |    8832 |
| 컴퓨터/액세서리                        |    8150 |
| 생활용품                            |    7380 |
| 시계/선물                           |    6213 |
| 전화                              |    4726 |
| 정원용품                            |    4590 |
| 자동차                             |    4400 |

![상위 10개 상품 카테고리](olist_images/top_10_categories.png)

