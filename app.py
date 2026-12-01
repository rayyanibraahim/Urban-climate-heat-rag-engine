import os
from datetime import datetime
import streamlit as st
import pandas as pd

# 1. إعداد الصفحة
st.set_page_config(
    page_title="Al Khobar Heat Vulnerability & UHI",
    page_icon="🌡️",
    layout="wide"
)

# اختيار اللغة في أعلى الصفحة
top_left, top_right = st.columns([5, 1.5])
with top_right:
    lang_choice = st.radio(
        "Language / اللغة",
        options=["العربية", "English"],
        horizontal=True,
        label_visibility="collapsed"
    )

is_ar = lang_choice == "العربية"

# ضبط اتجاه الواجهة ومحاذاة البطاقات حسب اللغة المختارة
direction = "rtl" if is_ar else "ltr"
align = "right" if is_ar else "left"
flex_align = "flex-start"

st.markdown(
    f"""
    <style>
        .main .block-container {{
            direction: {direction};
            text-align: {align};
        }}
        [data-testid="stSidebar"] {{
            direction: {direction};
            text-align: {align};
        }}
        [data-testid="stMetric"] {{
            direction: {direction};
            align-items: {flex_align};
            text-align: {align};
        }}
        [data-testid="stMetricLabel"],
        [data-testid="stMetricLabel"] > div,
        [data-testid="stMetricValue"],
        [data-testid="stMetricValue"] > div {{
            direction: {direction};
            text-align: {align} !important;
            justify-content: {flex_align} !important;
            width: 100%;
        }}
    </style>
    """,
    unsafe_allow_html=True
)

# 2. قاموس النصوص العربية والإنجليزية
TEXTS = {
    "title": "🌡️ تحليل الضعف المناخي والجزر الحرارية في الخبر" if is_ar else "🌡️ Al Khobar Heat Vulnerability & UHI Analysis",
    "caption": (
        "منصة تفاعلية مدعومة بهندسة البيانات في Microsoft Fabric واستعلامات RAG"
        if is_ar else
        "Interactive platform powered by Microsoft Fabric data engineering & RAG queries"
    ),
    "unknown": "غير محدد" if is_ar else "Unspecified",
    "all": "الكل" if is_ar else "All",
    "sync_header": "🔄 مزامنة طبقة الذهب" if is_ar else "🔄 Gold Layer Sync",
    "refresh_btn": "🔄 تحديث البيانات الآن" if is_ar else "🔄 Refresh Data Now",
    "refresh_done": "تم تحديث البيانات من طبقة الذهب بنجاح!" if is_ar else "Data refreshed from Gold layer!",
    "last_updated": "آخر تحديث للملف:" if is_ar else "File Last Updated:",
    "filter_header": "🔍 تصفية البيانات" if is_ar else "🔍 Filter Data",
    "uhi_label": "فئة الجزيرة الحرارية (UHI):" if is_ar else "Urban Heat Island (UHI) Category:",
    "bldg_label": "نوع المبنى (أبرز 15 نوعاً):" if is_ar else "Building Type (Top 15):",
    "kpi_buildings": "عدد المباني المُقيّمة" if is_ar else "Assessed Buildings",
    "kpi_mean_temp": "متوسط الحرارة (°C)" if is_ar else "Mean Temp (°C)",
    "kpi_max_temp": "أقصى حرارة مسجلة (°C)" if is_ar else "Max Temp (°C)",
    "kpi_hvi": "متوسط مؤشر الضعف (HVI)" if is_ar else "Mean Vulnerability (HVI)",
    "chart_uhi_title": "📊 توزيع المباني حسب فئة الجزيرة الحرارية" if is_ar else "📊 Buildings by UHI Category",
    "chart_street_title": "🔥 أعلى 10 شوارع في مؤشر الضعف الحراري" if is_ar else "🔥 Top 10 Streets by Heat Vulnerability (HVI)",
    "uhi_col": "فئة UHI" if is_ar else "UHI Category",
    "count_col": "عدد المباني" if is_ar else "Building Count",
    "street_col": "الشارع" if is_ar else "Street",
    "hvi_col": "متوسط HVI" if is_ar else "Mean HVI",
    "no_filter_data": "لا توجد بيانات متاحة ضمن الفلتر الحالي." if is_ar else "No data available for the selected filter.",
    "no_street_data": "لا توجد بيانات شوارع محددة ضمن الفلتر المختار حالياً." if is_ar else "No named streets available for the current filter.",
    "table_title": "🏢 قائمة المباني الأعلى تعرضاً للضعف الحراري" if is_ar else "🏢 Top Buildings by Heat Vulnerability",
    "no_table_data": "لا توجد سجلات لعرضها ضمن التصفية المحددة." if is_ar else "No records to display for the selected filter.",
    "rag_title": "🤖 المساعد الذكي للاستعلام عن بيانات الخبر (RAG)" if is_ar else "🤖 Khobar Data Intelligence Assistant (RAG)",
    "quick_q_label": "أسئلة سريعة للعرض المباشر:" if is_ar else "Quick Demo Questions:",
    "q1_btn": "🔥 أعلى الشوارع حرارة وضعفاً" if is_ar else "🔥 Top Vulnerable Streets",
    "q2_btn": "🚨 عدد المباني الحرجة" if is_ar else "🚨 Critical UHI Buildings",
    "q3_btn": "🌡️ متوسط وأقصى حرارة" if is_ar else "🌡️ Mean & Max Temperature",
    "q4_btn": "📋 الملخص الشامل للخبر" if is_ar else "📋 Full Al Khobar Summary",
    "rag_prompt": (
        "أو اكتب سؤالك هنا (مثال: أكثر 3 مباني تعرضاً للخطر الحراري؟ أعلى الشوارع؟)"
        if is_ar else
        "Or type your question here (e.g., Top 3 most vulnerable buildings? Hottest streets?)"
    ),
    "no_streets_rag": "لا توجد أسماء شوارع مُسجلة في البيانات" if is_ar else "No street names recorded in the dataset",
}

