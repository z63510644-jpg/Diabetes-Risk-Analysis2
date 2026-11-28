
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
    page_title="GlycoSense | Health Assessment",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ============================================================
# SESSION STATE
# ============================================================

FORM_KEYS = (
    "age",
    "glucose",
    "glucose_type",
    "height_cm",
    "weight_kg",
    "systolic_bp",
    "diastolic_bp",
    "family_history",
    "insulin_value",
)

DEFAULTS: dict[str, Any] = {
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
    "insulin_value": 0.0,
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


def is_arabic() -> bool:
    return st.session_state.language == "العربية"


def tr(en: str, ar: str) -> str:
    return ar if is_arabic() else en


def reset_assessment() -> None:
    for key in FORM_KEYS:
        st.session_state[key] = DEFAULTS[key]

    st.session_state.assessment_payload = None
    st.session_state.demo_loaded = False
    st.session_state.page = "Assessment"


def load_demo(case_key: str) -> None:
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
    ):
        st.session_state[key] = data[key]

    insulin = data.get("insulin")
    st.session_state.insulin_value = (
        0.0 if insulin is None else float(insulin)
    )

    st.session_state.assessment_payload = None
    st.session_state.demo_loaded = True
    st.session_state.page = "Assessment"


def build_patient_data() -> dict[str, Any]:
    height_m = float(st.session_state.height_cm) / 100
    bmi = float(st.session_state.weight_kg) / (height_m ** 2)

    insulin_value = float(st.session_state.insulin_value)

    return {
        "age": int(st.session_state.age),
        "glucose": float(st.session_state.glucose),
        "glucose_type": str(st.session_state.glucose_type),
        "bmi": round(bmi, 2),
        "systolic_bp": int(st.session_state.systolic_bp),
        "diastolic_bp": int(st.session_state.diastolic_bp),
        "family_history": bool(st.session_state.family_history),
        "insulin": insulin_value if insulin_value > 0 else None,
    }


def run_current_assessment() -> None:
    patient_data = build_patient_data()
    st.session_state.assessment_payload = run_assessment(patient_data)
    st.session_state.page = "Results"


# ============================================================
# RESULT INTERPRETATION
# ============================================================

