
from __future__ import annotations

import json
import streamlit as st

from assessment_service import run_assessment, assessment_markdown
from demo_cases import DEMO_CASES
from translations import TEXT, RULES_AR, REC_AR, REC_MESSAGE_AR
from charts import (
    glucose_reference_chart,
    indicator_bar_chart,
    triggered_rules_chart,
    bmi_reference_chart,
)

# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="GlycoSense | Diabetes Risk Analysis",
    page_icon="✳",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ============================================================
# SESSION STATE
# ============================================================

DEFAULTS = {
    "language": "en",
    "page": "input",
    "page_navigation": "input",
    "assessment_payload": None,
    "assessment_origin": "manual",
    "selected_demo": list(DEMO_CASES.keys())[0],
    "demo_loaded": False,
    "age": 35,
    "glucose": 90.0,
    "glucose_type": "Fasting",
    "height_cm": 170.0,
    "weight_kg": 65.0,
    "systolic": 118,
    "diastolic": 76,
    "family_history": False,
    "insulin_enabled": False,
    "insulin": 0.0,
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


def get_language():
    return st.session_state.language


def tr(key):
    return TEXT[get_language()].get(key, key)


def is_ar():
    return get_language() == "ar"


# ============================================================
# ACTIONS & CALLBACKS
# ============================================================

def sync_page_from_navigation():
    st.session_state.page = st.session_state.page_navigation


def go_to_input():
    st.session_state.page = "input"
    st.session_state.page_navigation = "input"


def load_demo():
    profile = DEMO_CASES[st.session_state.selected_demo]
    data = profile["data"]

    mapping = {
        "age": "age",
        "glucose": "glucose",
        "glucose_type": "glucose_type",
        "height_cm": "height_cm",
        "weight_kg": "weight_kg",
        "systolic_bp": "systolic",
        "diastolic_bp": "diastolic",
        "family_history": "family_history",
    }

    for source, target in mapping.items():
        if source in data:
            st.session_state[target] = data[source]

    st.session_state.insulin_enabled = data.get("insulin") is not None
    st.session_state.insulin = float(data.get("insulin") or 0)

    st.session_state.demo_loaded = True
    st.session_state.assessment_origin = "demo"
    st.session_state.assessment_payload = None


def clear_form():
    for key in (
        "age", "glucose", "height_cm", "weight_kg",
        "systolic", "diastolic", "insulin"
    ):
        st.session_state[key] = DEFAULTS[key]

    for key in (
        "glucose_type", "family_history", "insulin_enabled"
    ):
        st.session_state[key] = DEFAULTS[key]

    st.session_state.demo_loaded = False
    st.session_state.assessment_origin = "manual"
    st.session_state.assessment_payload = None


def submit_assessment():
    height = float(st.session_state.height_cm)
    weight = float(st.session_state.weight_kg)

    bmi = weight / ((height / 100) ** 2)

    patient = {
        "age": int(st.session_state.age),
        "glucose": float(st.session_state.glucose),
        "glucose_type": st.session_state.glucose_type,
        "bmi": round(bmi, 2),
        "systolic_bp": int(st.session_state.systolic),
        "diastolic_bp": int(st.session_state.diastolic),
        "family_history": bool(st.session_state.family_history),
        "insulin": (
            float(st.session_state.insulin)
            if st.session_state.insulin_enabled
            else None
        ),
    }

    st.session_state.assessment_payload = run_assessment(patient)

    st.session_state.assessment_origin = (
        "demo" if st.session_state.demo_loaded else "manual"
    )

    st.session_state.page = "results"
    st.session_state.page_navigation = "results"


# ============================================================
# DESIGN
# ============================================================

st.markdown(
"""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&display=swap');

:root {
    --ink:#182b2a;
    --muted:#71817c;
    --paper:#f5f7f3;
    --surface:#ffffff;
    --line:#e4eae3;
    --green:#176b55;
    --mint:#dcefe7;
    --lime:#d6ef9b;
}

html,body,[data-testid="stAppViewContainer"],.stApp,[data-testid="stMain"] {
    background:var(--paper)!important;
    color:var(--ink)!important;
}

.stApp {
    font-family:'DM Sans','IBM Plex Sans Arabic',sans-serif;
}

.block-container {
    max-width:1320px;
    padding:1.2rem clamp(1rem,3vw,2.7rem) 3.5rem;
}

[data-testid="stHeader"] {
    background:rgba(245,247,243,.88)!important;
}

[data-testid="stSidebar"],footer {
    display:none!important;
}

.brandline {
    display:flex;
    align-items:center;
    gap:12px;
}

.brandmark {
    width:42px;
    height:42px;
    border-radius:14px;
    background:#176b55;
    color:#d6ef9b;
    display:grid;
    place-items:center;
    font-size:25px;
    font-weight:800;
}

.brandname {
    font-size:19px;
    font-weight:800;
    color:#182b2a;
}

.brandmeta {
    font-size:9px;
    letter-spacing:1.8px;
    font-weight:800;
    color:#82908a;
    margin-top:5px;
}

.topline {
    height:1px;
    background:#e4eae3;
    margin:17px 0 20px;
}

.hero {
    background:#173d35;
    border-radius:26px;
    padding:clamp(24px,4vw,42px);
    color:white;
    position:relative;
    overflow:hidden;
    margin:10px 0 24px;
}

.hero:after {
    content:"";
    position:absolute;
    width:310px;
    height:310px;
    border:1px solid #ffffff20;
    border-radius:50%;
    right:-80px;
    top:-145px;
    box-shadow:0 0 0 35px #ffffff08,0 0 0 72px #ffffff06;
}

.hero-kicker {
    color:#c8e4b1;
    font-size:10px;
    letter-spacing:2px;
    font-weight:800;
}

.hero h1 {
    font-size:clamp(26px,3.5vw,43px);
    line-height:1.12;
    color:white;
    font-weight:800;
    margin:13px 0 10px;
}

.hero p {
    color:#d2e1db;
    font-size:14px;
    line-height:1.8;
    max-width:690px;
}

.section-kicker {
    font-size:10px;
    letter-spacing:1.8px;
    font-weight:800;
    color:#71817c;
    margin:22px 0 8px;
}

.section-title {
    font-size:22px;
    font-weight:800;
    color:#182b2a;
    margin:0 0 5px;
}

.section-copy {
    color:#7b8983;
    font-size:12px;
    line-height:1.65;
    margin-bottom:16px;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    background:#fff;
    border:1px solid #e4eae3!important;
    border-radius:19px!important;
    box-shadow:0 8px 25px #18382b08;
}

div[data-testid="stNumberInput"] input,
div[data-testid="stSelectbox"] div[data-baseweb="select"]>div {
    border-radius:11px!important;
    min-height:44px;
    background:#fbfcfa!important;
    border-color:#dfe7de!important;
}

div.stButton>button,
div[data-testid="stFormSubmitButton"] button {
    border-radius:12px!important;
    min-height:44px!important;
    font-weight:750!important;
    border:1px solid #dce5dc!important;
    transition:all .18s ease;
}

div.stButton>button[kind="primary"],
div[data-testid="stFormSubmitButton"] button[kind="primary"] {
    background:#176b55!important;
    color:white!important;
    border:0!important;
}

div.stButton>button:hover,
div[data-testid="stFormSubmitButton"] button:hover {
    transform:translateY(-1px);
    box-shadow:0 8px 18px #176b5520;
}

div[data-testid="stRadio"] div[role="radiogroup"] {
    gap:8px;
    flex-wrap:wrap;
}

div[data-testid="stRadio"] div[role="radiogroup"] label {
    border:1px solid #e2e9e1;
    background:#fff;
    border-radius:11px;
    padding:8px 13px;
}

div[data-testid="stAlert"] {
    border-radius:14px;
}

.bmi-preview {
    border:1px solid #d9e9d9;
    border-radius:14px;
    background:#f6faf4;
    padding:13px 16px;
    display:flex;
    align-items:center;
    justify-content:space-between;
    margin:8px 0 12px;
}

.bmi-preview span {
    font-size:10px;
    letter-spacing:1px;
    color:#78877e;
    font-weight:800;
}

.bmi-preview strong {
    font-size:24px;
    color:#176b55;
}

.result-hero {
    border-radius:23px;
    padding:25px 28px;
    background:#173d35;
    color:white;
    margin:14px 0 18px;
}

.result-hero .eyebrow {
    font-size:10px;
    letter-spacing:1.8px;
    color:#c8e4b1;
    font-weight:800;
}

.result-hero h2 {
    font-size:clamp(25px,3vw,37px);
    line-height:1.15;
    color:white;
    font-weight:800;
    margin:13px 0 9px;
}

.result-hero p {
    color:#d2e1db;
    font-size:13px;
    line-height:1.75;
}

.result-tag {
    display:inline-block;
    background:#ffffff18;
    border:1px solid #ffffff30;
    border-radius:30px;
    padding:7px 11px;
    font-size:9px;
    color:#e5f0e9;
}

.metric {
    border:1px solid #e3eae1;
    border-radius:17px;
    background:#fff;
    padding:17px;
    min-height:112px;
}

.metric-label {
    font-size:9px;
    color:#829087;
    font-weight:800;
}

.metric-value {
    font-size:22px;
    color:#1d332b;
    font-weight:800;
    margin:8px 0 3px;
}

.metric-note {
    font-size:11px;
    color:#7b8982;
}

.notice {
    border:1px solid #f0dfbd;
    background:#fff9ed;
    border-radius:15px;
    padding:14px 16px;
    color:#79551d;
    font-size:12px;
    line-height:1.7;
    margin:10px 0;
}

.rec-card {
    border:1px solid #e3eae1;
    background:#fff;
    border-radius:15px;
    padding:15px 17px;
    margin:9px 0;
}

.rec-title {
    font-weight:800;
    color:#233b31;
    font-size:13px;
    margin-bottom:5px;
}

.rec-body {
    font-size:12px;
    line-height:1.7;
    color:#687a70;
}

.footer {
    margin-top:36px;
    border-top:1px solid #e2e9e0;
    padding-top:15px;
    color:#8a9790;
    font-size:10px;
    text-align:center;
}

@media(max-width:720px) {
    .block-container {
        padding-left:1rem;
        padding-right:1rem;
    }
    .hero {
        border-radius:19px;
        padding:23px 20px;
    }
    .hero h1 {
        font-size:28px;
    }
}
</style>
""",
unsafe_allow_html=True,
)


# ============================================================
# HEADER
# ============================================================

header_left, header_right = st.columns(
    [2.8, 1.2],
    vertical_alignment="center"
)

with header_left:
    st.markdown(
        """
        <div class="brandline">
            <div class="brandmark">✳</div>
            <div>
                <div class="brandname">GlycoSense</div>
                <div class="brandmeta">HEALTH INTELLIGENCE</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with header_right:
    language_choice = st.radio(
        "Language",
        ["English", "العربية"],
        index=0 if get_language() == "en" else 1,
        horizontal=True,
        label_visibility="collapsed",
        key="language_switch",
    )

    new_language = "ar" if language_choice == "العربية" else "en"

    if new_language != get_language():
        st.session_state.language = new_language
        st.rerun()


st.markdown('<div class="topline"></div>', unsafe_allow_html=True)

# ============================================================
# NAVIGATION
# ============================================================

st.radio(
    "Navigation",
    ["input", "results"],
    index=0 if st.session_state.page == "input" else 1,
    format_func=lambda key: (
        tr("input_page") if key == "input"
        else tr("result_page")
    ),
    horizontal=True,
    label_visibility="collapsed",
    key="page_navigation",
    on_change=sync_page_from_navigation,
)

st.session_state.page = st.session_state.page_navigation

# ============================================================
# HERO
# ============================================================

st.markdown(
    f"""
    <div class="hero">
        <div class="hero-kicker">
            GLYCOSENSE / EDUCATIONAL HEALTH ANALYTICS
        </div>
        <h1>{tr("hero_title")}</h1>
        <p>{tr("hero_subtitle")}</p>
    </div>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# PAGE 1 — INPUT
# ============================================================

if st.session_state.page == "input":

    title_col, scenario_col = st.columns(
        [3.2, 1.2],
        vertical_alignment="center",
    )

    with title_col:
        st.markdown(
            f"""
            <div class="section-kicker">{tr("step_input")}</div>
            <div class="section-title">{tr("manual_title")}</div>
            <div class="section-copy">{tr("manual_desc")}</div>
            """,
            unsafe_allow_html=True,
        )

    # --------------------------------------------------------
    # SCENARIO LIBRARY
    # --------------------------------------------------------

    with scenario_col:
        with st.popover(
            "مكتبة الحالات التجريبية" if is_ar() else "Scenario Library",
            use_container_width=True,
        ):
            st.write(
                "اختر حالة تجريبية لمعاينة بياناتها وتحميلها."
                if is_ar()
                else "Choose a sample profile, preview its data, and load it."
            )

            demo_keys = list(DEMO_CASES.keys())

            def demo_label(key):
                profile = DEMO_CASES[key]
                return profile.get(
                    "name_ar" if is_ar() else "name_en",
                    key,
                )

            st.selectbox(
                "الحالة التجريبية" if is_ar() else "Demo scenario",
                demo_keys,
                format_func=demo_label,
                key="selected_demo",
            )

            selected_profile = DEMO_CASES[
                st.session_state.selected_demo
            ]
            preview = selected_profile["data"]

            st.caption(
                selected_profile.get(
                    "description_ar" if is_ar() else "description_en",
                    "",
                )
            )

            p1, p2 = st.columns(2)

            with p1:
                st.metric(
                    "العمر" if is_ar() else "Age",
                    preview.get("age", "—"),
                )
                st.metric(
                    "الطول" if is_ar() else "Height",
                    f'{preview.get("height_cm", "—")} cm',
                )

            with p2:
                st.metric(
                    "الجلوكوز" if is_ar() else "Glucose",
                    f'{preview.get("glucose", "—")} mg/dL',
                )
                st.metric(
                    "الوزن" if is_ar() else "Weight",
                    f'{preview.get("weight_kg", "—")} kg',
                )

            st.button(
                "تحميل الحالة" if is_ar() else "Load scenario",
                type="primary",
                use_container_width=True,
                on_click=load_demo,
            )

    if st.session_state.demo_loaded:
        st.success(
            "تم تحميل الحالة التجريبية. يمكنك تعديل البيانات قبل التحليل."
            if is_ar()
            else "Demo profile loaded. You can edit the values before analysis."
        )

    # --------------------------------------------------------
    # PATIENT FORM
    # --------------------------------------------------------

    with st.form("patient_input_form", border=True):

        c1, c2, c3 = st.columns(3)

        with c1:
            st.number_input(
                tr("age"),
                min_value=1,
                max_value=120,
                step=1,
                key="age",
            )

            st.number_input(
                tr("glucose"),
                min_value=20.0,
                max_value=600.0,
                step=1.0,
                key="glucose",
            )

        with c2:
            st.selectbox(
                tr("glucose_type"),
                ["Fasting", "Random", "Unknown"],
                format_func=lambda value: {
                    "Fasting": tr("fasting"),
                    "Random": tr("random"),
                    "Unknown": tr("unknown"),
                }[value],
                key="glucose_type",
            )

            st.number_input(
                tr("height"),
                min_value=80.0,
                max_value=250.0,
                step=0.5,
                key="height_cm",
            )

        with c3:
            st.number_input(
                tr("weight"),
                min_value=20.0,
                max_value=350.0,
                step=0.5,
                key="weight_kg",
            )

            st.number_input(
                tr("systolic"),
                min_value=50,
                max_value=300,
                step=1,
                key="systolic",
            )

        c4, c5 = st.columns(2)

        with c4:
            st.number_input(
                tr("diastolic"),
                min_value=30,
                max_value=200,
                step=1,
                key="diastolic",
            )

            st.radio(
                tr("family"),
                [False, True],
                format_func=lambda value: (
                    tr("yes") if value else tr("no")
                ),
                horizontal=True,
                key="family_history",
            )

        with c5:
            st.checkbox(
                tr("insulin_toggle"),
                key="insulin_enabled",
            )

            st.number_input(
                tr("insulin"),
                min_value=0.0,
                max_value=1000.0,
                step=0.1,
                disabled=not st.session_state.insulin_enabled,
                key="insulin",
            )

        current_bmi = (
            float(st.session_state.weight_kg)
            / ((float(st.session_state.height_cm) / 100) ** 2)
        )

        st.markdown(
            f"""
            <div class="bmi-preview">
                <span>{tr("bmi_preview")}</span>
                <strong>{current_bmi:.1f}</strong>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.caption(tr("required_note"))

        submit_col, clear_col = st.columns([2, 1])

        with submit_col:
            st.form_submit_button(
                tr("analyze"),
                type="primary",
                use_container_width=True,
                on_click=submit_assessment,
            )

        with clear_col:
            st.form_submit_button(
                tr("clear"),
                use_container_width=True,
                on_click=clear_form,
            )


# ============================================================
# PAGE 2 — RESULTS
# ============================================================

elif st.session_state.page == "results":

    payload = st.session_state.assessment_payload

    if not payload:
        st.info(tr("result_empty"))
        st.write(tr("result_empty_desc"))

        st.button(
            tr("go_input"),
            type="primary",
            on_click=go_to_input,
        )

    else:
        result = payload.get("result", payload)

        if not isinstance(result, dict):
            result = payload

        # ----------------------------------------------------
        # SAFE DATA EXTRACTION
        # ----------------------------------------------------

        indicators = result.get("indicators", {}) or {}

        bmi_info = indicators.get("bmi", {}) or {}
        bp_info = indicators.get("blood_pressure", {}) or {}

        classification = (
            result.get("classification")
            or result.get("risk_level")
            or result.get("category")
            or "insufficient"
        )

        score = result.get("risk_score", result.get("score", None))

        warnings = result.get("warnings", []) or []
        recommendations = result.get("recommendations", []) or []
        triggered_rules = result.get("triggered_rules", []) or []
        metrics = result.get("metrics", {}) or {}

        # ----------------------------------------------------
        # CLASSIFICATION DISPLAY
        # ----------------------------------------------------

        classification_text = str(classification).replace("_", " ").title()

        descriptions = {
            "low": tr("low_desc"),
            "moderate": tr("moderate_desc"),
            "high": tr("high_desc"),
            "insufficient": tr("result_empty_desc"),
        }

        description = descriptions.get(
            str(classification).lower(),
            tr("hero_subtitle"),
        )

        origin_text = (
            tr("synthetic")
            if st.session_state.assessment_origin == "demo"
            else tr("manual")
        )

        score_text = (
            f"{score}%"
            if score is not None
            else "—"
        )

        st.markdown(
            f"""
            <div class="result-hero">
                <div class="eyebrow">ASSESSMENT OVERVIEW</div>
                <h2>{classification_text}</h2>
                <p>{description}</p>
                <span class="result-tag">{origin_text}</span>
                <span class="result-tag">Score: {score_text}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # ----------------------------------------------------
        # METRICS
        # ----------------------------------------------------

        bmi_value = bmi_info.get(
            "value",
            result.get("bmi", "—"),
        )

        glucose_value = result.get(
            "glucose",
            st.session_state.glucose,
        )

        systolic_value = result.get(
            "systolic_bp",
            st.session_state.systolic,
        )

        diastolic_value = result.get(
            "diastolic_bp",
            st.session_state.diastolic,
        )

        m1, m2, m3, m4 = st.columns(4)

        metric_items = [
            (m1, tr("glucose_result"), f"{glucose_value} mg/dL"),
            (m2, tr("bmi"), str(bmi_value)),
            (m3, tr("blood_pressure"), f"{systolic_value}/{diastolic_value}"),
            (m4, tr("age"), str(st.session_state.age)),
        ]

        for col, label, value in metric_items:
            with col:
                st.markdown(
                    f"""
                    <div class="metric">
                        <div class="metric-label">{label}</div>
                        <div class="metric-value">{value}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        # ----------------------------------------------------
        # WARNINGS
        # ----------------------------------------------------

        if warnings:
            st.markdown(
                f'<div class="section-title">{tr("other_indicators")}</div>',
                unsafe_allow_html=True,
            )

            for warning in warnings:
                st.warning(str(warning))

        # ----------------------------------------------------
        # RECOMMENDATIONS
        # ----------------------------------------------------

        st.markdown(
            f"""
            <div class="section-kicker">NEXT STEPS</div>
            <div class="section-title">{tr("recommendations")}</div>
            """,
            unsafe_allow_html=True,
        )

        if isinstance(recommendations, list) and recommendations:
            for index, recommendation in enumerate(recommendations, 1):

                if isinstance(recommendation, dict):
                    title = (
                        recommendation.get("title")
                        or recommendation.get("name")
                        or f"Recommendation {index}"
                    )
                    body = (
                        recommendation.get("description")
                        or recommendation.get("message")
                        or recommendation.get("text")
                        or ""
                    )
                else:
                    title = f"Recommendation {index}"
                    body = str(recommendation)

                st.markdown(
                    f"""
                    <div class="rec-card">
                        <div class="rec-title">{title}</div>
                        <div class="rec-body">{body}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            st.info(
                "No recommendations were returned."
                if not is_ar()
                else "لا توجد توصيات إضافية في هذه النتيجة."
            )

        # ----------------------------------------------------
        # RULE AUDIT
        # ----------------------------------------------------

        with st.expander(tr("rules"), expanded=False):

            if triggered_rules:
                for index, rule in enumerate(triggered_rules, 1):
                    if isinstance(rule, dict):
                        rule_name = (
                            rule.get("name")
                            or rule.get("rule")
                            or rule.get("id")
                            or f"Rule {index}"
                        )
                        explanation = (
                            rule.get("explanation")
                            or rule.get("description")
                            or rule.get("reason")
                            or ""
                        )

                        st.markdown(f"**{rule_name}**")
                        if explanation:
                            st.write(explanation)
                    else:
                        st.write(f"{index}. {rule}")
            else:
                st.info(
                    "No triggered rules were returned."
                    if not is_ar()
                    else "لا توجد قواعد مفعّلة في النتيجة."
                )

        # ----------------------------------------------------
        # CHARTS
        # ----------------------------------------------------

        with st.expander(tr("charts"), expanded=True):

            chart_functions = [
                glucose_reference_chart,
                indicator_bar_chart,
                triggered_rules_chart,
                bmi_reference_chart,
            ]

            for chart_function in chart_functions:
                try:
                    chart = chart_function(payload)

                    if chart is not None:
                        if hasattr(chart, "to_plotly_json"):
                            st.plotly_chart(
                                chart,
                                use_container_width=True,
                            )
                        elif hasattr(chart, "savefig"):
                            st.pyplot(chart)
                        else:
                            st.write(chart)

                except Exception:
                    # A chart may require a different data structure.
                    # Keep the rest of the results page available.
                    continue

        # ----------------------------------------------------
        # REPORT DOWNLOADS
        # ----------------------------------------------------

        st.markdown(
            f"""
            <div class="section-kicker">EXPORT CENTER</div>
            <div class="section-title">{tr("report")}</div>
            """,
            unsafe_allow_html=True,
        )

        json_report = json.dumps(
            payload,
            ensure_ascii=False,
            indent=4,
            default=str,
        )

        try:
            markdown_report = assessment_markdown(payload)
        except Exception:
            markdown_report = json_report

        download_col1, download_col2 = st.columns(2)

        with download_col1:
            st.download_button(
                tr("download_json"),
                data=json_report,
                file_name="glycosense_assessment.json",
                mime="application/json",
                use_container_width=True,
            )

        with download_col2:
            st.download_button(
                tr("download_md"),
                data=markdown_report,
                file_name="glycosense_assessment.md",
                mime="text/markdown",
                use_container_width=True,
            )

        # ----------------------------------------------------
        # DISCLAIMER
        # ----------------------------------------------------

        st.markdown(
            f"""
            <div class="notice">
                <strong>{tr("disclaimer")}</strong>
                <br>
                GlycoSense is an educational risk-indicator analysis tool.
                It does not provide a medical diagnosis and should not
                replace professional medical evaluation.
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.button(
            tr("go_input"),
            on_click=go_to_input,
            type="primary",
        )


# ============================================================
# FOOTER
# ============================================================

st.markdown(
    """
    <div class="footer">
        GLYCOSENSE · HEALTH INTELLIGENCE · EDUCATIONAL PROJECT
    </div>
    """,
    unsafe_allow_html=True,
)
