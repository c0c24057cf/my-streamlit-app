import streamlit as st


def price_in_man(yen):
    return yen / 10000


def format_price(yen, decimals=1):
    return f"{price_in_man(yen):,.{decimals}f}万円"


def price_column_config(*columns):
    return {
        column: st.column_config.NumberColumn(format="%,.1f")
        for column in columns
    }


def style_price_figure(fig, x_title, y_title="平均取引価格（万円）"):
    fig.update_layout(
        height=450,
        margin={"l": 70, "r": 30, "t": 60, "b": 90}
    )
    fig.update_xaxes(
        title_text=x_title,
        tickangle=-45,
        tickfont={"size": 12},
        title_font={"size": 14}
    )
    fig.update_yaxes(
        title_text=y_title,
        tickformat=",.1f",
        tickfont={"size": 12},
        title_font={"size": 14}
    )
    fig.update_traces(
        hovertemplate="%{x}<br>%{y:,.1f}万円<extra>%{fullData.name}</extra>"
    )
    return fig