def glucose_interpretation(
    patient_data: dict[str, Any]
) -> tuple[str, str, str]:

    age = int(patient_data.get("age", 0))
    glucose_type = str(
        patient_data.get("glucose_type", "Unknown")
    ).lower()

    glucose = float(patient_data.get("glucose", 0))

    if age < 20:
        return (
            tr(
                "Adult reference thresholds are not applied",
                "لا تُطبق هنا الحدود المرجعية الخاصة بالبالغين"
            ),
            tr(
                "This assessment engine is designed for adults aged 20 and above. "
                "The result should not be interpreted using adult glucose thresholds.",
                "محرك التقييم مصمم للبالغين من عمر 20 سنة فأكثر، لذلك لا ينبغي "
                "تفسير النتيجة باستخدام الحدود المرجعية الخاصة بالبالغين."
            ),
            "info",
        )

    if glucose_type == "fasting":

        if glucose < 70:
            return (
                tr(
                    "Low glucose reading",
                    "قراءة جلوكوز منخفضة"
                ),
                tr(
                    "The entered fasting glucose is below 70 mg/dL. This is a low "
                    "reading, not a reassuring diabetes-screening result. If this "
                    "is a real measurement, discuss it with a healthcare professional, "
                    "especially if there are symptoms.",
                    "قراءة السكر الصائم أقل من 70 مجم/ديسيلتر. هذه قراءة منخفضة "
                    "وليست نتيجة مطمئنة لفحص السكري. إذا كانت هذه قراءة فعلية، "
                    "فناقشها مع مختص رعاية صحية، خصوصاً عند وجود أعراض."
                ),
                "warning",
            )

        if glucose < 100:
            return (
                tr(
                    "Within the usual fasting reference range",
                    "ضمن النطاق المرجعي المعتاد لسكر الصائم"
                ),
                tr(
                    "This fasting value is below 100 mg/dL and is within the usual "
                    "reference range. One reading alone cannot confirm that a person "
                    "does not have diabetes.",
                    "هذه القراءة أقل من 100 مجم/ديسيلتر وتقع ضمن النطاق المرجعي "
                    "المعتاد لسكر الصائم. قراءة واحدة وحدها لا تثبت خلو الشخص من السكري."
                ),
                "success",
            )

        if glucose < 126:
            return (
                tr(
                    "Elevated fasting glucose indicator",
                    "مؤشر سكر صائم مرتفع عن الطبيعي"
                ),
                tr(
                    "A fasting value from 100 to 125 mg/dL falls in the impaired "
                    "fasting glucose range. This is not, by itself, a diabetes diagnosis; "
                    "follow-up testing may be needed.",
                    "قراءة الصائم من 100 إلى 125 مجم/ديسيلتر تقع ضمن نطاق اختلال "
                    "سكر الصائم. هذا لا يمثل تشخيصاً للسكري بمفرده، وقد يلزم إجراء "
                    "فحوصات متابعة."
                ),
                "warning",
            )

        return (
            tr(
                "High fasting glucose indicator",
                "مؤشر سكر صائم مرتفع"
            ),
            tr(
                "A fasting value of 126 mg/dL or higher is in the diabetes-range "
                "threshold. This screening result is not a diagnosis; confirmation "
                "with appropriate clinical testing is required.",
                "قراءة الصائم التي تبلغ 126 مجم/ديسيلتر أو أكثر تقع ضمن الحد "
                "المرتبط بالسكري. نتيجة الفحص هذه ليست تشخيصاً، ويلزم تأكيدها "
                "بفحوصات طبية مناسبة."
            ),
            "error",
        )

    if glucose_type == "random":
        return (
            tr(
                "Random glucose reading",
                "قراءة سكر عشوائي"
            ),
            tr(
                "Fasting glucose thresholds cannot be applied to a random reading. "
                "Interpretation depends on the clinical context and may require "
                "appropriate follow-up testing.",
                "لا يمكن تطبيق الحدود المرجعية لسكر الصائم على القراءة العشوائية. "
                "يعتمد التفسير على الحالة الصحية وقد يتطلب فحوصات متابعة مناسبة."
            ),
            "info",
        )

    return (
        tr(
            "Measurement type is unknown",
            "نوع قياس الجلوكوز غير معروف"
        ),
        tr(
            "The system cannot select the correct glucose reference range until "
            "the measurement type is known.",
            "لا يستطيع النظام اختيار النطاق المرجعي الصحيح قبل معرفة نوع القياس."
        ),
        "info",
    )


def show_notice(level: str, message: str) -> None:

    if level == "success":
        st.success(message)

    elif level == "warning":
        st.warning(message)

    elif level == "error":
        st.error(message)

    else:
        st.info(message)


def safe_text(value: Any) -> str:

    if value is None:
        return ""

    if isinstance(value, (dict, list)):
        return json.dumps(
            value,
            ensure_ascii=False,
            default=str
        )

    return str(value)


# ============================================================
# TOP NAVIGATION
# ============================================================

top_left, top_right = st.columns([4, 1])

with top_left:

    st.title("🩺 GlycoSense")

    st.caption(
        tr(
            "A clear view of glucose and related health indicators",
            "قراءة واضحة للجلوكوز والمؤشرات الصحية المرتبطة به"
        )
    )

with top_right:

    language_choice = st.selectbox(
        tr("Language", "اللغة"),
        ["English", "العربية"],
        index=0 if not is_arabic() else 1,
        label_visibility="collapsed",
        key="language_selector",
    )

    if language_choice != st.session_state.language:
        st.session_state.language = language_choice
        st.rerun()


nav_col, action_col = st.columns([4, 1])

with nav_col:

    selected_page = st.radio(
        tr("Workspace", "مساحة العمل"),
        ["Assessment", "Results"],
        index=0 if st.session_state.page == "Assessment" else 1,
        horizontal=True,
        label_visibility="collapsed",
        key="main_navigation",
    )

    if selected_page != st.session_state.page:
        st.session_state.page = selected_page
        st.rerun()

with action_col:

    if st.button(
        tr("＋ New assessment", "＋ تقييم جديد"),
        use_container_width=True,
    ):
        reset_assessment()
        st.rerun()

st.divider()


# ============================================================
# ASSESSMENT PAGE
# ============================================================

