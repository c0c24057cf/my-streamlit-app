import streamlit as st

from utils.data_loader import OUTLIER_METHODS, load_data


def render_analysis_filters():
    land_type = st.sidebar.selectbox(
        "地域（CSVの「地域」列）",
        ["住宅地", "商業地"],
        key="analysis_land_type"
    )

    options = load_data(land_type, outlier_method="除去しない")
    if options.empty:
        st.error(f"{land_type}の取引データがありません。")
        st.stop()

    property_types = sorted(options["種類"].dropna().unique().tolist())
    selected_type = st.sidebar.selectbox(
        "物件種別",
        ["すべて"] + property_types,
        key="analysis_property_type"
    )

    years = sorted(options["取引年"].dropna().astype(int).unique().tolist())
    period = st.sidebar.slider(
        "取引期間（年）",
        min_value=years[0],
        max_value=years[-1],
        value=(years[0], years[-1]),
        step=1,
        key="analysis_year_range"
    )
    outlier_method = st.sidebar.selectbox(
        "価格の外れ値処理",
        OUTLIER_METHODS,
        key="analysis_outlier_method"
    )

    data = load_data(
        land_type=land_type,
        property_type=selected_type,
        year_range=period,
        outlier_method=outlier_method
    )
    property_label = selected_type if selected_type != "すべて" else "すべて"
    outlier_label = {
        "IQR法（1.5×IQR）": "価格の四分位範囲の1.5倍を超える値を除外",
        "上下1%": "価格の下位1%・上位1%を除外",
        "除去しない": "外れ値を除外しない"
    }[outlier_method]
    st.caption(
        f"集計条件：{land_type}／物件種別 {property_label}／"
        f"{period[0]}～{period[1]}年／{outlier_label}。"
        "価格は万円単位で表示します。"
    )

    if data.empty:
        st.warning("選択した条件に該当する取引データがありません。")
        st.stop()

    return data
