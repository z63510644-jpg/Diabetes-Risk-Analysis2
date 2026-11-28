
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
    if st.session_state.language == "العربية":
        return ar
    return en


# ============================================================
# APPLICATION FUNCTIONS
# ============================================================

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
    st.session_state.page = "Assessment"


def submit_assessment():

    height_m = float(st.session_state.height_cm) / 100

    bmi = (
        float(st.session_state.weight_kg)
        / (height_m ** 2)
    )

    patient_data = {
        "age": int(st.session_state.age),
        "glucose": float(st.session_state.glucose),
        "glucose_type": st.session_state.glucose_type,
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

    st.session_state.page = "Results"


# ============================================================
# SCENARIO LIBRARY
# ============================================================

@st.dialog("Scenario Library", width="large")
def scenario_library():

    st.caption(
        tr(
            "Explore synthetic profiles for demonstration purposes. "
            "These are not real patient records.",
            "استكشف الحالات التجريبية الافتراضية. "
            "هذه ليست بيانات مرضى حقيقيين.",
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
        tr("Select a scenario", "اختر حالة تجريبية"),
        case_keys,
        format_func=lambda key: labels[key],
        key="scenario_selected",
    )

    profile = DEMO_CASES[selected_key]
    data = profile["data"]

    height_m = data["height_cm"] / 100
    bmi = data["weight_kg"] / (height_m ** 2)

    st.subheader(labels[selected_key])

    st.write(
        profile["description_ar"]
        if st.session_state.language == "العربية"
        else profile["description_en"]
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        tr("Age", "العمر"),
        f'{data["age"]} {tr("years", "سنة")}',
    )

    col2.metric(
        tr("Glucose", "الجلوكوز"),
        f'{data["glucose"]:g} mg/dL',
    )

    col3.metric(
        "BMI",
        f"{bmi:.2f}",
    )

    col4.metric(
        tr("Blood pressure", "ضغط الدم"),
        f'{data["systolic_bp"]}/{data["diastolic_bp"]}',
    )

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        st.write(
            f'**{tr("Measurement", "نوع القياس")}:** '
            f'{data["glucose_type"]}'
        )

        st.write(
            f'**{tr("Height", "الطول")}:** '
            f'{data["height_cm"]} cm'
        )

        st.write(
            f'**{tr("Weight", "الوزن")}:** '
            f'{data["weight_kg"]} kg'
        )

    with col2:
        st.write(
            f'**{tr("Family history", "تاريخ عائلي")}:** '
            f'{tr("Yes", "نعم") if data["family_history"] else tr("No", "لا")}'
        )

        st.write(
            f'**{tr("Insulin", "الإنسولين")}:** '
            f'{data["insulin"] if data["insulin"] is not None else tr("Not provided", "غير متاح")}'
        )

    st.info(
        tr(
            "Synthetic demonstration data only.",
            "بيانات افتراضية للتوضيح فقط.",
        )
    )

    if st.button(
        tr("Load this scenario", "تحميل الحالة"),
        type="primary",
        use_container_width=True,
    ):
        load_demo(selected_key)
        st.rerun()


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.title("🩺 GlycoSense")

    st.caption("DIABETES RISK ANALYSIS")

    st.divider()

    language = st.radio(
        tr("Language", "اللغة"),
        ["English", "العربية"],
        index=(
            0
            if st.session_state.language == "English"
            else 1
        ),
        horizontal=True,
    )

    if language != st.session_state.language:
        st.session_state.language = language
        st.rerun()

    st.divider()

    st.subheader(tr("Navigation", "التنقل"))

    selected_page = st.radio(
        tr("Workspace", "مساحة العمل"),
        ["Assessment", "Results"],
        index=(
            0
            if st.session_state.page == "Assessment"
            else 1
        ),
    )

    st.session_state.page = selected_page

    st.divider()

    st.caption(tr("ENGINE INFORMATION", "معلومات المحرك"))

    st.write("Rule-based engine")
    st.write("Version 2.0")
    st.write("27 assessment rules")

    st.caption(
        tr(
            "Educational screening support",
            "أداة تعليمية للمساعدة في الفحص",
        )
    )


# ============================================================
# TOP HEADER
# ============================================================

header_col1, header_col2 = st.columns([4, 1])

with header_col1:
    st.title("GlycoSense")
    st.caption(
        tr(
            "Health Intelligence Platform",
            "منصة الذكاء الصحي",
        )
    )

with header_col2:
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

    st.divider()

    st.title(
        tr(
            "Understand your health indicators",
            "افهم مؤشراتك الصحية",
        )
    )

    st.write(
        tr(
            "A structured educational assessment of glucose, BMI, "
            "blood pressure and other relevant indicators.",
            "تقييم تعليمي منظم للجلوكوز ومؤشر كتلة الجسم وضغط الدم "
            "وبعض المؤشرات الصحية الأخرى.",
        )
    )

    st.info(
        tr(
            "This platform supports educational screening. "
            "It does not replace medical diagnosis.",
            "هذه المنصة مخصصة للمساعدة التعليمية في الفحص، "
            "ولا تستبدل التشخيص الطبي.",
        )
    )

    st.divider()

    title_col, button_col = st.columns([3, 1])

    with title_col:
        st.subheader(
            tr("Patient assessment", "تقييم الحالة")
        )

    with button_col:
        if st.button(
            "✦ " + tr("Scenario Library", "الحالات التجريبية"),
            use_container_width=True,
        ):
            scenario_library()

    if st.session_state.demo_loaded:

        st.success(
            tr(
                "Synthetic scenario loaded. You can edit the values.",
                "تم تحميل حالة تجريبية. يمكنك تعديل البيانات.",
            )
        )

    # --------------------------------------------------------
    # PATIENT INPUT FORM
    # --------------------------------------------------------

    with st.form("patient_assessment_form"):

        st.subheader(
            tr("Basic information", "البيانات الأساسية")
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            st.number_input(
                tr("Age (years)", "العمر (سنة)"),
                min_value=1,
                max_value=120,
                step=1,
                key="age",
            )

        with col2:
            st.number_input(
                tr("Height (cm)", "الطول (سم)"),
                min_value=80.0,
                max_value=230.0,
                step=1.0,
                key="height_cm",
            )

        with col3:
            st.number_input(
                tr("Weight (kg)", "الوزن (كجم)"),
                min_value=20.0,
                max_value=300.0,
                step=0.5,
                key="weight_kg",
            )

        st.divider()

        st.subheader(
            tr("Glucose measurement", "قياس الجلوكوز")
        )

        col1, col2 = st.columns(2)

        with col1:
            st.number_input(
                tr("Glucose (mg/dL)", "الجلوكوز (مجم/ديسيلتر)"),
                min_value=1.0,
                max_value=700.0,
                step=1.0,
                key="glucose",
            )

        with col2:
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

        st.divider()

        st.subheader(
            tr("Additional indicators", "مؤشرات إضافية")
        )

        col1, col2 = st.columns(2)

        with col1:
            st.number_input(
                tr("Systolic BP (mmHg)", "الضغط الانقباضي"),
                min_value=50,
                max_value=280,
                step=1,
                key="systolic_bp",
            )

        with col2:
            st.number_input(
                tr("Diastolic BP (mmHg)", "الضغط الانبساطي"),
                min_value=30,
                max_value=180,
                step=1,
                key="diastolic_bp",
            )

        st.number_input(
            tr("Insulin (optional)", "الإنسولين (اختياري)"),
            min_value=0.0,
            max_value=500.0,
            step=0.1,
            value=st.session_state.insulin,
            key="insulin",
        )

        st.checkbox(
            tr(
                "Family history of diabetes",
                "وجود تاريخ عائلي لمرض السكري",
            ),
            key="family_history",
        )

        height_m = st.session_state.height_cm / 100

        bmi_preview = (
            st.session_state.weight_kg
            / (height_m ** 2)
        )

        st.metric(
            tr("Calculated BMI", "مؤشر كتلة الجسم المحسوب"),
            f"{bmi_preview:.2f}",
        )

        st.divider()

        col1, col2 = st.columns([3, 1])

        with col1:
            submitted = st.form_submit_button(
                tr("Run assessment", "تشغيل التقييم"),
                type="primary",
                use_container_width=True,
            )

        with col2:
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

    st.divider()

    st.caption(
        tr(
            "GlycoSense · Educational use only",
            "GlycoSense · للاستخدام التعليمي فقط",
        )
    )


# ============================================================
# RESULTS PAGE
# ============================================================

elif st.session_state.page == "Results":

    payload = st.session_state.assessment_payload

    if not payload:

        st.warning(
            tr(
                "No assessment is available. Please enter measurements first.",
                "لا يوجد تقييم متاح. أدخل القياسات أولاً.",
            )
        )

        if st.button(
            tr("Go to assessment", "العودة للتقييم"),
            type="primary",
        ):
            st.session_state.page = "Assessment"
            st.rerun()

    else:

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

        summary = result.get("summary", "")

        if isinstance(summary, dict):
            summary = (
                summary.get("message")
                or summary.get("text")
                or summary.get("description")
                or ""
            )

        st.divider()

        st.title(
            tr("Assessment report", "تقرير التقييم")
        )

        st.write(
            tr(
                "Review the assessment classification and individual health indicators.",
                "راجع التصنيف ومؤشرات الحالة الصحية بشكل منفصل.",
            )
        )

        # ----------------------------------------------------
        # CLASSIFICATION
        # ----------------------------------------------------

        st.subheader(
            tr("Overall classification", "التصنيف العام")
        )

        with st.container(border=True):

            st.subheader(str(classification))

            if summary:
                st.write(summary)

        # ----------------------------------------------------
        # PATIENT SUMMARY
        # ----------------------------------------------------

        st.subheader(
            tr("Patient summary", "ملخص بيانات الحالة")
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            tr("Age", "العمر"),
            f'{patient_data.get("age", "—")} {tr("years", "سنة")}',
        )

        col2.metric(
            tr("Glucose", "الجلوكوز"),
            f'{patient_data.get("glucose", "—")} mg/dL',
        )

        col3.metric(
            "BMI",
            f'{patient_data.get("bmi", "—")}',
        )

        col1, col2 = st.columns(2)

        col1.metric(
            tr("Blood pressure", "ضغط الدم"),
            (
                f'{patient_data.get("systolic_bp", "—")}'
                f'/{patient_data.get("diastolic_bp", "—")}'
            ),
        )

        col2.metric(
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

        st.divider()

        st.subheader(
            tr("Indicator visualizations", "الرسوم التوضيحية")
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

            columns = st.columns(2)

            for index, (chart_title, chart_function) in enumerate(
                chart_jobs[start:start + 2]
            ):

                with columns[index]:

                    st.markdown(f"#### {chart_title}")

                    try:

                        figure = chart_function()

                        if figure is not None:
                            st.pyplot(
                                figure,
                                use_container_width=True,
                            )

                            plt.close(figure)

                    except Exception as error:

                        st.warning(
                            tr(
                                f"Chart unavailable: {error}",
                                f"الرسم غير متاح حالياً: {error}",
                            )
                        )

        # ----------------------------------------------------
        # WARNINGS
        # ----------------------------------------------------

        warnings = result.get("warnings", []) or []

        if warnings:

            st.divider()

            st.subheader(
                tr("Important notices", "تنبيهات مهمة")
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

            st.divider()

            st.subheader(
                tr("Recommendations", "التوصيات")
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

                    with st.container(border=True):

                        st.markdown(f"**{title}**")

                        if message:
                            st.write(message)

                else:
                    st.write(f"• {recommendation}")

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

                        explanation = (
                            rule.get("explanation")
                            or rule.get("description")
                            or rule.get("reason")
                            or rule.get("message")
                            or ""
                        )

                        st.markdown(
                            f"**{rule_id} {rule_name}**"
                        )

                        if explanation:
                            st.write(explanation)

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

        st.divider()

        st.subheader(
            tr("Export report", "تصدير التقرير")
        )

        col1, col2 = st.columns(2)

        with col1:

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

        with col2:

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

        st.divider()

        st.info(
            tr(
                "Clinical note: GlycoSense is an educational, "
                "rule-based screening tool. A screening indicator "
                "is not a diagnosis. Glucose findings may require "
                "repeat testing and confirmation by a qualified "
                "healthcare professional.",
                "ملاحظة طبية: GlycoSense أداة فحص تعليمية تعتمد على "
                "قواعد محددة. المؤشر الناتج ليس تشخيصاً. قد تتطلب "
                "نتائج الجلوكوز إعادة القياس والتأكيد بواسطة مختص "
                "رعاية صحية.",
            )
        )

        if st.button(
            tr("Back to assessment", "العودة إلى التقييم"),
            type="primary",
        ):
            st.session_state.page = "Assessment"
            st.rerun()

        st.caption(
            "GlycoSense · Educational use only"
        )