if st.session_state.page == "Assessment":

    st.header(
        tr("Patient assessment", "تقييم الحالة")
    )

    st.write(
        tr(
            "Enter the available measurements. GlycoSense evaluates each indicator "
            "separately and does not generate a diagnosis or a fabricated risk score.",
            "أدخل القياسات المتاحة. يقوم GlycoSense بتقييم كل مؤشر بشكل منفصل، "
            "ولا يصدر تشخيصاً أو نسبة خطورة تقديرية غير حقيقية."
        )
    )

    with st.container(border=True):

        st.info(
            tr(
                "Educational screening only · Not a substitute for professional medical care",
                "للفحص التعليمي فقط · لا يغني عن الرعاية الطبية المتخصصة"
            )
        )

    # --------------------------------------------------------
    # DEMONSTRATION CASES
    # --------------------------------------------------------

    with st.expander(
        tr(
            "Try a synthetic demonstration case",
            "جرّب حالة تجريبية افتراضية"
        ),
        expanded=False,
    ):

        st.caption(
            tr(
                "All profiles below are synthetic examples, not real patient records.",
                "جميع الحالات التالية أمثلة افتراضية وليست سجلات لمرضى حقيقيين."
            )
        )

        scenario_keys = list(DEMO_CASES.keys())

        scenario_labels = {
            key: (
                DEMO_CASES[key]["name_ar"]
                if is_arabic()
                else DEMO_CASES[key]["name_en"]
            )
            for key in scenario_keys
        }

        selected_scenario = st.selectbox(
            tr("Select a case", "اختر حالة"),
            scenario_keys,
            format_func=lambda key: scenario_labels[key],
            key="scenario_choice",
        )

        selected_profile = DEMO_CASES[selected_scenario]

        st.write(
            selected_profile["description_ar"]
            if is_arabic()
            else selected_profile["description_en"]
        )

        if st.button(
            tr(
                "Load example into the form",
                "تحميل المثال في النموذج"
            ),
            key="load_demo_button",
            use_container_width=True,
        ):
            load_demo(selected_scenario)
            st.rerun()

    if st.session_state.demo_loaded:

        st.success(
            tr(
                "A synthetic case is loaded. You can review or change its values.",
                "تم تحميل حالة افتراضية. يمكنك مراجعة القيم أو تعديلها."
            )
        )

    # --------------------------------------------------------
    # RESET
    # --------------------------------------------------------

    reset_col, hint_col = st.columns([1, 3])

    with reset_col:

        if st.button(
            tr("Reset fields", "إعادة ضبط الحقول"),
            use_container_width=True,
        ):
            reset_assessment()
            st.rerun()

    with hint_col:

        st.caption(
            tr(
                "Fields marked optional can be left empty or at their default value.",
                "يمكن ترك القياسات الاختيارية دون إدخال."
            )
        )

    # --------------------------------------------------------
    # FORM
    # --------------------------------------------------------

    with st.form(
        "glycosense_assessment_form",
        clear_on_submit=False
    ):

        st.subheader(
            tr(
                "01 · Basic information",
                "01 · البيانات الأساسية"
            )
        )

        c1, c2, c3 = st.columns(3)

        with c1:

            st.number_input(
                tr("Age (years)", "العمر (سنة)"),
                min_value=1,
                max_value=120,
                step=1,
                key="age",
            )

        with c2:

            st.number_input(
                tr("Height (cm)", "الطول (سم)"),
                min_value=80.0,
                max_value=230.0,
                step=1.0,
                key="height_cm",
            )

        with c3:

            st.number_input(
                tr("Weight (kg)", "الوزن (كجم)"),
                min_value=20.0,
                max_value=300.0,
                step=0.5,
                key="weight_kg",
            )

        height_m_preview = float(
            st.session_state.height_cm
        ) / 100

        bmi_preview = (
            float(st.session_state.weight_kg)
            / (height_m_preview ** 2)
        )

        st.metric(
            tr(
                "Calculated BMI",
                "مؤشر كتلة الجسم المحسوب"
            ),
            f"{bmi_preview:.1f}",
            help=tr(
                "BMI is displayed as a separate indicator and does not change glucose classification.",
                "يُعرض مؤشر كتلة الجسم كمؤشر مستقل ولا يغيّر تصنيف الجلوكوز."
            ),
        )

        st.divider()

        st.subheader(
            tr(
                "02 · Glucose measurement",
                "02 · قياس الجلوكوز"
            )
        )

        g1, g2 = st.columns(2)

        with g1:

            st.number_input(
                tr(
                    "Glucose (mg/dL)",
                    "الجلوكوز (مجم/ديسيلتر)"
                ),
                min_value=1.0,
                max_value=700.0,
                step=1.0,
                key="glucose",
            )

        with g2:

            st.selectbox(
                tr(
                    "Measurement type",
                    "نوع القياس"
                ),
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
            tr(
                "03 · Other indicators",
                "03 · مؤشرات أخرى"
            )
        )

        b1, b2 = st.columns(2)

        with b1:

            st.number_input(
                tr(
                    "Systolic blood pressure (mmHg)",
                    "ضغط الدم الانقباضي (mmHg)"
                ),
                min_value=50,
                max_value=280,
                step=1,
                key="systolic_bp",
            )

        with b2:

            st.number_input(
                tr(
                    "Diastolic blood pressure (mmHg)",
                    "ضغط الدم الانبساطي (mmHg)"
                ),
                min_value=30,
                max_value=180,
                step=1,
                key="diastolic_bp",
            )

        st.number_input(
            tr(
                "Insulin (optional — enter 0 if unavailable)",
                "الإنسولين (اختياري — اتركه 0 إذا لم يكن متاحاً)"
            ),
            min_value=0.0,
            max_value=500.0,
            step=0.1,
            key="insulin_value",
            help=tr(
                "This value is omitted from the assessment when left at 0.",
                "لن تُرسل هذه القيمة إلى التقييم إذا تُركت عند 0."
            ),
        )

        st.checkbox(
            tr(
                "Family history of diabetes",
                "وجود تاريخ عائلي لمرض السكري"
            ),
            key="family_history",
        )

        st.divider()

        submitted = st.form_submit_button(
            tr(
                "Run assessment",
                "تشغيل التقييم"
            ),
            type="primary",
            use_container_width=True,
        )

    if submitted:

        try:
            run_current_assessment()
            st.rerun()

        except Exception as exc:

            st.error(
                tr(
                    f"The assessment could not be completed: {exc}",
                    f"تعذر إكمال التقييم: {exc}"
                )
            )

    st.divider()

    st.caption(
        "GlycoSense · Educational use only"
    )


