from __future__ import annotations

import json
import html
import matplotlib.pyplot as plt
import streamlit as st

from assessment_service import run_assessment, assessment_markdown
from demo_cases import DEMO_CASES, build_patient_data
from translations import TEXT, RULES_AR, REC_AR, REC_MESSAGE_AR
from charts import glucose_reference_chart, indicator_bar_chart, triggered_rules_chart, bmi_reference_chart

st.set_page_config(
    page_title="GlycoSense | Diabetes Indicator Analysis",
    page_icon="✳",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------------------------
# Session state and application actions
# ---------------------------------------------------------------------------
DEFAULTS = {
    "language": "en", "page": "input", "assessment_payload": None,
    "assessment_origin": "manual", "selected_demo": "normal_fasting",
    "age": 35, "glucose": 90.0, "glucose_type": "Fasting",
    "height_cm": 170.0, "weight_kg": 65.0, "systolic": 118,
    "diastolic": 76, "family_history": False, "insulin_enabled": False,
    "insulin": 0.0,
}
for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value

lang = st.session_state.language
t = TEXT[lang]
rtl = lang == "ar"

def tr(key: str) -> str:
    return t.get(key, key)

def load_demo():
    profile = DEMO_CASES[st.session_state.selected_demo]
    d = profile["data"]
    for key in ("age", "glucose", "glucose_type", "height_cm", "weight_kg",
                "systolic_bp", "diastolic_bp", "family_history"):
        target = {"systolic_bp": "systolic", "diastolic_bp": "diastolic"}.get(key, key)
        st.session_state[target] = d[key]
    st.session_state.insulin_enabled = d.get("insulin") is not None
    st.session_state.insulin = float(d.get("insulin") or 0.0)
    st.session_state.demo_loaded = True
    st.session_state.assessment_origin = "demo"

def go_to_input():
    st.session_state.page = "input"
    st.session_state.page_navigation = "input"

def clear_form():
    for key in ("age","glucose","height_cm","weight_kg","systolic","diastolic","insulin"):
        st.session_state[key] = DEFAULTS[key]
    for key in ("glucose_type","family_history","insulin_enabled"):
        st.session_state[key] = DEFAULTS[key]
    st.session_state.assessment_origin = "manual"
    st.session_state.demo_loaded = False
    st.session_state.assessment_payload = None

# ---------------------------------------------------------------------------
# Visual system — bespoke editorial clinical interface, responsive for
# desktop/tablet and usable on mobile.
# ---------------------------------------------------------------------------
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&display=swap');
:root{{--ink:#182b2a;--muted:#71817c;--paper:#f5f7f3;--surface:#ffffff;--line:#e4eae3;--green:#176b55;--mint:#dcefe7;--lime:#d6ef9b;--amber:#b7791f;--red:#b94c4c;}}
html,body,[data-testid="stAppViewContainer"],.stApp,[data-testid="stMain"]{{background:var(--paper)!important;color:var(--ink)!important;}}
{(" .stApp, .stApp p, .stApp label, .stApp h1, .stApp h2, .stApp h3 { direction:rtl; text-align:right; }" if rtl else "")}
html,body,[class*="css"]{{font-family:{("'IBM Plex Sans Arabic', sans-serif" if rtl else "'DM Sans', sans-serif")}!important;}}
.block-container{{max-width:1320px;padding:1.2rem clamp(1rem,3vw,2.7rem) 3.5rem;}}
[data-testid="stHeader"]{{background:rgba(245,247,243,.88)!important;}}
[data-testid="stSidebar"],footer{{display:none!important;}}
.brandline{{display:flex;align-items:center;gap:12px;}}
.brandmark{{width:42px;height:42px;border-radius:14px;background:#176b55;color:#d6ef9b;display:grid;place-items:center;font-size:25px;font-weight:800;box-shadow:0 8px 22px #176b5524;}}
.brandname{{font-size:19px;font-weight:800;letter-spacing:-.7px;color:#182b2a;line-height:1.1;}}
.brandmeta{{font-size:9px;letter-spacing:1.8px;font-weight:800;color:#82908a;margin-top:5px;}}
.topline{{height:1px;background:#e4eae3;margin:17px 0 20px;}}
.hero{{background:#173d35;border-radius:26px;padding:clamp(24px,4vw,42px);color:white;position:relative;overflow:hidden;margin:10px 0 24px;}}
.hero:after{{content:"";position:absolute;width:310px;height:310px;border:1px solid #ffffff20;border-radius:50%;right:-80px;top:-145px;box-shadow:0 0 0 35px #ffffff08,0 0 0 72px #ffffff06;}}
.hero-kicker{{color:#c8e4b1;font-size:10px;letter-spacing:2px;font-weight:800;}}
.hero h1{{font-size:clamp(26px,3.5vw,43px);line-height:1.12;letter-spacing:-1.4px;color:white;font-weight:800;margin:13px 0 10px;max-width:720px;}}
.hero p{{color:#d2e1db;font-size:14px;line-height:1.8;max-width:690px;margin:0;}}
.page-chip{{display:inline-flex;padding:7px 11px;border:1px solid #dce5dc;border-radius:30px;color:#61736b;background:#fff;font-size:10px;font-weight:800;letter-spacing:1px;}}
.section-kicker{{font-size:10px;letter-spacing:1.8px;font-weight:800;color:#71817c;margin:22px 0 8px;}}
.section-title{{font-size:22px;font-weight:800;letter-spacing:-.6px;color:#182b2a;margin:0 0 5px;}}
.section-copy{{color:#7b8983;font-size:12px;line-height:1.65;margin-bottom:16px;}}
div[data-testid="stVerticalBlockBorderWrapper"]{{background:#fff;border:1px solid #e4eae3!important;border-radius:19px!important;box-shadow:0 8px 25px #18382b08;}}
div[data-testid="stNumberInput"] input,div[data-testid="stSelectbox"] div[data-baseweb="select"]>div{{border-radius:11px!important;min-height:44px;background:#fbfcfa!important;border-color:#dfe7de!important;}}
div[data-testid="stNumberInput"] label,div[data-testid="stSelectbox"] label,div[data-testid="stRadio"] label,div[data-testid="stCheckbox"] label{{font-weight:650!important;color:#42544d!important;font-size:12px!important;}}
div.stButton>button,div[data-testid="stFormSubmitButton"] button{{border-radius:12px!important;min-height:46px!important;font-weight:750!important;border:1px solid #dce5dc!important;transition:all .18s ease;}}
div.stButton>button[kind="primary"],div[data-testid="stFormSubmitButton"] button[kind="primary"]{{background:#176b55!important;color:white!important;border:0!important;}}
div.stButton>button:hover,div[data-testid="stFormSubmitButton"] button:hover{{transform:translateY(-1px);box-shadow:0 8px 18px #176b5520;}}
div[data-testid="stRadio"] div[role="radiogroup"]{{gap:8px;flex-wrap:wrap;}}
div[data-testid="stRadio"] div[role="radiogroup"] label{{border:1px solid #e2e9e1;background:#fff;border-radius:11px;padding:8px 13px;}}
div[data-testid="stAlert"]{{border-radius:14px;}}
.bmi-preview{{border:1px solid #d9e9d9;border-radius:14px;background:#f6faf4;padding:13px 16px;display:flex;align-items:center;justify-content:space-between;margin:8px 0 12px;}}
.bmi-preview span{{font-size:10px;letter-spacing:1px;color:#78877e;font-weight:800;}}
.bmi-preview strong{{font-size:24px;color:#176b55;}}
.result-hero{{border-radius:23px;padding:25px 28px;background:#173d35;color:white;margin:14px 0 18px;}}
.result-hero .eyebrow{{font-size:10px;letter-spacing:1.8px;color:#c8e4b1;font-weight:800;}}
.result-hero h2{{font-size:clamp(25px,3vw,37px);line-height:1.15;color:white;font-weight:800;margin:13px 0 9px;}}
.result-hero p{{color:#d2e1db;font-size:13px;line-height:1.75;margin:0;max-width:800px;}}
.result-tag{{display:inline-block;background:#ffffff18;border:1px solid #ffffff30;border-radius:30px;padding:7px 11px;font-size:9px;letter-spacing:1px;font-weight:800;color:#e5f0e9;}}
.metric{{border:1px solid #e3eae1;border-radius:17px;background:#fff;padding:17px;min-height:112px;box-shadow:0 6px 18px #18382b07;}}
.metric-label{{font-size:9px;letter-spacing:1.2px;color:#829087;font-weight:800;}}
.metric-value{{font-size:22px;color:#1d332b;font-weight:800;margin:8px 0 3px;}}
.metric-note{{font-size:11px;color:#7b8982;line-height:1.5;}}
.notice{{border:1px solid #f0dfbd;background:#fff9ed;border-radius:15px;padding:14px 16px;color:#79551d;font-size:12px;line-height:1.7;margin:10px 0;}}
.rec-card{{border:1px solid #e3eae1;background:#fff;border-radius:15px;padding:15px 17px;margin:9px 0;}}
.rec-title{{font-weight:800;color:#233b31;font-size:13px;margin-bottom:5px;}}
.rec-body{{font-size:12px;line-height:1.7;color:#687a70;}}
.footer{{margin-top:36px;border-top:1px solid #e2e9e0;padding-top:15px;color:#8a9790;font-size:10px;text-align:center;}}
@media(max-width:720px){{.block-container{{padding-left:1rem;padding-right:1rem;}}.hero{{border-radius:19px;padding:23px 20px;}}.hero h1{{font-size:28px;}}.result-hero{{padding:21px;}}}}
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Header, language switch, and exactly two primary pages
# ---------------------------------------------------------------------------
header_left, header_right = st.columns([2.8, 1.2], vertical_alignment="center")
with header_left:
    st.markdown("""
    <div class="brandline"><div class="brandmark">✳</div><div>
    <div class="brandname">GlycoSense</div><div class="brandmeta">HEALTH INTELLIGENCE</div>
    </div></div>""", unsafe_allow_html=True)
with header_right:
    language_choice = st.radio(
        tr("language"), ["English", "العربية"],
        index=0 if st.session_state.language == "en" else 1,
        horizontal=True, label_visibility="collapsed", key="language_switch",
    )
    new_language = "ar" if language_choice == "العربية" else "en"
    if new_language != st.session_state.language:
        st.session_state.language = new_language
        st.rerun()

st.markdown('<div class="topline"></div>', unsafe_allow_html=True)
page_labels = [tr("input_page"), tr("result_page")]
current_label = page_labels[0] if st.session_state.page == "input" else page_labels[1]
nav = st.radio("Navigation", ["input", "results"],
               index=0 if st.session_state.page == "input" else 1,
               format_func=lambda key: tr("input_page") if key == "input" else tr("result_page"),
               horizontal=True, label_visibility="collapsed", key="page_navigation")
st.session_state.page = nav

st.markdown(f"""
<div class="hero"><div class="hero-kicker">GLYCOSENSE / EDUCATIONAL HEALTH ANALYTICS</div>
<h1>{tr("hero_title")}</h1><p>{tr("hero_subtitle")}</p></div>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# PAGE 01 — patient input
# ---------------------------------------------------------------------------
if st.session_state.page == "input":
    st.markdown(f'<div class="section-kicker">{tr("step_input")}</div><div class="section-title">{tr("demo_title")}</div><div class="section-copy">{tr("demo_desc")}</div>', unsafe_allow_html=True)

    with st.container(border=True):
        demo_keys = list(DEMO_CASES.keys())
        demo_labels = {
            key: (DEMO_CASES[key]["name_ar"] if rtl else DEMO_CASES[key]["name_en"])
            for key in demo_keys
        }
        st.selectbox(tr("choose_demo"), demo_keys, format_func=lambda key: demo_labels[key],
                     key="selected_demo")
        selected_profile = DEMO_CASES[st.session_state.selected_demo]
        st.caption(selected_profile["description_ar" if rtl else "description_en"])
        st.button(tr("load_demo"), type="secondary", use_container_width=True,
                  on_click=load_demo)
        if st.session_state.get("demo_loaded"):
            st.success(tr("demo_loaded"))

    st.markdown(f'<div class="section-kicker">{tr("step_input")}</div><div class="section-title">{tr("manual_title")}</div><div class="section-copy">{tr("manual_desc")}</div>', unsafe_allow_html=True)

    with st.form("patient_input_form", border=True):
        c1, c2, c3 = st.columns(3)
        with c1:
            age = st.number_input(tr("age"), min_value=1, max_value=120, step=1, key="age")
            glucose = st.number_input(tr("glucose"), min_value=20.0, max_value=600.0, step=1.0, key="glucose")
        with c2:
            glucose_options = ["Fasting", "Random", "Unknown"]
            glucose_type = st.selectbox(tr("glucose_type"), glucose_options,
                format_func=lambda v: {"Fasting":tr("fasting"),"Random":tr("random"),"Unknown":tr("unknown")}[v],
                key="glucose_type")
            height = st.number_input(tr("height"), min_value=80.0, max_value=250.0, step=0.5, key="height_cm")
        with c3:
            weight = st.number_input(tr("weight"), min_value=20.0, max_value=350.0, step=0.5, key="weight_kg")
            systolic = st.number_input(tr("systolic"), min_value=50, max_value=300, step=1, key="systolic")
        c4, c5 = st.columns(2)
        with c4:
            diastolic = st.number_input(tr("diastolic"), min_value=30, max_value=200, step=1, key="diastolic")
            family = st.radio(tr("family"), [False, True],
                format_func=lambda v: tr("yes") if v else tr("no"),
                horizontal=True, key="family_history")
        with c5:
            insulin_on = st.checkbox(tr("insulin_toggle"), key="insulin_enabled")
            insulin = st.number_input(tr("insulin"), min_value=0.0, max_value=1000.0,
                step=0.1, disabled=not insulin_on, key="insulin")
        bmi = float(weight) / ((float(height) / 100.0) ** 2)
        st.markdown(f'<div class="bmi-preview"><span>{tr("bmi_preview")}</span><strong>{bmi:.1f}</strong></div>', unsafe_allow_html=True)
        st.caption(tr("required_note"))
        submitted = st.form_submit_button(tr("analyze"), type="primary", use_container_width=True)

    clear_col, spacer_col = st.columns([1, 3])
    with clear_col:
        st.button(tr("clear"), on_click=clear_form, use_container_width=True)
    if submitted:
        patient = {
            "age": int(age), "glucose": float(glucose), "glucose_type": glucose_type,
            "bmi": round(bmi, 2), "systolic_bp": int(systolic), "diastolic_bp": int(diastolic),
            "family_history": bool(family), "insulin": float(insulin) if insulin_on else None,
        }
        payload = run_assessment(patient)
        st.session_state.assessment_payload = payload
        selected_demo_data = build_patient_data(DEMO_CASES[st.session_state.selected_demo])
        st.session_state.assessment_origin = (
            "demo" if st.session_state.get("demo_loaded") and patient == selected_demo_data else "manual"
        )
        st.session_state.page = "results"
        st.session_state.page_navigation = "results"
        st.rerun()

# ---------------------------------------------------------------------------
# PAGE 02 — analysis results
# ---------------------------------------------------------------------------
else:
    payload = st.session_state.get("assessment_payload")
    if not payload:
        with st.container(border=True):
            st.markdown(f'<div class="section-title">{tr("result_empty")}</div><div class="section-copy">{tr("result_empty_desc")}</div>', unsafe_allow_html=True)
            st.button(tr("go_input"), type="primary", on_click=go_to_input)
    else:
        data = payload["patient_data"]
        result = payload["analysis"]
        report = payload["report"]
        label = result.get("classification_label", "Insufficient Data")
        labels = {
            "Low Indicator Level": ("low", tr("low_desc"), "#b9e3c7"),
            "Moderate Indicator Level": ("moderate", tr("moderate_desc"), "#f3d59a"),
            "High Indicator Level": ("high", tr("high_desc"), "#efb7b7"),
            "Insufficient Data": ("insufficient", result.get("summary", ""), "#d4ded8"),
        }
        key, description, accent = labels.get(label, ("insufficient", result.get("summary", ""), "#d4ded8"))
        display_label = tr(key)
        origin = tr("synthetic") if st.session_state.get("assessment_origin") == "demo" else tr("manual")
        glucose_type_label = (
            {"Fasting": "صائم", "Random": "عشوائي", "Unknown": "غير معروف"}[data["glucose_type"]]
            if rtl else data["glucose_type"]
        )
        bmi_label = bmi_info.get("classification", "")
        bp_label = bp_info.get("classification", "")
        if rtl:
            bmi_label = {
                "Underweight":"أقل من النطاق المرجعي", "Healthy Weight":"ضمن النطاق المرجعي",
                "Overweight":"أعلى من النطاق المرجعي", "Class 1 Obesity":"السمنة - الدرجة الأولى",
                "Class 2 Obesity":"السمنة - الدرجة الثانية", "Class 3 Obesity":"السمنة - الدرجة الثالثة"
            }.get(bmi_label, bmi_label)
            bp_label = {
                "Normal Range":"ضمن النطاق الطبيعي", "Elevated Range":"مرتفع",
                "Stage 1 Range":"ارتفاع ضغط الدم - المرحلة الأولى",
                "Stage 2 Range":"ارتفاع ضغط الدم - المرحلة الثانية", "Severe Range":"نطاق شديد"
            }.get(bp_label, bp_label)
        st.markdown(f'<div class="section-kicker">{tr("step_result")}</div><div class="section-title">{tr("result_title")}</div>', unsafe_allow_html=True)
        st.markdown(f"""
        <div class="result-hero">
          <div class="eyebrow">{tr("glucose_result")}</div>
          <div style="margin-top:12px"><span class="result-tag">{html.escape(origin)}</span></div>
          <h2>{html.escape(display_label)}</h2>
          <p>{html.escape(str(description))}</p>
          <div style="margin-top:16px;color:#e3eee7;font-size:13px;font-weight:700">{data['glucose']:g} mg/dL &nbsp; · &nbsp; {html.escape(glucose_type_label)}</div>
        </div>""", unsafe_allow_html=True)
        if data["glucose_type"] != "Fasting":
            st.info(tr("glucose_not_fasting"))
        for warning in result.get("warnings", []):
            warning_display = str(warning)
            if rtl and "below 70 mg/dL" in warning_display:
                warning_display = "قراءة الجلوكوز أقل من 70 مجم/ديسيلتر. لا ينبغي اعتبار تصنيف المؤشر المنخفض نتيجة مطمئنة؛ اطلب مشورة طبية مؤهلة، خصوصًا عند وجود أعراض."
            elif rtl and "severe range" in warning_display.lower():
                warning_display = "ضغط الدم ضمن نطاق شديد. اطلب إرشادًا طبيًا سريعًا، وإذا ظهرت أعراض مقلقة فاطلب المساعدة الطبية الطارئة."
            st.markdown(f'<div class="notice">⚑ {html.escape(warning_display)}</div>', unsafe_allow_html=True)

        indicators = result.get("indicators", {})
        bmi_info = indicators.get("bmi", {})
        bp_info = indicators.get("blood_pressure", {})
        metrics = [
            (tr("bmi"), f"{data['bmi']:.1f}", bmi_label),
            (tr("blood_pressure"), f"{data['systolic_bp']}/{data['diastolic_bp']}", bp_label),
            (tr("family_history"), tr("family_yes") if data["family_history"] else tr("family_no"), ""),
        ]
        metric_cols = st.columns(3)
        for col, (name, value, note) in zip(metric_cols, metrics):
            with col:
                st.markdown(f'<div class="metric"><div class="metric-label">{html.escape(name)}</div><div class="metric-value">{html.escape(value)}</div><div class="metric-note">{html.escape(str(note))}</div></div>', unsafe_allow_html=True)

        st.markdown(f'<div class="section-kicker">{tr("recommendations")}</div>', unsafe_allow_html=True)
        recommendations = report.get("recommendations", [])
        if recommendations:
            for item in recommendations:
                raw_title = str(item.get("title", ""))
                raw_message = str(item.get("message", ""))
                title = html.escape(REC_AR.get(raw_title, raw_title) if rtl else raw_title)
                message = html.escape(REC_MESSAGE_AR.get(raw_title, raw_message) if rtl else raw_message)
                st.markdown(f'<div class="rec-card"><div class="rec-title">{title}</div><div class="rec-body">{message}</div></div>', unsafe_allow_html=True)
        else:
            st.caption("—")

        with st.expander(tr("rules"), expanded=False):
            triggered = report.get("triggered_rules", [])
            if triggered:
                st.dataframe([{
                    tr("rule"): f"{r.get('rule_id','')} · {(RULES_AR.get(r.get('rule_id',''), r.get('name','')) if rtl else r.get('name',''))}",
                    "Indicator": r.get("indicator", ""),
                    tr("explanation"): (
                        "تم تقييم هذا المؤشر بشكل مستقل وفق قواعد المشروع، ولا يغيّر تصنيف الجلوكوز النهائي."
                        if rtl else r.get("explanation", "")
                    ),
                    tr("source"): r.get("source", ""),
                } for r in triggered], use_container_width=True, hide_index=True)
            audit_total = payload['analysis'].get('rule_audit',{}).get('total_project_rules',27)
            st.caption(
                f"تم تفعيل {len(triggered)} من أصل {audit_total} قاعدة في هذه الحالة."
                if rtl else f"{len(triggered)} / {audit_total} project rules activated for this record."
            )

        with st.expander(tr("charts"), expanded=False):
            chart_tabs = st.tabs([tr("glucose_result"), tr("other_indicators"), tr("triggered")])
            chart_functions = [
                lambda: glucose_reference_chart(data["glucose"], data["glucose_type"]),
                lambda: indicator_bar_chart(data),
                lambda: triggered_rules_chart(result),
            ]
            for tab, chart_fn in zip(chart_tabs, chart_functions):
                with tab:
                    fig = chart_fn()
                    st.pyplot(fig, use_container_width=True)
                    plt.close(fig)
            fig = bmi_reference_chart(data["bmi"])
            st.pyplot(fig, use_container_width=True)
            plt.close(fig)

        st.markdown(f'<div class="section-kicker">{tr("report")}</div>', unsafe_allow_html=True)
        export_left, export_right = st.columns(2)
        json_bytes = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
        markdown_bytes = assessment_markdown(payload).encode("utf-8")
        filename = "glycosense_assessment"
        with export_left:
            st.download_button(tr("download_json"), json_bytes, file_name=f"{filename}.json",
                               mime="application/json", use_container_width=True)
        with export_right:
            st.download_button(tr("download_md"), markdown_bytes, file_name=f"{filename}.md",
                               mime="text/markdown", use_container_width=True)

        st.markdown(f'<div class="notice">{tr("data_saved")}<br>{tr("disclaimer")}</div>', unsafe_allow_html=True)

st.markdown('<div class="footer">GLYCOSENSE · TRANSPARENT RULE-BASED ANALYSIS · EDUCATIONAL USE ONLY</div>', unsafe_allow_html=True)
