import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# 지니계수 계산 함수
def calculate_gini(array):
    """지니계수 산출: 0(완전 평등) ~ 1(완전 불평등)"""
    if len(array) == 0:
        return 0
    array = np.array(array, dtype=np.float64)
    array = np.sort(array)
    index = np.arange(1, len(array) + 1)
    n = len(array)
    return ((np.sum((2 * index - n - 1) * array)) / (n * np.sum(array)))

# 페이지 설정
st.set_page_config(page_title="주택 자산 양극화 분석기", layout="wide")

st.title("🏠 주택 자산 양극화 지수 (Gini Index) 대시보드")
st.info("💡 현재 데이터는 **샘플 데이터(서울 일부 구)**를 기반으로 하고 있습니다. 전체 데이터(1,500만 건) 분석을 원하시면 별도의 데이터 로딩이 필요합니다.")
st.markdown("""
이 대시보드는 국토교통부 공시가격 데이터를 바탕으로 지역별 자산 양극화 정도를 시각화합니다.
""")

# 데이터 로드
@st.cache_data
def load_data():
    file_path = "data/housing_sample.csv"
    df = pd.read_csv(file_path)
    # 공시가격 숫자형 변환
    df['공시가격'] = pd.to_numeric(df['공시가격'], errors='coerce')
    df = df.dropna(subset=['공시가격'])
    return df

try:
    df = load_data()
    
    # 사이드바 필터
    st.sidebar.header("🔍 필터 설정")
    sido_list = sorted(df['시도'].unique())
    selected_sido = st.sidebar.selectbox("시도 선택", sido_list)
    
    filtered_df = df[df['시도'] == selected_sido]
    sigungu_list = sorted(filtered_df['시군구'].unique())
    
    # 지역별 지표 계산
    stats = []
    for sigungu in sigungu_list:
        prices = filtered_df[filtered_df['시군구'] == sigungu]['공시가격'].values
        gini = calculate_gini(prices)
        mean_price = np.mean(prices)
        std_price = np.std(prices)
        count = len(prices)
        stats.append({
            '시군구': sigungu,
            '지니계수': gini,
            '평균 공시가격': mean_price,
            '표준편차': std_price,
            '주택 수': count
        })
    
    stats_df = pd.DataFrame(stats).sort_values('지니계수', ascending=False)
    # 인덱스를 1부터 시작하도록 변경
    stats_df.index = np.arange(1, len(stats_df) + 1)

    # 상단 요약 지표
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("선택 지역", selected_sido)
    with col2:
        top_gini_sigungu = stats_df.iloc[0]
        st.metric("최고 양극화 지역", top_gini_sigungu['시군구'], f"{top_gini_sigungu['지니계수']:.3f}")
    with col3:
        avg_gini = stats_df['지니계수'].mean()
        st.metric("평균 지니계수", f"{avg_gini:.3f}")

    # 차트 섹션
    tab1, tab2 = st.tabs(["📊 지역별 지표 비교", "📈 가격 분포 상세 분석"])
    
    with tab1:
        st.subheader(f"{selected_sido} 내 시군구별 지니계수")
        fig_gini = px.bar(stats_df, x='시군구', y='지니계수', color='지니계수',
                          title="지역별 자산 양극화 정도 (지니계수)",
                          color_continuous_scale='Reds')
        st.plotly_chart(fig_gini, use_container_width=True)
        
        st.subheader("평균 가격 vs 양극화 지수 상관관계")
        fig_scatter = px.scatter(stats_df, x='평균 공시가격', y='지니계수', 
                                 size='주택 수', hover_name='시군구', text='시군구',
                                 title="평균 가격과 양극화의 관계 (버블 크기: 주택 수)")
        st.plotly_chart(fig_scatter, use_container_width=True)

    with tab2:
        col_a, col_b = st.columns(2)
        with col_a:
            target_sigungu = st.selectbox("상세 분석 지역 선택", sigungu_list)
        
        detail_prices = filtered_df[filtered_df['시군구'] == target_sigungu]['공시가격']
        
        fig_hist = px.histogram(detail_prices, nbins=50, 
                                title=f"{target_sigungu} 주택 가격 분포",
                                labels={'value': '공시가격 (원)', 'count': '주택 수'},
                                color_discrete_sequence=['skyblue'])
        st.plotly_chart(fig_hist, use_container_width=True)
        
        # 로렌츠 곡선 (Lorenz Curve) 추가 시각화
        def get_lorenz_curve(prices):
            scaled_prices = np.sort(prices)
            lorenz = np.cumsum(scaled_prices) / np.sum(scaled_prices)
            lorenz = np.insert(lorenz, 0, 0)
            return lorenz

        lorenz = get_lorenz_curve(detail_prices.values)
        x_axis = np.linspace(0, 1, len(lorenz))
        
        fig_lorenz = go.Figure()
        fig_lorenz.add_trace(go.Scatter(x=x_axis, y=x_axis, name='완전 평등선', line=dict(dash='dash', color='grey')))
        fig_lorenz.add_trace(go.Scatter(x=x_axis, y=lorenz, name='로렌츠 곡선', fill='toself', fillcolor='rgba(135, 206, 235, 0.3)'))
        fig_lorenz.update_layout(title=f"{target_sigungu} 로렌츠 곡선 (곡선이 아래로 처질수록 불평등)",
                                 xaxis_title="누적 주택 비율", yaxis_title="누적 자산 비율")
        st.plotly_chart(fig_lorenz, use_container_width=True)

    st.dataframe(stats_df.style.format({'지니계수': '{:.3f}', '평균 공시가격': '{:,.0f}', '표준편차': '{:,.0f}'}))

except Exception as e:
    st.error(f"데이터를 불러오는 중 오류가 발생했습니다: {e}")
    st.info("데이터 파일 경로가 올바른지 확인해주세요.")
