"""마음지도 대시보드 함수 (분석 담당: 윤하민)
데이터: merged.csv (시도, 시군구, 연도, 우울감 경험률, 1인가구 비율, 독거노인가구 비율, 스트레스 인지율 ...)
"""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def load_data(path="merged.csv"):
    """CSV 파일 경로 -> 데이터프레임 (UTF-8)"""
    return pd.read_csv(path, encoding="utf-8")


def filter_data(df, sido_list, year, ratio_range):
    """데이터, 고른 시도 목록, 연도, (1인가구 비율 최소, 최대) -> 조건에 맞는 행만 남긴 데이터"""
    lo, hi = ratio_range
    mask = (
        df["시도"].isin(sido_list)
        & (df["연도"] == year)
        & df["1인가구 비율"].between(lo, hi)
    )
    return df[mask]


def kpi(df):
    """필터된 데이터 -> (평균 우울감 경험률, 평균 1인가구 비율, 1인가구-우울감 상관계수)"""
    if len(df) == 0:
        return 0, 0, 0
    avg_dep = round(df["우울감 경험률"].mean(), 2)
    avg_single = round(df["1인가구 비율"].mean(), 2)
    # 행이 1개거나 값이 모두 같으면 상관계수를 계산할 수 없으므로 0으로 둔다
    corr = df["1인가구 비율"].corr(df["우울감 경험률"])
    corr = 0 if pd.isna(corr) else round(corr, 2)
    return avg_dep, avg_single, corr


def chart_sido_bar(df):
    """필터된 데이터 -> 시도별 평균 우울감 경험률 막대그래프 (근거 1)"""
    g = df.groupby("시도", as_index=False)["우울감 경험률"].mean().sort_values("우울감 경험률", ascending=False)
    fig = px.bar(g, x="시도", y="우울감 경험률", title="시도별 평균 우울감 경험률 (%)")
    fig.update_layout(xaxis_title="", yaxis_title="평균 우울감 경험률 (%)")
    return fig


def chart_scatter(df):
    """필터된 데이터 -> 1인가구 비율과 우울감 경험률 산점도 (근거 2)"""
    fig = px.scatter(df, x="1인가구 비율", y="우울감 경험률", hover_data=["시도", "시군구"],
                     title="1인가구 비율과 우울감 경험률")
    fig.update_layout(xaxis_title="1인가구 비율 (%)", yaxis_title="우울감 경험률 (%)")
    return fig


def chart_corr_bar(df):
    """필터된 데이터 -> 요인별 우울감과의 상관계수 막대그래프 (근거 3)"""
    cols = ["1인가구 비율", "독거노인가구 비율", "스트레스 인지율"]
    vals = [0 if len(df) < 2 or pd.isna(df[c].corr(df["우울감 경험률"])) else round(df[c].corr(df["우울감 경험률"]), 2) for c in cols]
    fig = go.Figure(go.Bar(x=cols, y=vals, text=vals, textposition="outside"))
    fig.update_layout(title="우울감 경험률과의 상관계수", yaxis_title="상관계수", yaxis_range=[-1, 1])
    return fig
