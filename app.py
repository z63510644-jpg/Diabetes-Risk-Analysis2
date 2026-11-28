from __future__ import annotations

import json
from typing import Any

import matplotlib.pyplot as plt
import streamlit as st

from assessment_service import run_assessment, assessment_markdown
from demo_cases import DEMO_CASES
from charts import (
    glucose_reference_chart,
    indicator_bar_chart,
    triggered_rules_chart,
    bmi_reference_chart,
)


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="GlycoSense | Diabetes Risk Analysis",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# SESSION STATE
# ============================================================

DEFAULTS = {
    "language": "English",
    "page": "Assessment",
    "assessment_payload": None,
    "demo_loaded": False,
    "assessment_origin": "manual",
    "age": 32,
    "glucose": 92.0,
    "glucose_type": "Fasting",
    "height_cm": 168.0,
    "weight_kg": 64.0,
    "systolic_bp": 116,
    "diastolic_bp": 74,
    "family_history": False,
    "insulin": None,
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


def tr(en: str, ar: str) -> str:
    return ar if st.session_state.language == "العربية" else en


# ============================================================
# APPLICATION FUNCTIONS
# ============================================================

def go_to_input():
    st.session_state.page = "Assessment"


def clear_form():
    for key, value in DEFAULTS.items():
        if key in {
            "age",
            "glucose",
            "glucose_type",
            "height_cm",
            "weight_kg",
            "systolic_bp",
            "diastolic_bp",
            "family_history",
            "insulin",
        }:
            st.session_state[key] = value

    st.session_state.assessment_payload = None
    st.session_state.demo_loaded = False
    st.session_state.assessment_origin = "manual"
    st.session_state.page = "Assessment"


def load_demo(case_key: str):
    profile = DEMO_CASES[case_key]
    data = profile["data"]

    for key in (
        "age",
        "glucose",
        "glucose_type",
        "height_cm",
        "weight_kg",
        "systolic_bp",
        "diastolic_bp",
        "family_history",
        "insulin",
    ):
        st.session_state[key] = data.get(key)

    st.session_state.assessment_payload = None
    st.session_state.demo_loaded = True
    st.session_state.assessment_origin = "demo"
    st.session_state.page = "Assessment"


def submit_assessment():

    height_m = float(st.session_state.height_cm) / 100

    bmi = (
        float(st.session_state.weight_kg)
        / (height_m * height_m)
    )

    patient_data = {
        "age": int(st.session_state.age),
        "glucose": float(st.session_state.glucose),
        "glucose_type": str(st.session_state.glucose_type),
        "bmi": round(bmi, 2),
        "systolic_bp": int(st.session_state.systolic_bp),
        "diastolic_bp": int(st.session_state.diastolic_bp),
        "family_history": bool(st.session_state.family_history),
        "insulin": (
            None
            if st.session_state.insulin is None
            else float(st.session_state.insulin)
        ),
    }

    st.session_state.assessment_payload = run_assessment(
        patient_data
    )

    st.session_state.assessment_origin = (
        "demo" if st.session_state.demo_loaded else "manual"
    )

    st.session_state.page = "Results"


# ============================================================
# SCENARIO LIBRARY
# ============================================================

@st.dialog("Scenario Library", width="large")
def scenario_library_dialog():

    st.caption(
        tr(
            "Explore synthetic example profiles to understand how "
            "the assessment behaves. These are demonstration cases, "
            "not real patient records.",
            "استكشف حالات تجريبية افتراضية لفهم طريقة عمل التقييم. "
            "هذه أمثلة تعليمية وليست بيانات مرضى حقيقيين.",
        )
    )

    case_keys = list(DEMO_CASES.keys())

    labels = {
        key: (
            DEMO_CASES[key]["name_ar"]
            if st.session_state.language == "العربية"
            else DEMO_CASES[key]["name_en"]
        )
        for key in case_keys
    }

    selected_key = st.selectbox(
        tr("Choose a scenario", "اختر حالة تجريبية"),
        case_keys,
        format_func=lambda key: labels[key],
        key="scenario_selected",
    )

    profile = DEMO_CASES[selected_key]
    data = profile["data"]

    height_m = float(data["height_cm"]) / 100

    bmi = (
        float(data["weight_kg"])
        / (height_m * height_m)
    )

    st.markdown(f"### {labels[selected_key]}")

    description = (
        profile["description_ar"]
        if st.session_state.language == "العربية"
        else profile["description_en"]
    )

    st.write(description)

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        tr("Age", "العمر"),
        f'{data["age"]} {tr("years", "سنة")}',
    )

    c2.metric(
        tr("Glucose", "الجلوكوز"),
        f'{data["glucose"]:g} mg/dL',
    )

    c3.metric(
        "BMI",
        f"{bmi:.1f}",
    )

    c4.metric(
        tr("Blood pressure", "ضغط الدم"),
        f'{data["systolic_bp"]}/{data["diastolic_bp"]}',
    )

    st.markdown(
        f"""
        <div class="scenario-detail">

            <div>
                <span>{tr("Measurement", "نوع القياس")}</span>
                <strong>{data["glucose_type"]}</strong>
            </div>

            <div>
                <span>{tr("Height", "الطول")}</span>
                <strong>{data["height_cm"]} cm</strong>
            </div>

            <div>
                <span>{tr("Weight", "الوزن")}</span>
                <strong>{data["weight_kg"]} kg</strong>
            </div>

            <div>
                <span>{tr("Family history", "تاريخ عائلي")}</span>
                <strong>
                    {
                        tr("Yes", "نعم")
                        if data["family_history"]
                        else tr("No", "لا")
                    }
                </strong>
            </div>

            <div>
                <span>{tr("Insulin", "الإنسولين")}</span>
                <strong>
                    {
                        data["insulin"]
                        if data["insulin"] is not None
                        else tr("Not provided", "غير متاح")
                    }
                </strong>
            </div>

        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.button(
        tr("Load this scenario", "تحميل الحالة"),
        type="primary",
        use_container_width=True,
    ):

        load_demo(selected_key)
        st.rerun()


# ============================================================
# CUSTOM DESIGN
# ============================================================

st.markdown(
    """
    <style>

    @import url(
        'https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&display=swap'
    );

    :root {
        --ink: #17352f;
        --muted: #71827c;
        --green: #16785f;
        --green-dark: #0e493d;
        --green-soft: #e9f4ef;
        --line: #e3ece7;
        --surface: #ffffff;
        --canvas: #f5f8f6;
    }

    .stApp {
        background: var(--canvas);
        color: var(--ink);
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', 'IBM Plex Sans Arabic', sans-serif;
    }

    .block-container {
        max-width: 1320px;
        padding-top: 1.2rem;
        padding-bottom: 3rem;
    }

    [data-testid="stSidebar"] {
        background: #eef5f1;
        border-right: 1px solid var(--line);
    }

    [data-testid="stMetric"] {
        background: white;
        border: 1px solid var(--line);
        padding: 15px 17px;
        border-radius: 15px;
        box-shadow: 0 4px 14px rgba(21, 64, 49, .035);
    }

    [data-testid="stMetricLabel"] {
        color: var(--muted);
    }

    [data-testid="stMetricValue"] {
        color: var(--ink);
        font-weight: 750;
    }

    .brand {
        font-size: 1.08rem;
        font-weight: 800;
        letter-spacing: -.4px;
        color: var(--green-dark);
    }

    .brand small {
        display: block;
        color: var(--muted);
        font-size: .72rem;
        font-weight: 500;
        letter-spacing: .2px;
        margin-top: 2px;
    }

    .hero {
        background: linear-gradient(
            115deg,
            #103f35 0%,
            #176b55 60%,
            #25836a 100%
        );

        border-radius: 24px;
        padding: 30px 34px;
        color: white;
        margin: 12px 0 25px;

        box-shadow: 0 14px 34px rgba(14,73,61,.13);
    }

    .hero .eyebrow {
        color: #b9dfcf;
        text-transform: uppercase;
        font-size: .72rem;
        letter-spacing: 2px;
        font-weight: 700;
    }

    .hero h1 {
        color: white;
        font-size: 2.1rem;
        line-height: 1.15;
        margin: 10px 0 8px;
        font-weight: 800;
    }

    .hero p {
        color: #e0eee8;
        margin: 0;
        max-width: 720px;
        font-size: .98rem;
    }

    .section-title {
        color: var(--ink);
        font-size: 1.18rem;
        font-weight: 750;
        margin: 8px 0 4px;
    }

    .section-subtitle {
        color: var(--muted);
        font-size: .86rem;
        margin-bottom: 15px;
    }

    .notice {
        background: #edf6f1;
        border: 1px solid #d7e9df;
        border-left: 4px solid #398b6e;
        border-radius: 12px;
        padding: 13px 16px;
        color: #315d4e;
        margin: 12px 0 18px;
        font-size: .88rem;
    }

    .scenario-detail {
        display: grid;
        grid-template-columns: repeat(2, minmax(0,1fr));
        gap: 9px;
        margin: 14px 0 20px;
    }

    .scenario-detail div {
        background: #f5f8f6;
        border: 1px solid #e5eee9;
        border-radius: 11px;
        padding: 11px 13px;
        display: flex;
        justify-content: space-between;
        gap: 10px;
    }

    .scenario-detail span {
        color: #71827c;
        font-size: .82rem;
    }

    .scenario-detail strong {
        color: #17352f;
        font-size: .84rem;
    }

    .result-panel {
        background: white;
        border: 1px solid var(--line);
        border-radius: 18px;
        padding: 20px 22px;
        margin: 10px 0 18px;
    }

    .muted {
        color: var(--muted);
        font-size: .86rem;
    }

    .footer {
        border-top: 1px solid var(--line);
        padding-top: 18px;
        margin-top: 35px;
        color: #82918b;
        font-size: .78rem;
        text-align: center;
    }

    div.stButton > button[kind="primary"],
    div.stFormSubmitButton > button[kind="primary"] {
        background: #16785f;
        border-color: #16785f;
        border-radius: 11px;
        font-weight: 700;
    }

    div.stButton > button,
    div.stFormSubmitButton > button {
        border-radius: 11px;
        min-height: 2.65rem;
    }

    [data-testid="stForm"] {
        background: white;
        border: 1px solid var(--line);
        border-radius: 18px;
        padding: 22px 22px 14px;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown(
        """
        <div class="brand">
            GlycoSense
            <small>DIABETES RISK ANALYSIS</small>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.write("")

    language_choice = st.radio(
        tr("Language", "اللغة"),
        ["English", "العربية"],
        index=(
            0
            if st.session_state.language == "English"
            else 1
        ),
        horizontal=True,
        key="language_choice",
    )

    if language_choice != st.session_state.language:
        st.session_state.language = language_choice
        st.rerun()

    st.markdown("---")

    page_choice = st.radio(
        tr("Workspace", "مساحة العمل"),
        ["Assessment", "Results"],
        index=(
            0
            if st.session_state.page == "Assessment"
            else 1
        ),
        key="page_navigation",
    )

    if page_choice != st.session_state.page:
        st.session_state.page = page_choice
        st.rerun()

    st.markdown("---")

    st.caption(tr("PROJECT STATUS", "حالة المشروع"))

    st.markdown("**Rule-based engine · v2.0**")

    st.caption(
        tr(
            "Educational screening support",
            "أداة تعليمية للمساعدة في الفحص",
        )
    )


# ============================================================
# TOP HEADER
# ============================================================

top_left, top_right = st.columns([5, 1])

with top_left:

    st.markdown(
        f"""
        <div class="brand">
            GlycoSense
            <span style="color:#91a79d;font-weight:500">
                / {tr("Health Intelligence", "الذكاء الصحي")}
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )

with top_right:

    if st.button(
        tr("New assessment", "تقييم جديد"),
        use_container_width=True,
    ):
        clear_form()
        st.rerun()


# ============================================================
# ASSESSMENT PAGE
# ============================================================

if st.session_state.page == "Assessment":

    st.markdown(
        f"""
        <section class="hero">

            <div class="eyebrow">
                {tr("Preventive health insights", "رؤى صحية وقائية")}
            </div>

            <h1>
                {tr("Understand your indicators.", "افهم مؤشراتك الصحية.")}
            </h1>

            <p>
                {
                    tr(
                        "A structured educational assessment of glucose, BMI, "
                        "blood pressure and other relevant indicators — "
                        "without replacing clinical diagnosis.",
                        "تقييم تعليمي منظم للجلوكوز ومؤشر كتلة الجسم وضغط الدم "
                        "وبعض المؤشرات الأخرى، دون أن يحل محل التشخيص الطبي.",
                    )
                }
            </p>

        </section>
        """,
        unsafe_allow_html=True,
    )

    title_col, action_col = st.columns(
        [4, 1.3],
        vertical_alignment="center",
    )

    with title_col:

        st.markdown(
            f"""
            <div class="section-title">
                {tr("Patient assessment", "تقييم الحالة")}
            </div>

            <div class="section-subtitle">
                {tr(
                    "Enter the available measurements below.",
                    "أدخل القياسات المتاحة بالأسفل.",
                )}
            </div>
            """,
            unsafe_allow_html=True,
        )

    with action_col:

        if st.button(
            "✦  " + tr("Scenario library", "الحالات التجريبية"),
            use_container_width=True,
        ):
            scenario_library_dialog()

    if st.session_state.demo_loaded:

        st.markdown(
            f"""
            <div class="notice">
                ✦ {
                    tr(
                        "Synthetic demonstration profile loaded. "
                        "You can edit any value before running the assessment.",
                        "تم تحميل حالة تجريبية افتراضية. "
                        "يمكنك تعديل أي قيمة قبل تشغيل التقييم.",
                    )
                }
            </div>
            """,
            unsafe_allow_html=True,
        )

    # --------------------------------------------------------
    # INPUT FORM
    # --------------------------------------------------------

    with st.form(
        "patient_assessment_form",
        clear_on_submit=False,
    ):

        st.markdown(
            "#### " + tr("Basic information", "البيانات الأساسية")
        )

        a1, a2, a3 = st.columns(3)

        with a1:

            st.number_input(
                tr("Age (years)", "العمر (سنة)"),
                min_value=1,
                max_value=120,
                step=1,
                key="age",
            )

        with a2:

            st.number_input(
                tr("Height (cm)", "الطول (سم)"),
                min_value=80.0,
                max_value=230.0,
                step=1.0,
                key="height_cm",
            )

        with a3:

            st.number_input(
                tr("Weight (kg)", "الوزن (كجم)"),
                min_value=20.0,
                max_value=300.0,
                step=0.5,
                key="weight_kg",
            )

        st.markdown("---")

        st.markdown(
            "#### " + tr("Glucose measurement", "قياس الجلوكوز")
        )

        g1, g2 = st.columns(2)

        with g1:

            st.number_input(
                tr("Glucose (mg/dL)", "الجلوكوز (مجم/ديسيلتر)"),
                min_value=1.0,
                max_value=700.0,
                step=1.0,
                key="glucose",
            )

        with g2:

            st.selectbox(
                tr("Measurement type", "نوع القياس"),
                ["Fasting", "Random", "Unknown"],
                key="glucose_type",
                format_func=lambda value: {
                    "Fasting": tr("Fasting", "صائم"),
                    "Random": tr("Random", "عشوائي"),
                    "Unknown": tr("Unknown", "غير معروف"),
                }[value],
            )

        st.markdown("---")

        st.markdown(
            "#### " + tr("Additional indicators", "مؤشرات إضافية")
        )

        b1, b2, b3 = st.columns(3)

        with b1:

            st.number_input(
                tr("Systolic BP (mmHg)", "الضغط الانقباضي"),
                min_value=50,
                max_value=280,
                step=1,
                key="systolic_bp",
            )

        with b2:

            st.number_input(
                tr("Diastolic BP (mmHg)", "الضغط الانبساطي"),
                min_value=30,
                max_value=180,
                step=1,
                key="diastolic_bp",
            )

        with b3:

            st.number_input(
                tr("Insulin (optional)", "الإنسولين (اختياري)"),
                min_value=0.0,
                max_value=500.0,
                step=0.1,
                key="insulin",
            )

        st.checkbox(
            tr(
                "Family history of diabetes",
                "وجود تاريخ عائلي لمرض السكري",
            ),
            key="family_history",
        )

        current_height = (
            float(st.session_state.height_cm) / 100
        )

        current_bmi = (
            float(st.session_state.weight_kg)
            / (current_height ** 2)
        )

        st.caption(
            f"{tr('Calculated BMI preview', 'معاينة مؤشر كتلة الجسم')}: "
            f"**{current_bmi:.2f}**"
        )

        submit_col, clear_col = st.columns([3, 1])

        with submit_col:

            submitted = st.form_submit_button(
                tr("Run assessment", "تشغيل التقييم"),
                type="primary",
                use_container_width=True,
            )

        with clear_col:

            cleared = st.form_submit_button(
                tr("Clear", "مسح"),
                use_container_width=True,
            )

    if submitted:

        submit_assessment()
        st.rerun()

    if cleared:

        clear_form()
        st.rerun()

    st.markdown(
        f"""
        <div class="footer">
            {
                tr(
                    "GlycoSense is an educational decision-support demonstration. "
                    "It does not diagnose diabetes or replace professional medical advice.",
                    "GlycoSense نموذج تعليمي للمساعدة في فهم المؤشرات، "
                    "ولا يشخّص مرض السكري ولا يستبدل المشورة الطبية المتخصصة.",
                )
            }
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# RESULTS PAGE
# ============================================================

elif st.session_state.page == "Results":

    payload = st.session_state.assessment_payload

    if not payload:

        st.markdown(
            f"""
            <section class="hero">
                <div class="eyebrow">GlycoSense</div>

                <h1>
                    {tr("No assessment yet", "لا يوجد تقييم حتى الآن")}
                </h1>

                <p>
                    {
                        tr(
                            "Enter patient measurements first, "
                            "then run the assessment.",
                            "أدخل القياسات أولاً ثم شغّل التقييم.",
                        )
                    }
                </p>
            </section>
            """,
            unsafe_allow_html=True,
        )

        if st.button(
            tr("Go to assessment", "العودة للتقييم"),
            type="primary",
        ):
            go_to_input()
            st.rerun()

    else:

        # Correct payload structure:
        # assessment_service returns "analysis", not "result".

        result: dict[str, Any] = (
            payload.get("analysis", {}) or {}
        )

        patient_data: dict[str, Any] = (
            payload.get("patient_data", {}) or {}
        )

        if not isinstance(result, dict):
            result = {}

        if not isinstance(patient_data, dict):
            patient_data = {}

        classification = (
            result.get("classification_label")
            or result.get("classification")
            or tr("Insufficient data", "بيانات غير كافية")
        )

        summary_value = result.get("summary", "")

        if isinstance(summary_value, dict):

            summary_value = (
                summary_value.get("message")
                or summary_value.get("text")
                or summary_value.get("description")
                or ""
            )

        if not isinstance(summary_value, str):
            summary_value = str(summary_value)

        # ----------------------------------------------------
        # RESULTS HEADER
        # ----------------------------------------------------

        st.markdown(
            f"""
            <section class="hero">

                <div class="eyebrow">
                    {tr("Assessment report", "تقرير التقييم")}
                </div>

                <h1>
                    {tr("Your assessment overview", "ملخص التقييم")}
                </h1>

                <p>
                    {
                        tr(
                            "Review the separate health indicators and "
                            "the rules triggered by the entered measurements.",
                            "راجع المؤشرات الصحية بشكل منفصل والقواعد "
                            "التي انطبقت على القياسات المدخلة.",
                        )
                    }
                </p>

            </section>
            """,
            unsafe_allow_html=True,
        )

        # ----------------------------------------------------
        # CLASSIFICATION
        # ----------------------------------------------------

        st.markdown(
            "### " + tr("Overall classification", "التصنيف العام")
        )

        st.markdown(
            f"""
            <div class="result-panel">

                <div style="
                    font-size:1.35rem;
                    font-weight:800;
                    color:#176b55;
                ">
                    {classification}
                </div>

                <div class="muted">
                    {summary_value}
                </div>

            </div>
            """,
            unsafe_allow_html=True,
        )

        # ----------------------------------------------------
        # PATIENT METRICS
        # ----------------------------------------------------

        m1, m2, m3, m4, m5 = st.columns(5)

        m1.metric(
            tr("Age", "العمر"),
            f'{patient_data.get("age", "—")}',
        )

        m2.metric(
            tr("Glucose", "الجلوكوز"),
            f'{patient_data.get("glucose", "—")} mg/dL',
        )

        m3.metric(
            "BMI",
            f'{patient_data.get("bmi", "—")}',
        )

        m4.metric(
            tr("Blood pressure", "ضغط الدم"),
            (
                f'{patient_data.get("systolic_bp", "—")}'
                f'/{patient_data.get("diastolic_bp", "—")}'
            ),
        )

        m5.metric(
            tr("Family history", "تاريخ عائلي"),
            (
                tr("Yes", "نعم")
                if patient_data.get("family_history")
                else tr("No", "لا")
            ),
        )

        # ----------------------------------------------------
        # CHARTS
        # ----------------------------------------------------

        st.markdown("---")

        st.markdown(
            "### " + tr(
                "Indicator visualizations",
                "الرسوم التوضيحية للمؤشرات",
            )
        )

        chart_jobs = [

            (
                tr("Glucose reference", "النطاق المرجعي للجلوكوز"),
                lambda: glucose_reference_chart(
                    float(patient_data.get("glucose", 0)),
                    str(patient_data.get("glucose_type", "Unknown")),
                ),
            ),

            (
                tr("BMI reference", "مؤشر كتلة الجسم"),
                lambda: bmi_reference_chart(
                    float(patient_data.get("bmi", 0))
                ),
            ),

            (
                tr("Health indicators", "المؤشرات الصحية"),
                lambda: indicator_bar_chart(patient_data),
            ),

            (
                tr("Triggered rules", "القواعد المنطبقة"),
                lambda: triggered_rules_chart(result),
            ),
        ]

        for start in (0, 2):

            chart_cols = st.columns(2)

            for offset, (chart_title, chart_fn) in enumerate(
                chart_jobs[start:start + 2]
            ):

                with chart_cols[offset]:

                    st.markdown(f"#### {chart_title}")

                    try:

                        figure = chart_fn()

                        if figure is not None:

                            st.pyplot(
                                figure,
                                use_container_width=True,
                            )

                            plt.close(figure)

                    except Exception as exc:

                        st.info(
                            tr(
                                f"This chart is currently unavailable: {exc}",
                                f"هذا الرسم غير متاح حالياً: {exc}",
                            )
                        )

        # ----------------------------------------------------
        # WARNINGS
        # ----------------------------------------------------

        warnings = result.get("warnings", []) or []

        if warnings:

            st.markdown(
                "### " + tr("Important notices", "تنبيهات مهمة")
            )

            for warning in warnings:

                if isinstance(warning, dict):

                    message = (
                        warning.get("message")
                        or warning.get("description")
                        or warning.get("text")
                        or str(warning)
                    )

                else:

                    message = str(warning)

                st.warning(message)

        # ----------------------------------------------------
        # RECOMMENDATIONS
        # ----------------------------------------------------

        recommendations = (
            result.get("recommendations", []) or []
        )

        if recommendations:

            st.markdown(
                "### " + tr("Recommendations", "التوصيات")
            )

            for recommendation in recommendations:

                if isinstance(recommendation, dict):

                    title = (
                        recommendation.get("title")
                        or recommendation.get("name")
                        or tr("Recommendation", "توصية")
                    )

                    message = (
                        recommendation.get("message")
                        or recommendation.get("description")
                        or recommendation.get("text")
                        or ""
                    )

                    st.markdown(f"**{title}**")

                    if message:
                        st.write(message)

                else:

                    st.markdown(f"- {recommendation}")

        # ----------------------------------------------------
        # TRIGGERED RULES
        # ----------------------------------------------------

        triggered_rules = (
            result.get("triggered_rules", []) or []
        )

        if triggered_rules:

            with st.expander(
                tr(
                    "View triggered rule details",
                    "عرض تفاصيل القواعد المنطبقة",
                )
            ):

                for rule in triggered_rules:

                    if isinstance(rule, dict):

                        rule_id = (
                            rule.get("id")
                            or rule.get("rule_id")
                            or ""
                        )

                        rule_name = (
                            rule.get("name")
                            or rule.get("title")
                            or ""
                        )

                        description = (
                            rule.get("description")
                            or rule.get("reason")
                            or rule.get("message")
                            or ""
                        )

                        st.markdown(
                            f"**{rule_id} {rule_name}**"
                        )

                        if description:
                            st.write(description)

                    else:

                        st.write(rule)

        # ----------------------------------------------------
        # TECHNICAL DETAILS
        # ----------------------------------------------------

        with st.expander(
            tr(
                "Technical assessment details",
                "التفاصيل الفنية للتقييم",
            )
        ):

            st.write(
                {
                    "schema_version": payload.get("schema_version"),
                    "engine_type": payload.get("engine_type"),
                    "engine_version": result.get("engine_version"),
                    "data_quality": result.get("data_quality"),
                    "safety_flags": result.get("safety_flags"),
                }
            )

            st.json(
                result.get("rule_audit", {})
            )

        # ----------------------------------------------------
        # EXPORT REPORT
        # ----------------------------------------------------

        st.markdown("---")

        st.markdown(
            "### " + tr("Export report", "تصدير التقرير")
        )

        d1, d2 = st.columns(2)

        with d1:

            st.download_button(
                tr("Download JSON", "تحميل JSON"),
                data=json.dumps(
                    payload,
                    ensure_ascii=False,
                    indent=2,
                    default=str,
                ),
                file_name="glycosense_assessment.json",
                mime="application/json",
                use_container_width=True,
            )

        with d2:

            try:

                markdown_report = assessment_markdown(payload)

            except Exception:

                markdown_report = json.dumps(
                    payload,
                    ensure_ascii=False,
                    indent=2,
                    default=str,
                )

            st.download_button(
                tr(
                    "Download report (Markdown)",
                    "تحميل التقرير (Markdown)",
                ),
                data=markdown_report,
                file_name="glycosense_report.md",
                mime="text/markdown",
                use_container_width=True,
            )

        # ----------------------------------------------------
        # MEDICAL DISCLAIMER
        # ----------------------------------------------------

        st.markdown(
            f"""
            <div class="notice">
                {
                    tr(
                        "Clinical note: GlycoSense is a rule-based educational "
                        "screening tool. A screening indicator is not a diagnosis. "
                        "Glucose findings may require repeat testing and confirmation "
                        "by a qualified healthcare professional. Seek prompt medical "
                        "guidance for concerning symptoms or markedly abnormal readings.",
                        "ملاحظة طبية: GlycoSense أداة فحص تعليمية تعتمد على قواعد محددة. "
                        "المؤشر الناتج ليس تشخيصاً. قد تتطلب نتائج الجلوكوز إعادة القياس "
                        "والتأكيد بواسطة مختص رعاية صحية. اطلب المشورة الطبية سريعاً "
                        "عند وجود أعراض مقلقة أو قراءات شديدة الارتفاع أو الانخفاض.",
                    )
                }
            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.button(
            tr("Back to assessment", "العودة إلى التقييم"),
            type="primary",
        ):

            go_to_input()
            st.rerun()

        st.markdown(
            f"""
            <div class="footer">
                {
                    tr(
                        "Generated by GlycoSense · Educational use only",
                        "تم إنشاء التقرير بواسطة GlycoSense · للاستخدام التعليمي فقط",
                    )
                }
            </div>
            """,
            unsafe_allow_html=True,
    )
