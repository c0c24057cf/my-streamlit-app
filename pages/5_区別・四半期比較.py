import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils.display import (
    format_price,
    price_column_config,
    price_in_man,
    style_price_figure
)
from utils.filters import render_analysis_filters


st.set_page_config(
    page_title="区別・四半期比較",
    layout="wide"
)

st.title("東京23区 不動産価格分析")
df = render_analysis_filters()

period = df["取引時期"].astype(str)
df["年"] = pd.to_numeric(
    period.str.extract(r"(\d{4})")[0],
    errors="coerce"
)
df["四半期"] = pd.to_numeric(
    period.str.extract(r"第([1-4１-４])四半期")[0]
    .str.translate(str.maketrans("１２３４", "1234")),
    errors="coerce"
)
df = df.dropna(subset=["年", "四半期"]).copy()

if df.empty:
    st.warning("期間情報のある取引データがありません。")
    st.stop()

col1, col2, col3 = st.columns(3)
col1.metric("取引件数", f"{len(df):,}件")
col2.metric("対象の区", f"{df['市区町村名'].nunique()}区")
col3.metric(
    "平均取引価格",
    format_price(df["取引価格（総額）"].mean())
)

st.subheader("区ごとの価格比較")
ku_list = sorted(df["市区町村名"].unique())
selected_ku = st.selectbox("比較する区を選択してください", ku_list)
ku_data = df[df["市区町村名"] == selected_ku]

selected_average = ku_data["取引価格（総額）"].mean()
tokyo_average = df["取引価格（総額）"].mean()
comparison = pd.DataFrame({
    "区名": [selected_ku, "東京23区全体"],
    "平均取引価格（万円）": [
        round(price_in_man(selected_average), 1),
        round(price_in_man(tokyo_average), 1)
    ]
})

col1, col2 = st.columns(2)
col1.metric(f"{selected_ku}の平均価格", format_price(selected_average))
col2.metric("東京23区全体の平均価格", format_price(tokyo_average))

fig1 = go.Figure(
    go.Bar(
        x=comparison["区名"],
        y=comparison["平均取引価格（万円）"],
        text=comparison["平均取引価格（万円）"],
        texttemplate="%{text:,.1f}",
        textposition="outside",
        name="平均取引価格"
    )
)
style_price_figure(fig1, x_title="区名")
st.plotly_chart(fig1, width="stretch")

st.subheader("四半期別の価格推移")
tokyo_quarterly = (
    df.groupby(["年", "四半期"])["取引価格（総額）"]
    .mean()
    .map(price_in_man)
    .round(1)
    .rename("平均取引価格（万円）")
    .reset_index()
    .sort_values(["年", "四半期"])
)
selected_quarterly = (
    ku_data.groupby(["年", "四半期"])["取引価格（総額）"]
    .mean()
    .map(price_in_man)
    .round(1)
    .rename("平均取引価格（万円）")
    .reset_index()
    .sort_values(["年", "四半期"])
)

for quarterly_data in [tokyo_quarterly, selected_quarterly]:
    quarterly_data["時期"] = (
        quarterly_data["年"].astype(int).astype(str)
        + "年第"
        + quarterly_data["四半期"].astype(int).astype(str)
        + "四半期"
    )

fig2 = go.Figure()
fig2.add_trace(
    go.Scatter(
        x=tokyo_quarterly["時期"],
        y=tokyo_quarterly["平均取引価格（万円）"],
        mode="lines+markers",
        name="東京23区全体"
    )
)
fig2.add_trace(
    go.Scatter(
        x=selected_quarterly["時期"],
        y=selected_quarterly["平均取引価格（万円）"],
        mode="lines+markers",
        name=selected_ku
    )
)
style_price_figure(fig2, x_title="時期")
st.plotly_chart(fig2, width="stretch")
st.dataframe(
    tokyo_quarterly[["時期", "平均取引価格（万円）"]],
    width="stretch",
    hide_index=True,
    column_config=price_column_config("平均取引価格（万円）")
)
