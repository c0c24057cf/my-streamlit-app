import pandas as pd
import streamlit as st
from pathlib import Path


TOKYO_WARDS = [
    "千代田区", "中央区", "港区", "新宿区",
    "文京区", "台東区", "墨田区", "江東区",
    "品川区", "目黒区", "大田区", "世田谷区",
    "渋谷区", "中野区", "杉並区", "豊島区",
    "北区", "荒川区", "板橋区", "練馬区",
    "足立区", "葛飾区", "江戸川区"
]

LAND_TYPE_MAP = {
    "住宅地": "住宅地",
    "宅地": "住宅地",
    "商業地": "商業地"
}

OUTLIER_METHODS = [
    "IQR法（1.5×IQR）",
    "上下1%",
    "除去しない"
]


@st.cache_data
def _read_source_data():
    file_path = (
        Path(__file__).resolve().parent.parent
        / "data"
        / "Tokyo_20212_20261.csv"
    )

    if not file_path.exists():
        raise FileNotFoundError(f"CSVファイルが見つかりません: {file_path}")

    try:
        df = pd.read_csv(file_path, encoding="cp932")
    except UnicodeDecodeError:
        df = pd.read_csv(file_path, encoding="utf-8-sig")

    required_columns = [
        "市区町村名",
        "地域",
        "種類",
        "取引時期",
        "建築年",
        "取引価格（総額）",
        "面積（㎡）"
    ]
    missing_columns = [column for column in required_columns if column not in df]
    if missing_columns:
        raise ValueError(f"CSVに必要な列がありません: {missing_columns}")

    df = df[df["市区町村名"].astype("string").str.strip().isin(TOKYO_WARDS)].copy()
    df["市区町村名"] = df["市区町村名"].astype("string").str.strip()
    df["地域"] = df["地域"].astype("string").str.strip()
    df["種類"] = df["種類"].astype("string").str.strip()
    df["取引年"] = pd.to_numeric(
        df["取引時期"].astype("string").str.extract(r"(\d{4})")[0],
        errors="coerce"
    )
    df["取引価格（総額）"] = pd.to_numeric(
        df["取引価格（総額）"].astype("string").str.replace(",", "", regex=False),
        errors="coerce"
    )
    df["面積（㎡）"] = pd.to_numeric(df["面積（㎡）"], errors="coerce")

    construction_year = pd.to_numeric(
        df["建築年"].astype("string").str.extract(r"(\d{4})")[0],
        errors="coerce"
    )
    df["築年数"] = df["取引年"] - construction_year

    return df


def load_data(
    land_type="住宅地",
    property_type="すべて",
    year_range=None,
    outlier_method="IQR法（1.5×IQR）"
):
    """Return Tokyo 23-ward transactions with shared filters applied."""
    if land_type not in LAND_TYPE_MAP:
        raise ValueError("地域区分は「住宅地」または「商業地」を指定してください")
    if outlier_method not in OUTLIER_METHODS:
        raise ValueError(f"外れ値の除去方法は次から指定してください: {OUTLIER_METHODS}")

    df = _read_source_data()
    df = df[
        (df["地域"] == LAND_TYPE_MAP[land_type])
        & df["取引価格（総額）"].notna()
        & (df["取引価格（総額）"] > 0)
        & df["取引年"].notna()
    ].copy()

    available_types = set(df["種類"].dropna().unique())
    if property_type != "すべて":
        if property_type not in available_types:
            raise ValueError(f"選択した物件種別がCSVにありません: {property_type}")
        df = df[df["種類"] == property_type].copy()

    if year_range is not None:
        start_year, end_year = year_range
        if start_year > end_year:
            raise ValueError("開始年は終了年以前を指定してください")
        df = df[df["取引年"].between(start_year, end_year)].copy()

    prices = df["取引価格（総額）"]
    if outlier_method == "IQR法（1.5×IQR）" and not df.empty:
        q1 = prices.quantile(0.25)
        q3 = prices.quantile(0.75)
        iqr = q3 - q1
        df = df[prices.between(q1 - 1.5 * iqr, q3 + 1.5 * iqr)].copy()
    elif outlier_method == "上下1%" and not df.empty:
        lower = prices.quantile(0.01)
        upper = prices.quantile(0.99)
        df = df[prices.between(lower, upper)].copy()

    return df.reset_index(drop=True)
