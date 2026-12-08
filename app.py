"""마음지도 대시보드 v1 (B반)
질문: 1인가구 비율이 높은 시군구일수록 우울감 경험률도 높을까?
실행: streamlit run app.py
"""
from pathlib import Path

import pandas as pd
import streamlit as st

from dashboard_funcs import (
    chart_corr_bar,
    chart_scatter,
    chart_sido_bar,
    filter_data,
    kpi,
    load_data,
)

st.set_page_config(page_title="마음지도", page_icon="🗺️", layout="wide")


@st.cache_data
def get_data():
    return load_data(Path(__file__).parent / "merged.csv")


def one_line_conclusion(corr, n):
    """상관계수 크기에 맞춰 제목 아래 한 줄 결론을 만든다."""
    if n < 3:
        return "선택한 조건에 맞는 지역이 너무 적어 결론을 내기 어렵습니다."
    size = abs(corr)
    if size < 0.2:
        return f"선택한 지역에서는 1인가구 비율과 우울감 경험률이 거의 관계가 없습니다 (상관계수 {corr})."
    direction = "함께 높아지는" if corr > 0 else "반대로 움직이는"
    strength = "뚜렷하게" if size >= 0.5 else "어느 정도"
    return f"선택한 지역에서는 1인가구 비율과 우울감 경험률이 {strength} {direction} 경향이 있습니다 (상관계수 {corr})."


df = get_data()

# ---------------- 사이드바 필터 (필터는 한곳에)
st.sidebar.header("필터")
all_sido = sorted(df["시도"].unique())
sido_list = st.sidebar.multiselect("시도 선택", all_sido, default=all_sido)
years = sorted(df["연도"].unique(), reverse=True)
year = st.sidebar.selectbox("연도 선택", years, index=0)
rmin, rmax = float(df["1인가구 비율"].min()), float(df["1인가구 비율"].max())
ratio_range = st.sidebar.slider("1인가구 비율 범위 (%)", rmin, rmax, (rmin, rmax))

filtered = filter_data(df, sido_list, year, ratio_range)
avg_dep, avg_single, corr = kpi(filtered)

# ---------------- 제목 + 한 줄 결론
st.title("마음지도")
st.subheader("1인가구 비율이 높은 시군구일수록 우울감 경험률도 높을까?")

if len(filtered) == 0:
    st.warning("선택한 조건에 맞는 시군구가 없습니다. 왼쪽 필터를 넓혀 보세요.")
    st.stop()

st.info(one_line_conclusion(corr, len(filtered)))

# ---------------- KPI 3개 (중요한 숫자는 크게)
c1, c2, c3 = st.columns(3)
c1.metric("평균 우울감 경험률", f"{avg_dep}%")
c2.metric("평균 1인가구 비율", f"{avg_single}%")
c3.metric("1인가구–우울감 상관계수", f"{corr}")
st.caption(f"{year}년 · 시군구 {len(filtered)}개 기준")

# ---------------- 차트 (3개 이내)
st.plotly_chart(chart_sido_bar(filtered), width="stretch")
tab1, tab2 = st.tabs(["1인가구 비율과 우울감", "요인별 상관계수"])
with tab1:
    st.plotly_chart(chart_scatter(filtered), width="stretch")
with tab2:
    st.plotly_chart(chart_corr_bar(filtered), width="stretch")

# ---------------- 데이터 보기
with st.expander("데이터 보기"):
    st.dataframe(filtered, width="stretch")

st.caption("출처: 질병관리청 지역사회건강조사, 국가데이터처 인구총조사 (KOSIS, 2022~2024)")