with top_left:
    st.title(TEXTS["title"])
    st.caption(TEXTS["caption"])

DATA_FILE = "khobar_buildings_gold.csv"


# 3. تحميل البيانات من طبقة الذهب
@st.cache_data
def load_data(file_path, unknown_label):
    data = pd.read_csv(file_path)
    data["building"] = data["building"].fillna(unknown_label).astype(str)
    if "addr:street" in data.columns:
        data["addr:street"] = data["addr:street"].fillna(unknown_label).astype(str)
    else:
        data["addr:street"] = unknown_label
    return data


# قسم المزامنة والتحديث الفوري في الشريط الجانبي
st.sidebar.header(TEXTS["sync_header"])
if st.sidebar.button(TEXTS["refresh_btn"], use_container_width=True):
    st.cache_data.clear()
    st.sidebar.success(TEXTS["refresh_done"])

if os.path.exists(DATA_FILE):
    mod_time = datetime.fromtimestamp(os.path.getmtime(DATA_FILE)).strftime("%Y-%m-%d %H:%M")
    st.sidebar.caption(f"{TEXTS['last_updated']} `{mod_time}`")

st.sidebar.divider()

df = load_data(DATA_FILE, TEXTS["unknown"])

# 4. شريط الفلترة الجانبي
st.sidebar.header(TEXTS["filter_header"])

uhi_options = [TEXTS["all"]] + sorted(df["uhi_category"].dropna().unique().tolist())
selected_uhi = st.sidebar.selectbox(TEXTS["uhi_label"], uhi_options)

building_options = [TEXTS["all"]] + sorted(df["building"].value_counts().head(15).index.tolist())
selected_building = st.sidebar.selectbox(TEXTS["bldg_label"], building_options)

filtered_df = df.copy()
if selected_uhi != TEXTS["all"]:
    filtered_df = filtered_df[filtered_df["uhi_category"] == selected_uhi]
if selected_building != TEXTS["all"]:
    filtered_df = filtered_df[filtered_df["building"] == selected_building]

# 5. بطاقات المؤشرات الرئيسية (KPIs)
col1, col2, col3, col4 = st.columns(4)
col1.metric(TEXTS["kpi_buildings"], f"{len(filtered_df):,}")

