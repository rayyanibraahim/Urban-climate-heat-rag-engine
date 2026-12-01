from __future__ import annotations

import os
from datetime import datetime
import pandas as pd
import altair as alt
import streamlit as st

# ---------------------------------------------------------
# 1. Page Configuration
# ---------------------------------------------------------
st.set_page_config(
    page_title="Al Khobar Heat Vulnerability & UHI Analysis",
    page_icon="🌡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------
# 2. Language Selector (Default: English)
# ---------------------------------------------------------
col_spacer, col_lang = st.columns([8, 2])
with col_lang:
    lang_choice = st.radio(
        label="Language / اللغة",
        options=["English", "العربية"],
        index=0,
        horizontal=True,
        label_visibility="collapsed",
    )

is_ar = lang_choice == "العربية"
lang_code = "ar" if is_ar else "en"

# ---------------------------------------------------------
# 3. Dynamic RTL / LTR Layout Alignment
# ---------------------------------------------------------
if is_ar:
    st.markdown(
        """
        <style>
        .stApp, .main, .block-container {
            direction: rtl;
            text-align: right;
        }
        section[data-testid="stSidebar"] {
            direction: rtl;
            text-align: right;
        }
        div[data-testid="stMetricValue"], div[data-testid="stMetricLabel"] {
            text-align: right;
            direction: rtl;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
else:
    st.markdown(
        """
        <style>
        .stApp, .main, .block-container {
            direction: ltr;
            text-align: left;
        }
        section[data-testid="stSidebar"] {
            direction: ltr;
            text-align: left;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------
# 4. Bilingual UI Dictionary
# ---------------------------------------------------------
TEXT = {
    "en": {
        "title": "🌡️ Al Khobar Heat Vulnerability & UHI Analysis",
        "subtitle": "Interactive platform powered by Microsoft Fabric data engineering & RAG queries",
        "sync_header": "🔄 Gold Layer Sync",
        "refresh_btn": "🔄 Refresh Data Now",
        "last_updated": "File Last Updated:",
        "filter_header": "🔍 Filter Data",
        "filter_uhi": "Urban Heat Island (UHI) Category:",
        "filter_btype": "Building Type (Top 15):",
        "all_opt": "All",
        "kpi_buildings": "Assessed Buildings",
        "kpi_mean_temp": "Mean Temp (°C)",
        "kpi_max_temp": "Max Temp (°C)",
        "kpi_mean_hvi": "Mean Vulnerability (HVI)",
        "chart_uhi": "📊 Buildings by UHI Category",
        "chart_streets": "🔥 Top 10 Streets by Heat Vulnerability (HVI)",
        "table_title": "🏢 Top Buildings by Heat Vulnerability",
        "col_btype": "Building Type",
        "col_street": "Street",
        "col_levels": "Levels",
        "col_mean_t": "Mean Temp (°C)",
        "col_max_t": "Max Temp (°C)",
        "col_uhi": "UHI Category",
        "col_hvi": "HVI Score",
        "not_recorded": "Not recorded",
        "rag_title": "🤖 Khobar Data Intelligence Assistant (RAG)",
        "rag_quick_label": "Quick Demo Questions:",
        "q1_btn": "🔥 Top Vulnerable Streets",
        "q2_btn": "🚨 Critical UHI Buildings",
        "q3_btn": "🌡️ Mean & Max Temperature",
        "q4_btn": "📋 Full Al Khobar Summary",
        "rag_input_label": "Or type your question here (e.g., Top 3 most vulnerable buildings? Hottest streets?)",
        "rag_placeholder": "Ask a question grounded in the Al Khobar Gold dataset...",
    },
    "ar": {
        "title": "🌡️ تحليل الضعف المناخي والجزر الحرارية في الخبر",
        "subtitle": "منصة تفاعلية مدعومة بهندسة البيانات في Microsoft Fabric واستعلامات RAG",
        "sync_header": "🔄 مزامنة طبقة الذهب",
        "refresh_btn": "🔄 تحديث البيانات الآن",
        "last_updated": "آخر تحديث للملف:",
        "filter_header": "🔍 تصفية البيانات",
        "filter_uhi": "فئة الجزيرة الحرارية (UHI):",
        "filter_btype": "نوع المبنى (أبرز 15 نوعاً):",
        "all_opt": "الكل",
        "kpi_buildings": "عدد المباني المُقيّمة",
        "kpi_mean_temp": "متوسط الحرارة (°C)",
        "kpi_max_temp": "أقصى حرارة مسجلة (°C)",
        "kpi_mean_hvi": "متوسط مؤشر الضعف (HVI)",
        "chart_uhi": "📊 توزيع المباني حسب فئة الجزيرة الحرارية",
        "chart_streets": "🔥 أعلى 10 شوارع في مؤشر الضعف الحراري",
        "table_title": "🏢 قائمة المباني الأعلى تعرضاً للضعف الحراري",
        "col_btype": "نوع المبنى",
        "col_street": "الشارع",
        "col_levels": "عدد الطوابق",
        "col_mean_t": "متوسط الحرارة (°C)",
        "col_max_t": "أقصى حرارة (°C)",
        "col_uhi": "فئة UHI",
        "col_hvi": "مؤشر الضعف (HVI)",
        "not_recorded": "غير مسجل",
        "rag_title": "🤖 المساعد الذكي للاستعلام عن بيانات الخبر (RAG)",
        "rag_quick_label": "أسئلة سريعة للعرض المباشر:",
        "q1_btn": "🔥 أعلى الشوارع حرارة وضعفاً",
        "q2_btn": "🚨 عدد المباني الحرجة",
        "q3_btn": "🌡️ متوسط وأقصى حرارة",
        "q4_btn": "📋 الملخص الشامل للخبر",
        "rag_input_label": "أو اكتب سؤالك هنا (مثال: أكثر 3 مباني تعرضاً للخطر الحراري؟ أعلى الشوارع؟)",
        "rag_placeholder": "اكتب استفسارك المستند إلى طبقة الذهب لبيانات الخبر...",
    },
}

T = TEXT[lang_code]

# ---------------------------------------------------------
# 5. Load Gold Dataset
# ---------------------------------------------------------
DATA_FILE = "khobar_buildings_gold.csv"


@st.cache_data
def load_gold_data(file_path: str) -> pd.DataFrame:
    df = pd.read_csv(file_path)
    df.columns = [c.strip() for c in df.columns]
    return df


def resolve_col(df: pd.DataFrame, candidates: list[str]):
    lower_map = {c.lower().replace(" ", "_"): c for c in df.columns}
    for cand in candidates:
        key = cand.lower().replace(" ", "_")
        if key in lower_map:
            return lower_map[key]
    for c in df.columns:
        c_norm = c.lower().replace(" ", "_")
        for cand in candidates:
            if cand.lower().replace(" ", "_") in c_norm:
                return c
    return None


if not os.path.exists(DATA_FILE):
    st.error(f"Dataset file `{DATA_FILE}` not found in the repository root.")
    st.stop()

df_raw = load_gold_data(DATA_FILE)

COL_BTYPE = resolve_col(df_raw, ["building_type", "building", "type", "Building Type"])
COL_STREET = resolve_col(df_raw, ["street", "addr_street", "addr:street", "street_name", "Street"])
COL_LEVELS = resolve_col(df_raw, ["levels", "building_levels", "building:levels", "floors", "Levels"])
COL_MEAN_T = resolve_col(df_raw, ["mean_temp", "temp_mean", "lst_mean", "avg_temp", "temperature_mean", "Mean Temp"])
COL_MAX_T = resolve_col(df_raw, ["max_temp", "temp_max", "lst_max", "temperature_max", "Max Temp"])
COL_UHI = resolve_col(df_raw, ["uhi_category", "uhi_class", "uhi", "category", "UHI Category"])
COL_HVI = resolve_col(df_raw, ["hvi_score", "hvi", "vulnerability_score", "heat_vulnerability", "HVI Score"])

for num_col in [COL_MEAN_T, COL_MAX_T, COL_HVI]:
    if num_col and num_col in df_raw.columns:
        df_raw[num_col] = pd.to_numeric(df_raw[num_col], errors="coerce")

# ---------------------------------------------------------
# 6. Sidebar Controls (Sync & Filters)
# ---------------------------------------------------------
with st.sidebar:
    st.subheader(T["sync_header"])
    if st.button(T["refresh_btn"], use_container_width=True):
        st.cache_data.clear()
        st.rerun()

    mtime = datetime.fromtimestamp(os.path.getmtime(DATA_FILE)).strftime("%Y-%m-%d %H:%M")
    st.caption(f"{T['last_updated']} `{mtime}`")
    st.divider()

    st.subheader(T["filter_header"])
    df_filtered = df_raw.copy()

    if COL_UHI:
        uhi_options = [T["all_opt"]] + sorted(df_raw[COL_UHI].dropna().astype(str).unique().tolist())
        selected_uhi = st.selectbox(T["filter_uhi"], uhi_options)
        if selected_uhi != T["all_opt"]:
            df_filtered = df_filtered[df_filtered[COL_UHI].astype(str) == selected_uhi]

    if COL_BTYPE:
        top_btypes = (
            df_raw[COL_BTYPE]
            .dropna()
            .astype(str)
            .value_counts()
            .head(15)
            .index.tolist()
        )
        btype_options = [T["all_opt"]] + top_btypes
        selected_btype = st.selectbox(T["filter_btype"], btype_options)
        if selected_btype != T["all_opt"]:
            df_filtered = df_filtered[df_filtered[COL_BTYPE].astype(str) == selected_btype]

# ---------------------------------------------------------
# 7. Header & KPI Cards
# ---------------------------------------------------------
st.title(T["title"])
st.caption(T["subtitle"])

total_buildings = len(df_filtered)
mean_temp = float(df_filtered[COL_MEAN_T].mean()) if COL_MEAN_T and total_buildings > 0 else 0.0
max_temp = float(df_filtered[COL_MAX_T].max()) if COL_MAX_T and total_buildings > 0 else 0.0
mean_hvi = float(df_filtered[COL_HVI].mean()) if COL_HVI and total_buildings > 0 else 0.0

k1, k2, k3, k4 = st.columns(4)
k1.metric(T["kpi_buildings"], f"{total_buildings:,}")
k2.metric(T["kpi_mean_temp"], f"{mean_temp:.2f}")
k3.metric(T["kpi_max_temp"], f"{max_temp:.2f}")
k4.metric(T["kpi_mean_hvi"], f"{mean_hvi:.1f} / 100")

st.divider()

# ---------------------------------------------------------
# 8. Visual Charts
# ---------------------------------------------------------
c_left, c_right = st.columns(2)

with c_left:
    st.subheader(T["chart_uhi"])
    if COL_UHI and total_buildings > 0:
        uhi_counts = (
            df_filtered[COL_UHI]
            .fillna(T["not_recorded"])
            .astype(str)
            .value_counts()
            .reset_index()
        )
        uhi_counts.columns = ["Category", "Count"]
        chart_cat = (
            alt.Chart(uhi_counts)
            .mark_bar(color="#0066CC")
            .encode(
                x=alt.X("Category:N", sort=["Cooler", "Critical UHI", "High UHI", "Moderate"], title=None),
                y=alt.Y("Count:Q", title=None),
                tooltip=["Category", "Count"],
            )
            .properties(height=320)
        )
        st.altair_chart(chart_cat, use_container_width=True)

with c_right:
    st.subheader(T["chart_streets"])
    if COL_STREET and COL_HVI and total_buildings > 0:
        valid_streets = df_filtered[
            df_filtered[COL_STREET].notna()
            & (~df_filtered[COL_STREET].astype(str).str.strip().str.lower().isin(["unspecified", "none", "nan", "غير محدد", ""]))
        ]
        if len(valid_streets) > 0:
            street_hvi = (
                valid_streets.groupby(COL_STREET, as_index=False)[COL_HVI]
                .mean()
                .sort_values(by=COL_HVI, ascending=False)
                .head(10)
            )
            street_hvi.columns = ["Street", "Mean_HVI"]
            chart_str = (
                alt.Chart(street_hvi)
                .mark_bar(color="#0066CC")
                .encode(
                    x=alt.X("Street:N", title=None),
                    y=alt.Y("Mean_HVI:Q", title=None),
                    tooltip=["Street", alt.Tooltip("Mean_HVI:Q", format=".2f")],
                )
                .properties(height=320)
            )
            st.altair_chart(chart_str, use_container_width=True)

st.divider()

# ---------------------------------------------------------
# 9. Top Buildings Table (True Data with Clear Missing Labels)
# ---------------------------------------------------------
st.subheader(T["table_title"])


def prepare_true_buildings_table(df_in: pd.DataFrame, missing_label: str) -> pd.DataFrame:
    df_table = df_in.copy()
    if COL_HVI:
        df_table = df_table.sort_values(by=COL_HVI, ascending=False)

    top_df = df_table.head(15).copy()

    cols_to_show = [c for c in [COL_BTYPE, COL_STREET, COL_LEVELS, COL_MEAN_T, COL_MAX_T, COL_UHI, COL_HVI] if c]
    top_df = top_df[cols_to_show]

    if COL_STREET and COL_STREET in top_df.columns:
        top_df[COL_STREET] = (
            top_df[COL_STREET]
            .fillna(missing_label)
            .astype(str)
            .replace({"None": missing_label, "none": missing_label, "nan": missing_label, "Unspecified": missing_label, "غير محدد": missing_label, "": missing_label})
        )

    if COL_LEVELS and COL_LEVELS in top_df.columns:
        top_df[COL_LEVELS] = (
            top_df[COL_LEVELS]
            .fillna(missing_label)
            .astype(str)
            .replace({"None": missing_label, "none": missing_label, "nan": missing_label, "": missing_label})
        )

    if COL_BTYPE and COL_BTYPE in top_df.columns:
        top_df[COL_BTYPE] = (
            top_df[COL_BTYPE]
            .fillna(missing_label)
            .astype(str)
            .replace({"None": missing_label, "none": missing_label, "nan": missing_label, "": missing_label})
        )

    rename_map = {}
    if COL_BTYPE:
        rename_map[COL_BTYPE] = T["col_btype"]
    if COL_STREET:
        rename_map[COL_STREET] = T["col_street"]
    if COL_LEVELS:
        rename_map[COL_LEVELS] = T["col_levels"]
    if COL_MEAN_T:
        rename_map[COL_MEAN_T] = T["col_mean_t"]
    if COL_MAX_T:
        rename_map[COL_MAX_T] = T["col_max_t"]
    if COL_UHI:
        rename_map[COL_UHI] = T["col_uhi"]
    if COL_HVI:
        rename_map[COL_HVI] = T["col_hvi"]

    return top_df.rename(columns=rename_map)


if total_buildings > 0:
    clean_table = prepare_true_buildings_table(df_filtered, T["not_recorded"])
    st.dataframe(clean_table, use_container_width=True)

st.divider()

# ---------------------------------------------------------
# 10. Data-Grounded RAG Query Assistant
# ---------------------------------------------------------
st.subheader(T["rag_title"])
st.caption(T["rag_quick_label"])

if "rag_query" not in st.session_state:
    st.session_state["rag_query"] = ""

qb1, qb2, qb3, qb4 = st.columns(4)
if qb1.button(T["q1_btn"], use_container_width=True):
    st.session_state["rag_query"] = (
        "What are the top 3 streets by Heat Vulnerability Index?"
        if not is_ar
        else "ما هي أعلى 3 شوارع من حيث مؤشر الضعف الحراري؟"
    )
if qb2.button(T["q2_btn"], use_container_width=True):
    st.session_state["rag_query"] = (
        "How many buildings are in the Critical UHI category?"
        if not is_ar
        else "كم عدد المباني في فئة الجزيرة الحرارية الحرجة Critical UHI؟"
    )
if qb3.button(T["q3_btn"], use_container_width=True):
    st.session_state["rag_query"] = (
        "What are the mean and maximum surface temperatures?"
        if not is_ar
        else "ما هو متوسط وأقصى درجة حرارة سطحية مسجلة؟"
    )
if qb4.button(T["q4_btn"], use_container_width=True):
    st.session_state["rag_query"] = (
        "Give me a full summary of Al Khobar heat vulnerability."
        if not is_ar
        else "أعطني ملخصاً شاملاً للضعف الحراري في الخبر."
    )

user_q = st.text_input(
    T["rag_input_label"],
    value=st.session_state["rag_query"],
    placeholder=T["rag_placeholder"],
)


def answer_from_gold(query: str, df_data: pd.DataFrame, arabic: bool) -> str:
    q = query.strip().lower()
    if not q:
        return ""

    n_total = len(df_data)
    m_temp = float(df_data[COL_MEAN_T].mean()) if COL_MEAN_T else 0.0
    x_temp = float(df_data[COL_MAX_T].max()) if COL_MAX_T else 0.0
    m_hvi = float(df_data[COL_HVI].mean()) if COL_HVI else 0.0

    crit_count = 0
    if COL_UHI:
        crit_count = int((df_data[COL_UHI].astype(str) == "Critical UHI").sum())

    top_streets_str = ""
    if COL_STREET and COL_HVI:
        valid_s = df_data[
            df_data[COL_STREET].notna()
            & (~df_data[COL_STREET].astype(str).str.strip().str.lower().isin(["unspecified", "none", "nan", "غير محدد", ""]))
        ]
        s_rank = (
            valid_s.groupby(COL_STREET, as_index=False)[COL_HVI]
            .mean()
            .sort_values(by=COL_HVI, ascending=False)
            .head(3)
        )
        parts = [f"{row[COL_STREET]} ({row[COL_HVI]:.1f})" for _, row in s_rank.iterrows()]
        top_streets_str = ", ".join(parts)

    if any(k in q for k in ["street", "streets", "شارع", "شوارع"]):
        if arabic:
            return f"بناءً على بيانات طبقة الذهب، أعلى 3 شوارع من حيث مؤشر الضعف الحراري (HVI) هي: {top_streets_str}."
        return f"Based on the Gold layer data, the top 3 streets by Heat Vulnerability Index (HVI) are: {top_streets_str}."

    if any(k in q for k in ["critical", "حرج", "حرجة", "فئة", "category"]):
        if arabic:
            return f"يوجد {crit_count:,} مبنى مصنف ضمن فئة الجزيرة الحرارية الحرجة (Critical UHI) من إجمالي {n_total:,} مبنى مُقيّم في الخبر."
        return f"There are {crit_count:,} buildings classified in the Critical UHI category out of {n_total:,} assessed buildings in Al Khobar."

    if any(k in q for k in ["temp", "temperature", "حرارة", "درجة"]):
        if arabic:
            return f"متوسط درجة الحرارة السطحية عبر المباني المُقيّمة هو {m_temp:.2f}°C، وأقصى درجة حرارة مسجلة بلغت {x_temp:.2f}°C."
        return f"The mean surface temperature across assessed buildings is {m_temp:.2f}°C, and the maximum recorded temperature reaches {x_temp:.2f}°C."

    if arabic:
        return (
            f"ملخص طبقة الذهب لمدينة الخبر: تم تقييم {n_total:,} مبنى، منها {crit_count:,} مبنى في فئة الخطر الحرج (Critical UHI)، "
            f"بمتوسط حرارة {m_temp:.2f}°C وأقصى حرارة {x_temp:.2f}°C، ومتوسط مؤشر ضعف حراري {m_hvi:.1f}/100. "
            f"أعلى الشوارع تعرضاً: {top_streets_str}."
        )
    return (
        f"Al Khobar Gold layer summary: {n_total:,} buildings assessed, including {crit_count:,} in the Critical UHI category, "
        f"with a mean surface temperature of {m_temp:.2f}°C, max temperature of {x_temp:.2f}°C, and mean HVI of {m_hvi:.1f}/100. "
        f"Top vulnerable streets: {top_streets_str}."
    )


if user_q.strip():
    response_text = answer_from_gold(user_q, df_filtered, is_ar)
    st.info(response_text)