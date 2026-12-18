
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils.display import price_column_config, price_in_man, style_price_figure
from utils.filters import render_analysis_filters


st.set_page_config(
    page_title="東京23区不動産分析",
    page_icon="📈",
    layout="wide"
)

st.title("東京23区不動産価格分析")
df = render_analysis_filters()


# 年・四半期の抽出
period = df["取引時期"].astype(str)

df["年"] = pd.to_numeric(
    period.str.extract(r"(\d{4})")[0],
    errors="coerce"
)

df["四半期番号"] = pd.to_numeric(
    period.str.extract(r"第([1-4１-４])四半期")[0]
    .str.translate(str.maketrans("１２３４", "1234")),
    errors="coerce"
)

missing_quarter = df["四半期番号"].isna()

df.loc[missing_quarter, "四半期番号"] = pd.to_numeric(
    period[missing_quarter].str.extract(r"([1-4１-４])四半期")[0]
    .str.translate(str.maketrans("１２３４", "1234")),
    errors="coerce"
)


# グラフの軸表示を統一する関数

def format_price_axes(fig):
    fig.update_xaxes(
        tickfont=dict(size=15)
    )

    fig.update_yaxes(
        tickfont=dict(size=15),
        tickformat=",.0f",
        ticksuffix="万円",
        exponentformat="none",
        separatethousands=True
    )

    return fig



# ==========================
# 区ごとの価格比較
# ==========================

st.subheader("区ごとの価格比較")

ward_avg = (
    df.groupby("市区町村名")["取引価格（総額）"]
    .mean()
    .map(price_in_man)
    .round(1)
    .rename("平均取引価格（万円）")
    .reset_index()
    .sort_values("平均取引価格（万円）", ascending=False)
)

fig1 = go.Figure(
    go.Bar(
        x=ward_avg["市区町村名"],
        y=ward_avg["平均取引価格（万円）"],
        name="平均取引価格"
    )
)

style_price_figure(fig1, x_title="区名")
format_price_axes(fig1)

st.plotly_chart(fig1, width="stretch")

st.dataframe(
    ward_avg,
    width="stretch",
    hide_index=True,
    column_config=price_column_config("平均取引価格（万円）")
)


# ==========================
# 年別の価格変化
# ==========================

st.divider()
st.subheader("年別の価格変化（全体平均）")

year_avg = (
    df.dropna(subset=["年"])
    .groupby("年")["取引価格（総額）"]
    .mean()
    .map(price_in_man)
    .round(1)
    .rename("平均取引価格（万円）")
    .reset_index()
    .sort_values("年")
)

year_avg["年"] = year_avg["年"].astype(int).astype(str)

fig2 = go.Figure(
    go.Scatter(
        x=year_avg["年"],
        y=year_avg["平均取引価格（万円）"],
        mode="lines+markers",
        name="平均取引価格"
    )
)

style_price_figure(fig2, x_title="年")
format_price_axes(fig2)

st.plotly_chart(fig2, width="stretch")

st.dataframe(
    year_avg,
    width="stretch",
    hide_index=True,
    column_config=price_column_config("平均取引価格（万円）")
)


# ==========================
# 四半期別の価格変化
# ==========================

st.divider()
st.subheader("四半期別の価格変化（全体平均）")

quarter_avg = (
    df.dropna(subset=["年", "四半期番号"])
    .groupby(["年", "四半期番号"])["取引価格（総額）"]
    .mean()
    .map(price_in_man)
    .round(1)
    .rename("平均取引価格（万円）")
    .reset_index()
    .sort_values(["年", "四半期番号"])
)

quarter_avg["時期"] = (
    quarter_avg["年"].astype(int).astype(str)
    + "年第"
    + quarter_avg["四半期番号"].astype(int).astype(str)
    + "四半期"
)

fig3 = go.Figure(
    go.Scatter(
        x=quarter_avg["時期"],
        y=quarter_avg["平均取引価格（万円）"],
        mode="lines+markers",
        marker={"size": 7},
        name="平均取引価格"
    )
)

style_price_figure(fig3, x_title="時期")
format_price_axes(fig3)

st.plotly_chart(fig3, width="stretch")

st.dataframe(
    quarter_avg[["時期", "平均取引価格（万円）"]],
    width="stretch",
    hide_index=True,
    column_config=price_column_config("平均取引価格（万円）")
)