if len(filtered_df) > 0:
    col2.metric(TEXTS["kpi_mean_temp"], f"{filtered_df['mean_temp_c'].mean():.2f}")
    col3.metric(TEXTS["kpi_max_temp"], f"{filtered_df['max_temp_c'].max():.2f}")
    col4.metric(TEXTS["kpi_hvi"], f"{filtered_df['heat_vulnerability_index'].mean():.1f} / 100")
else:
    col2.metric(TEXTS["kpi_mean_temp"], "—")
    col3.metric(TEXTS["kpi_max_temp"], "—")
    col4.metric(TEXTS["kpi_hvi"], "—")

st.divider()

# 6. الرسوم البيانية والجدول التحليلي
left_col, right_col = st.columns(2)

with left_col:
    st.subheader(TEXTS["chart_uhi_title"])
    if not filtered_df.empty and "uhi_category" in filtered_df.columns:
        uhi_dist = (
            filtered_df["uhi_category"]
            .value_counts()
            .reset_index()
            .rename(columns={"uhi_category": TEXTS["uhi_col"], "count": TEXTS["count_col"]})
        )
        st.bar_chart(uhi_dist.set_index(TEXTS["uhi_col"]))
    else:
        st.info(TEXTS["no_filter_data"])

with right_col:
    st.subheader(TEXTS["chart_street_title"])
    valid_streets = filtered_df[filtered_df["addr:street"] != TEXTS["unknown"]]
    if not valid_streets.empty:
        top_streets = (
            valid_streets.groupby("addr:street")["heat_vulnerability_index"]
            .mean()
            .sort_values(ascending=False)
            .head(10)
            .reset_index()
            .rename(columns={
                "addr:street": TEXTS["street_col"],
                "heat_vulnerability_index": TEXTS["hvi_col"]
            })
        )
        st.bar_chart(top_streets.set_index(TEXTS["street_col"]))
    else:
        st.info(TEXTS["no_street_data"])

st.subheader(TEXTS["table_title"])
desired_cols = [
    "building",
    "addr:street",
    "building:levels",
    "mean_temp_c",
    "max_temp_c",
    "uhi_category",
    "heat_vulnerability_index"
]
display_cols = [c for c in desired_cols if c in filtered_df.columns]

if not filtered_df.empty and display_cols:
    col_rename_map = {
        "building": "نوع المبنى" if is_ar else "Building Type",
        "addr:street": "الشارع" if is_ar else "Street",
        "building:levels": "عدد الطوابق" if is_ar else "Levels",
        "mean_temp_c": "متوسط الحرارة (°C)" if is_ar else "Mean Temp (°C)",
        "max_temp_c": "أقصى حرارة (°C)" if is_ar else "Max Temp (°C)",
        "uhi_category": "فئة UHI" if is_ar else "UHI Category",
        "heat_vulnerability_index": "مؤشر الضعف (HVI)" if is_ar else "HVI Score",
    }
    table_df = (
        filtered_df[display_cols]
        .sort_values("heat_vulnerability_index", ascending=False)
        .head(20)
        .rename(columns=col_rename_map)
    )
    st.dataframe(table_df, use_container_width=True)
else:
    st.info(TEXTS["no_table_data"])

st.divider()

# 7. محرك الاستعلام التفاعلي (RAG Grounded Q&A) مع أزرار سريعة
st.subheader(TEXTS["rag_title"])
st.caption(TEXTS["quick_q_label"])

qb1, qb2, qb3, qb4 = st.columns(4)
quick_query = None
if qb1.button(TEXTS["q1_btn"], use_container_width=True):
    quick_query = "street"
if qb2.button(TEXTS["q2_btn"], use_container_width=True):
    quick_query = "critical"
if qb3.button(TEXTS["q3_btn"], use_container_width=True):
    quick_query = "temp"
if qb4.button(TEXTS["q4_btn"], use_container_width=True):
    quick_query = "summary"

typed_question = st.text_input(TEXTS["rag_prompt"])
active_question = quick_query if quick_query else typed_question