# ============================================================
# RESULTS PAGE
# ============================================================

elif st.session_state.page == "Results":

    payload = st.session_state.assessment_payload

    if not payload:

        st.warning(
            tr(
                "There is no saved assessment yet. Enter measurements to generate a report.",
                "لا يوجد تقييم محفوظ حتى الآن. أدخل القياسات لإنشاء التقرير."
            )
        )

        if st.button(
            tr(
                "Go to assessment",
                "الانتقال إلى التقييم"
            ),
            type="primary",
        ):
            st.session_state.page = "Assessment"
            st.rerun()

    else:

        result = payload.get("analysis") or {}
        patient_data = payload.get("patient_data") or {}

        if not isinstance(result, dict):
            result = {}

        if not isinstance(patient_data, dict):
            patient_data = {}

        st.header(
            tr(
                "Assessment results",
                "نتائج التقييم"
            )
        )

        st.caption(
            tr(
                "The glucose interpretation is shown first. Other indicators are reviewed independently.",
                "يظهر تفسير الجلوكوز أولاً، ثم تُراجع المؤشرات الأخرى بشكل مستقل."
            )
        )

        # ----------------------------------------------------
        # CLEAR GLUCOSE RESULT
        # ----------------------------------------------------

        glucose_title, glucose_message, glucose_level = (
            glucose_interpretation(patient_data)
        )

        with st.container(border=True):

            st.subheader(
                tr(
                    "Glucose result",
                    "نتيجة الجلوكوز"
                )
            )

            show_notice(
                glucose_level,
                glucose_title
            )

            st.write(glucose_message)

            st.metric(
                tr(
                    "Recorded glucose",
                    "قراءة الجلوكوز المسجلة"
                ),
                f'{patient_data.get("glucose", "—")} mg/dL',
            )

        # ----------------------------------------------------
        # ENGINE CLASSIFICATION
        # ----------------------------------------------------

        classification = (
            result.get("classification_label")
            or result.get("classification")
            or tr(
                "Insufficient data",
                "بيانات غير كافية"
            )
        )

        summary = result.get("summary", "")

        if isinstance(summary, dict):

            summary = (
                summary.get("message")
                or summary.get("text")
                or summary.get("description")
                or ""
            )

        st.subheader(
            tr(
                "Engine screening classification",
                "تصنيف محرك الفحص"
            )
        )

        with st.container(border=True):

            st.markdown(
                f"**{safe_text(classification)}**"
            )

            if summary:
                st.write(safe_text(summary))

            st.caption(
                tr(
                    "This is a rule-based screening category, not a medical diagnosis.",
                    "هذا تصنيف ناتج عن قواعد فحص، وليس تشخيصاً طبياً."
                )
            )

        # ----------------------------------------------------
        # MEASUREMENTS SUMMARY
        # ----------------------------------------------------

        st.subheader(
            tr(
                "Measurements summary",
                "ملخص القياسات"
            )
        )

        m1, m2, m3 = st.columns(3)

        m1.metric(
            tr("Age", "العمر"),
            f'{patient_data.get("age", "—")} {tr("years", "سنة")}',
        )

        m2.metric(
            tr("BMI", "مؤشر كتلة الجسم"),
            f'{patient_data.get("bmi", "—")}',
        )

        m3.metric(
            tr("Blood pressure", "ضغط الدم"),
            (
                f'{patient_data.get("systolic_bp", "—")}'
                f'/{patient_data.get("diastolic_bp", "—")}'
            ),
        )

        m4, m5 = st.columns(2)

        m4.metric(
            tr(
                "Measurement type",
                "نوع القياس"
            ),
            tr(
                str(patient_data.get("glucose_type", "Unknown")),
                {
                    "Fasting": "صائم",
                    "Random": "عشوائي",
                    "Unknown": "غير معروف",
                }.get(
                    str(patient_data.get("glucose_type", "Unknown")),
                    "غير معروف"
                ),
            ),
        )

        m5.metric(
            tr(
                "Family history",
                "تاريخ عائلي"
            ),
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
            tr(
                "Indicator visualizations",
                "الرسوم التوضيحية للمؤشرات"
            )
        )

        chart_jobs = [

            (
                tr(
                    "Glucose reference",
                    "النطاق المرجعي للجلوكوز"
                ),
                lambda: glucose_reference_chart(
                    float(patient_data.get("glucose", 0)),
                    str(patient_data.get("glucose_type", "Unknown")),
                ),
            ),

            (
                tr(
                    "BMI reference",
                    "مؤشر كتلة الجسم"
                ),
                lambda: bmi_reference_chart(
                    float(patient_data.get("bmi", 0))
                ),
            ),

            (
                tr(
                    "Blood pressure and indicators",
                    "ضغط الدم والمؤشرات"
                ),
                lambda: indicator_bar_chart(patient_data),
            ),

            (
                tr(
                    "Triggered assessment rules",
                    "قواعد التقييم المنطبقة"
                ),
                lambda: triggered_rules_chart(result),
            ),
        ]

        for start in (0, 2):

            chart_columns = st.columns(2)

            for index, (chart_title, chart_function) in enumerate(
                chart_jobs[start:start + 2]
            ):

                with chart_columns[index]:

                    st.markdown(
                        f"**{chart_title}**"
                    )

                    figure = None

                    try:

                        figure = chart_function()

                        if figure is not None:

                            st.pyplot(
                                figure,
                                use_container_width=True,
                            )

                        else:

                            st.info(
                                tr(
                                    "No chart data available.",
                                    "لا تتوفر بيانات كافية للرسم."
                                )
                            )

                    except Exception:

                        st.info(
                            tr(
                                "This visualization is unavailable for the current data.",
                                "هذا الرسم غير متاح للبيانات الحالية."
                            )
                        )

                    finally:

                        if figure is not None:
                            plt.close(figure)

        # ----------------------------------------------------
        # WARNINGS
        # ----------------------------------------------------

        warnings = result.get("warnings") or []

        if warnings:

            st.divider()

            st.subheader(
                tr(
                    "Important notices",
                    "تنبيهات مهمة"
                )
            )

            for warning in warnings:

                if isinstance(warning, dict):

                    message = (
                        warning.get("message")
                        or warning.get("description")
                        or warning.get("text")
                        or safe_text(warning)
                    )

                else:

                    message = str(warning)

                st.warning(message)

        # ----------------------------------------------------
        # RECOMMENDATIONS
        # ----------------------------------------------------

        recommendations = result.get("recommendations") or []

        if recommendations:

            st.divider()

            st.subheader(
                tr(
                    "Suggested next steps",
                    "الخطوات المقترحة"
                )
            )

            for recommendation in recommendations:

                if isinstance(recommendation, dict):

                    title = (
                        recommendation.get("title")
                        or recommendation.get("name")
                        or tr(
                            "Recommendation",
                            "توصية"
                        )
                    )

                    message = (
                        recommendation.get("message")
                        or recommendation.get("description")
                        or recommendation.get("text")
                        or ""
                    )

                    with st.container(border=True):

                        st.markdown(
                            f"**{safe_text(title)}**"
                        )

                        if message:
                            st.write(safe_text(message))

                else:

                    st.write(
                        f"• {safe_text(recommendation)}"
                    )

        # ----------------------------------------------------
        # TRIGGERED RULES
        # ----------------------------------------------------

        triggered_rules = result.get("triggered_rules") or []

        with st.expander(
            tr(
                "View assessment rule details",
                "عرض تفاصيل قواعد التقييم"
            ),
            expanded=False,
        ):

            if not triggered_rules:

                st.caption(
                    tr(
                        "No triggered rules were returned.",
                        "لم يتم إرجاع قواعد منطبقة."
                    )
                )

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

                    heading = " ".join(
                        part
                        for part in (str(rule_id), str(rule_name))
                        if part
                    )

                    if heading:
                        st.markdown(f"**{heading}**")

                    if explanation:
                        st.write(explanation)

                else:

                    st.write(safe_text(rule))

        # ----------------------------------------------------
        # TECHNICAL DETAILS AND EXPORT
        # ----------------------------------------------------

        with st.expander(
            tr(
                "Technical details and data export",
                "التفاصيل الفنية وتصدير البيانات"
            ),
            expanded=False,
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

            st.download_button(
                tr(
                    "Download raw assessment (JSON)",
                    "تحميل بيانات التقييم (JSON)"
                ),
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

            try:

                markdown_report = assessment_markdown(payload)

            except Exception:

                markdown_report = (
                    "# GlycoSense Assessment\n\n"
                    + json.dumps(
                        payload,
                        ensure_ascii=False,
                        indent=2,
                        default=str,
                    )
                )

            st.download_button(
                tr(
                    "Download readable report (Markdown)",
                    "تحميل التقرير المقروء (Markdown)"
                ),
                data=markdown_report,
                file_name="glycosense_report.md",
                mime="text/markdown",
                use_container_width=True,
            )

            with st.expander(
                tr(
                    "Raw rule audit",
                    "سجل تدقيق القواعد"
                )
            ):
                st.json(
                    result.get("rule_audit") or {}
                )

        # ----------------------------------------------------
        # MEDICAL DISCLAIMER
        # ----------------------------------------------------

        st.divider()

        st.info(
            tr(
                "Medical note: GlycoSense is an educational, rule-based screening tool. "
                "A screening category is not a diagnosis. Glucose results that are outside "
                "the usual range may need repeat testing and confirmation by a qualified "
                "healthcare professional.",
                "ملاحظة طبية: GlycoSense أداة فحص تعليمية تعتمد على قواعد محددة. "
                "تصنيف الفحص ليس تشخيصاً. قد تحتاج قراءات الجلوكوز خارج النطاق المعتاد "
                "إلى إعادة الفحص والتأكيد بواسطة مختص رعاية صحية."
            )
        )

        if st.button(
            tr(
                "Edit measurements",
                "تعديل القياسات"
            ),
            type="primary",
            use_container_width=True,
        ):
            st.session_state.page = "Assessment"
            st.rerun()

        st.caption(
            "GlycoSense · Educational use only"
        )