if active_question:
    q = active_question.lower()
    total_b = len(df)
    mean_t = df["mean_temp_c"].mean()
    max_t = df["max_temp_c"].max()
    critical_cnt = int((df["uhi_category"] == "Critical UHI").sum())

    valid_all_streets = df[df["addr:street"] != TEXTS["unknown"]]
    if not valid_all_streets.empty:
        top_st = (
            valid_all_streets.groupby("addr:street")["heat_vulnerability_index"]
            .mean()
            .sort_values(ascending=False)
            .head(3)
        )
        sep = "، " if is_ar else ", "
        top_st_text = sep.join([f"{k} ({v:.1f})" for k, v in top_st.items()])
    else:
        top_st_text = TEXTS["no_streets_rag"]

    top_bldgs = df.sort_values("heat_vulnerability_index", ascending=False).head(3)
    sep = "، " if is_ar else ", "
    top_bldgs_text = sep.join([
        f"{row['building']} — {row['addr:street']} (HVI: {row['heat_vulnerability_index']:.1f}, Max: {row['max_temp_c']:.1f}°C)"
        for _, row in top_bldgs.iterrows()
    ])

    is_street_q = any(w in q for w in ["شارع", "شوارع", "حي", "أحياء", "street", "streets", "area", "district"])
    is_crit_q = any(w in q for w in ["حرج", "حرجة", "خطر", "critical", "category", "فئة"])
    is_temp_q = any(w in q for w in ["حرارة", "متوسط", "أقصى", "temp", "temperature", "mean", "max", "heat"])
    is_bldg_q = any(w in q for w in ["مبنى", "مباني", "تعرضا", "تعرضاً", "أكثر", "أعلى", "building", "buildings", "top", "vulnerable", "hvi"])

    if is_ar:
        if is_street_q:
            answer = f"بناءً على بيانات طبقة الذهب، أعلى 3 شوارع من حيث مؤشر الضعف الحراري (HVI) هي: **{top_st_text}**."
        elif is_crit_q:
            answer = f"يوجد **{critical_cnt:,}** مبنى ضمن فئة الخطورة الحرجة (**Critical UHI**) من أصل **{total_b:,}** مبنى مُقيّم في الخبر."
        elif is_temp_q:
            answer = f"متوسط درجة حرارة أسطح المباني المُقيّمة في الخبر يبلغ **{mean_t:.2f}°C**، بينما وصلت أعلى درجة حرارة مسجلة إلى **{max_t:.2f}°C**."
        elif is_bldg_q:
            answer = f"بناءً على بيانات طبقة الذهب، أكثر 3 سجلات مباني تعرضاً للخطر الحراري في الخبر هي: **{top_bldgs_text}**."
        else:
            answer = (
                f"ملخص نتائج الخبر من طبقة الذهب: تم تقييم **{total_b:,}** مبنى، بمتوسط حرارة **{mean_t:.2f}°C** "
                f"وأقصى حرارة **{max_t:.2f}°C**، ويوجد **{critical_cnt:,}** مبنى في النطاق الحرج (Critical UHI). "
                f"أبرز الشوارع تأثراً: **{top_st_text}**."
            )
    else:
        if is_street_q:
            answer = f"Based on the Gold layer data, the top 3 streets by Heat Vulnerability Index (HVI) are: **{top_st_text}**."
        elif is_crit_q:
            answer = f"There are **{critical_cnt:,}** buildings in the **Critical UHI** category out of **{total_b:,}** assessed buildings in Al Khobar."
        elif is_temp_q:
            answer = f"The mean surface temperature across assessed buildings in Al Khobar is **{mean_t:.2f}°C**, with a recorded maximum of **{max_t:.2f}°C**."
        elif is_bldg_q:
            answer = f"Based on the Gold layer data, the top 3 building records most exposed to heat vulnerability in Al Khobar are: **{top_bldgs_text}**."
        else:
            answer = (
                f"Al Khobar Gold layer summary: **{total_b:,}** buildings assessed, mean temperature **{mean_t:.2f}°C**, "
                f"max temperature **{max_t:.2f}°C**, and **{critical_cnt:,}** buildings in Critical UHI. "
                f"Top affected streets: **{top_st_text}**."
            )

    st.info(answer)