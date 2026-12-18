"""GlycoSense - diabetes indicator analysis.

Educational use only. Not a medical device and not a diagnosis.
"""
from __future__ import annotations

import json
import math
from collections import Counter
from datetime import datetime, timezone
from typing import Any, Iterable

import matplotlib.pyplot as plt
import streamlit as st
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator

RULES = [
    # glucose
    {"id":"G001", "name":"Fasting glucose below 100", "condition":"glucose_type == 'Fasting' and glucose < 100", "indicator":"Glucose", "outcome":"Low Indicator Level", "explanation":"Fasting glucose is below 100 mg/dL, within the reference range used by this educational system.", "source":"ADA Standards of Care in Diabetes—2026"},
    {"id":"G002", "name":"Fasting glucose 100 to below 126", "condition":"glucose_type == 'Fasting' and 100 <= glucose < 126", "indicator":"Glucose", "outcome":"Moderate Indicator Level", "explanation":"Fasting glucose is within the impaired fasting glucose range of 100–125 mg/dL.", "source":"ADA Standards of Care in Diabetes—2026"},
    {"id":"G003", "name":"Fasting glucose 126 or above", "condition":"glucose_type == 'Fasting' and glucose >= 126", "indicator":"Glucose", "outcome":"High Indicator Level", "explanation":"Fasting glucose has reached a clinical diagnostic threshold; confirmation is required and this application does not diagnose.", "source":"ADA Standards of Care in Diabetes—2026"},
    # BMI
    {"id":"B001", "name":"Underweight BMI category", "condition":"bmi < 18.5", "indicator":"BMI", "outcome":"Underweight", "explanation":"Adult BMI is below 18.5 kg/m²; BMI is a screening measure, not a diagnosis.", "source":"CDC Adult BMI Categories"},
    {"id":"B002", "name":"Healthy-weight BMI category", "condition":"18.5 <= bmi < 25", "indicator":"BMI", "outcome":"Healthy Weight", "explanation":"Adult BMI is from 18.5 to below 25 kg/m²; BMI is a screening measure, not a diagnosis.", "source":"CDC Adult BMI Categories"},
    {"id":"B003", "name":"Overweight BMI category", "condition":"25 <= bmi < 30", "indicator":"BMI", "outcome":"Overweight", "explanation":"Adult BMI is from 25 to below 30 kg/m²; BMI is a screening measure, not a diagnosis.", "source":"CDC Adult BMI Categories"},
    {"id":"B004", "name":"Class 1 obesity BMI category", "condition":"30 <= bmi < 35", "indicator":"BMI", "outcome":"Class 1 Obesity", "explanation":"Adult BMI is from 30 to below 35 kg/m²; BMI is a screening measure, not a diagnosis.", "source":"CDC Adult BMI Categories"},
    {"id":"B005", "name":"Class 2 obesity BMI category", "condition":"35 <= bmi < 40", "indicator":"BMI", "outcome":"Class 2 Obesity", "explanation":"Adult BMI is from 35 to below 40 kg/m²; BMI is a screening measure, not a diagnosis.", "source":"CDC Adult BMI Categories"},
    {"id":"B006", "name":"Class 3 obesity BMI category", "condition":"bmi >= 40", "indicator":"BMI", "outcome":"Class 3 Obesity", "explanation":"Adult BMI is 40 kg/m² or higher; BMI is a screening measure, not a diagnosis.", "source":"CDC Adult BMI Categories"},
    # blood pressure
    {"id":"BP001", "name":"Normal blood pressure category", "condition":"systolic < 120 and diastolic < 80, with no higher category met", "indicator":"Blood Pressure", "outcome":"Normal Range", "explanation":"Both values are below 120/80 mmHg.", "source":"2025 AHA/ACC Blood Pressure Guideline"},
    {"id":"BP002", "name":"Elevated blood pressure category", "condition":"120 <= systolic <= 129 and diastolic < 80, with no higher category met", "indicator":"Blood Pressure", "outcome":"Elevated Range", "explanation":"Systolic pressure is 120–129 mmHg and diastolic pressure is below 80 mmHg.", "source":"2025 AHA/ACC Blood Pressure Guideline"},
    {"id":"BP003", "name":"Stage 1 hypertension range", "condition":"130 <= systolic <= 139 or 80 <= diastolic <= 89, unless a higher category is met", "indicator":"Blood Pressure", "outcome":"Stage 1 Range", "explanation":"At least one value is in the Stage 1 range; a single reading does not establish a diagnosis.", "source":"2025 AHA/ACC Blood Pressure Guideline"},
    {"id":"BP004", "name":"Stage 2 hypertension range", "condition":"systolic >= 140 or diastolic >= 90, unless severe range is met", "indicator":"Blood Pressure", "outcome":"Stage 2 Range", "explanation":"At least one value is in the Stage 2 range; a single reading does not establish a diagnosis.", "source":"2025 AHA/ACC Blood Pressure Guideline"},
    {"id":"BP005", "name":"Severe blood pressure range", "condition":"systolic > 180 or diastolic > 120", "indicator":"Blood Pressure", "outcome":"Severe Range alert", "explanation":"The entered value is above the severe-range threshold; seek prompt medical guidance, and seek emergency help if concerning symptoms occur.", "source":"American Heart Association blood pressure guidance"},
    # family history
    {"id":"F001", "name":"Parent or sibling with type 2 diabetes", "condition":"family_history is True", "indicator":"Family History", "outcome":"Risk factor present", "explanation":"A parent or sibling with type 2 diabetes is a recognized risk factor; it does not change glucose classification.", "source":"CDC Diabetes Risk Factors"},
    {"id":"F002", "name":"No reported parent or sibling with type 2 diabetes", "condition":"family_history is False", "indicator":"Family History", "outcome":"No reported family history", "explanation":"No such family history was reported; this does not rule out risk.", "source":"Project logic; question scoped to CDC risk-factor wording"},
    # age
    {"id":"A001", "name":"Age 45 or older", "condition":"age >= 45", "indicator":"Age", "outcome":"Age-related risk factor present", "explanation":"Age 45 or older is a recognized type 2 diabetes risk factor; it does not determine glucose classification.", "source":"CDC Diabetes Risk Factors"},
    {"id":"A002", "name":"Age below 45", "condition":"20 <= age < 45", "indicator":"Age", "outcome":"Age-related risk factor not present", "explanation":"The age-related factor at 45 or older is not present; this does not mean there is no risk.", "source":"Project logic"},
    # insulin
    {"id":"I001", "name":"Insulin value provided", "condition":"insulin is not None", "indicator":"Insulin", "outcome":"Display entered value only", "explanation":"Insulin is displayed without a category because interpretation depends on clinical context and laboratory methods.", "source":"MedlinePlus Insulin in Blood Test"},
    {"id":"I002", "name":"Insulin value not provided", "condition":"insulin is None", "indicator":"Insulin", "outcome":"Not Provided", "explanation":"Insulin is optional and its absence does not block other analysis.", "source":"Project logic"},
    # combined rules
    {"id":"C001", "name":"Random glucose disables fasting thresholds", "condition":"glucose_type == 'Random'", "indicator":"Combined Logic", "outcome":"Do not apply G001–G003", "explanation":"Random glucose is shown as context only; fasting thresholds are not applied.", "source":"Project logic; ADA test criteria distinguish random from fasting"},
    {"id":"C002", "name":"Unknown glucose type disables fasting thresholds", "condition":"glucose_type == 'Unknown'", "indicator":"Combined Logic", "outcome":"Insufficient Data for glucose classification", "explanation":"The measurement type is unknown, so fasting thresholds cannot be applied.", "source":"Project logic"},
    {"id":"C003", "name":"Age below project eligibility", "condition":"age < 20", "indicator":"Eligibility", "outcome":"Stop analysis", "explanation":"The project is scoped to adults aged 20 years and older.", "source":"Project scope; CDC adult BMI categories apply from age 20"},
    {"id":"C004", "name":"Invalid or missing input blocks analysis", "condition":"one or more required values are missing or any value fails validation", "indicator":"Validation", "outcome":"Stop analysis", "explanation":"Do not produce an analysis report from invalid or incomplete required inputs.", "source":"Project logic"},
    {"id":"C005", "name":"Missing insulin does not block analysis", "condition":"insulin is None and all required fields are valid", "indicator":"Combined Logic", "outcome":"Continue analysis", "explanation":"Insulin is optional and is not required for the other indicator analyses.", "source":"Project logic"},
    {"id":"C006", "name":"Use the higher BP category when numbers differ", "condition":"systolic and diastolic values reach different categories", "indicator":"Combined Logic", "outcome":"Display the higher category", "explanation":"The more severe category reached by either systolic or diastolic pressure is displayed.", "source":"AHA/ACC category structure"},
    {"id":"C007", "name":"BMI remains independent of glucose classification", "condition":"BMI has a valid adult category", "indicator":"Combined Logic", "outcome":"Do not change glucose classification", "explanation":"BMI is reported separately and never adds points or changes the glucose classification.", "source":"Project logic"},
]

RULE_COUNT = len(RULES)


# input limits only, not medical thresholds
INPUT_LIMITS = {
    "age": (1, 120),
    "glucose": (20, 600),
    "bmi": (10, 80),
    "systolic_bp": (50, 300),
    "diastolic_bp": (30, 200),
    "insulin": (0, 1000),
}


def validate_patient_data(data: dict[str, Any]) -> list[str]:
    """Return a list of input errors; empty means the input is valid."""
    errors: list[str] = []

    required = [
        "age", "glucose", "glucose_type", "bmi",
        "systolic_bp", "diastolic_bp", "family_history",
    ]
    for field in required:
        if field not in data or data[field] is None:
            errors.append(f"{field.replace('_', ' ').title()} is required.")

    if errors:
        return errors

    numeric_fields = ["age", "glucose", "bmi", "systolic_bp", "diastolic_bp"]
    if data.get("insulin") is not None:
        numeric_fields.append("insulin")

    for field in numeric_fields:
        value = data.get(field)
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            errors.append(f"{field.replace('_', ' ').title()} must be numeric.")
            continue
        low, high = INPUT_LIMITS[field]
        if not low <= value <= high:
            errors.append(
                f"{field.replace('_', ' ').title()} must be between {low} and {high} "
                "for input validation only. These are not medical thresholds."
            )

    if data.get("glucose_type") not in {"Fasting", "Random", "Unknown"}:
        errors.append("Glucose Type must be Fasting, Random, or Unknown.")

    if not isinstance(data.get("family_history"), bool):
        errors.append("Family History must be Yes or No.")

    systolic = data.get("systolic_bp")
    diastolic = data.get("diastolic_bp")
    if isinstance(systolic, (int, float)) and isinstance(diastolic, (int, float)):
        if systolic <= diastolic:
            errors.append("Systolic pressure must be greater than diastolic pressure.")

    return errors


ENGINE_VERSION = "2.0"

GLUCOSE_SOURCE = "ADA Standards of Care in Diabetes—2026"
BMI_SOURCE = "CDC Adult BMI Categories"
BP_SOURCE = "2025 AHA/ACC Blood Pressure Guideline"

GLUCOSE_RULES = {
    "G001": "Fasting glucose below 100",
    "G002": "Fasting glucose 100 to below 126",
    "G003": "Fasting glucose 126 or above",
}
BMI_RULES = {
    "B001": "Underweight BMI category",
    "B002": "Healthy-weight BMI category",
    "B003": "Overweight BMI category",
    "B004": "Class 1 obesity BMI category",
    "B005": "Class 2 obesity BMI category",
    "B006": "Class 3 obesity BMI category",
}
BP_RULES = {
    "BP001": "Normal blood pressure category",
    "BP002": "Elevated blood pressure category",
    "BP003": "Stage 1 hypertension range",
    "BP004": "Stage 2 hypertension range",
    "BP005": "Severe blood pressure range",
}


def _rule(
    rule_id: str,
    name: str,
    indicator: str,
    result: str,
    explanation: str,
    source: str,
) -> dict[str, str]:
    return {
        "rule_id": rule_id,
        "name": name,
        "indicator": indicator,
        "result": result,
        "explanation": explanation,
        "source": source,
    }


def _inactive(rule_id: str, name: str, reason: str = "Condition not met.") -> dict[str, str]:
    return {"rule_id": rule_id, "name": name, "reason": reason, "status": "not_triggered"}


def _bp_component_level(value: int, component: str) -> int:
    if component == "systolic":
        if value > 180:
            return 4
        if value >= 140:
            return 3
        if value >= 130:
            return 2
        if value >= 120:
            return 1
        return 0

    if value > 120:
        return 4
    if value >= 90:
        return 3
    if value >= 80:
        return 2
    return 0


def classify_bmi(bmi: float) -> tuple[str, str, str]:
    if bmi < 18.5:
        return "Underweight", "B001", "BMI is below 18.5 kg/m². BMI is a screening measure, not a diagnosis."
    if bmi < 25:
        return "Healthy Weight", "B002", "BMI is from 18.5 to below 25 kg/m². BMI is a screening measure, not a diagnosis."
    if bmi < 30:
        return "Overweight", "B003", "BMI is from 25 to below 30 kg/m². BMI is a screening measure, not a diagnosis."
    if bmi < 35:
        return "Class 1 Obesity", "B004", "BMI is from 30 to below 35 kg/m². BMI is a screening measure, not a diagnosis."
    if bmi < 40:
        return "Class 2 Obesity", "B005", "BMI is from 35 to below 40 kg/m². BMI is a screening measure, not a diagnosis."
    return "Class 3 Obesity", "B006", "BMI is 40 kg/m² or higher. BMI is a screening measure, not a diagnosis."


def classify_blood_pressure(systolic: int, diastolic: int) -> tuple[str, str, str]:
    if systolic > 180 or diastolic > 120:
        return (
            "Severe Range", "BP005",
            "The reading is above 180 systolic or above 120 diastolic. Repeat the measurement as directed by a healthcare professional and seek prompt medical guidance. If concerning symptoms occur, seek emergency medical help.",
        )
    if systolic >= 140 or diastolic >= 90:
        return "Stage 2 Range", "BP004", "At least one value is in the Stage 2 range. A single reading does not establish a diagnosis."
    if systolic >= 130 or diastolic >= 80:
        return "Stage 1 Range", "BP003", "At least one value is in the Stage 1 range. A single reading does not establish a diagnosis."
    if 120 <= systolic <= 129 and diastolic < 80:
        return "Elevated Range", "BP002", "Systolic pressure is 120–129 mm Hg and diastolic pressure is below 80 mm Hg."
    return "Normal Range", "BP001", "Both values are below 120/80 mm Hg."


def _empty_result(errors: list[str], rule: dict[str, str], summary: str) -> dict[str, Any]:
    return {
        "valid": False,
        "errors": errors,
        "classification": None,
        "classification_label": "Insufficient Data",
        "triggered_rules": [rule],
        "not_triggered_rules": [],
        "warnings": [],
        "indicators": {},
        "summary": summary,
        "engine_version": ENGINE_VERSION,
        "data_quality": {"status": "blocked", "issues": errors, "notes": []},
        "explanations": [],
        "recommendations": [],
        "safety_flags": [],
        "rule_audit": {"triggered": [rule], "not_triggered": [], "total_project_rules": RULE_COUNT},
        "analysis_timestamp_utc": datetime.now(timezone.utc).isoformat(),
    }


def _build_recommendations(
    glucose_class: str | None,
    glucose: float,
    glucose_type: str,
    bp_rule: str,
    bmi_rule: str,
) -> list[dict[str, str]]:
    items: list[dict[str, str]] = []

    if glucose_type != "Fasting":
        items.append({
            "category": "glucose",
            "priority": "information",
            "title": "A fasting comparison is unavailable",
            "message": "This reading was not classified using fasting thresholds. Ask a qualified healthcare professional which test and timing are appropriate.",
        })
    elif glucose < 70:
        items.append({
            "category": "glucose",
            "priority": "attention",
            "title": "Review the low glucose reading",
            "message": "A value below 70 mg/dL should not be treated as a reassuring result. Seek qualified medical advice, especially if symptoms are present.",
        })
    elif glucose_class == "Low Indicator Level":
        items.append({
            "category": "glucose",
            "priority": "maintenance",
            "title": "Maintain healthy routines",
            "message": "Continue balanced meals, suitable regular activity, and routine health checks. A result in this range does not rule out diabetes.",
        })
    elif glucose_class == "Moderate Indicator Level":
        items.append({
            "category": "glucose",
            "priority": "follow_up",
            "title": "Discuss the result with a healthcare professional",
            "message": "Ask whether repeat testing or an A1C test is appropriate. Balanced meals and limiting sugary drinks may support general health.",
        })
    elif glucose_class == "High Indicator Level":
        items.append({
            "category": "glucose",
            "priority": "medical_review",
            "title": "Arrange clinical evaluation",
            "message": "This result reaches a laboratory threshold that requires clinical confirmation. Do not self-diagnose or start medication based on this report.",
        })

    if bp_rule == "BP005":
        items.append({
            "category": "blood_pressure",
            "priority": "urgent_review",
            "title": "Blood pressure needs prompt attention",
            "message": "Seek prompt medical guidance. If concerning symptoms occur, seek emergency medical help.",
        })
    elif bp_rule in {"BP003", "BP004"}:
        items.append({
            "category": "blood_pressure",
            "priority": "follow_up",
            "title": "Review the blood pressure reading",
            "message": "A single measurement cannot diagnose hypertension. Discuss repeat measurements and interpretation with a healthcare professional.",
        })
    elif bp_rule == "BP002":
        items.append({
            "category": "blood_pressure",
            "priority": "maintenance",
            "title": "Keep monitoring blood pressure",
            "message": "Use correct measurement technique and discuss repeated elevated readings with a healthcare professional.",
        })

    if bmi_rule != "B002":
        items.append({
            "category": "bmi",
            "priority": "information",
            "title": "Interpret BMI in context",
            "message": "BMI is a screening measure and does not describe health on its own. Discuss its meaning in the context of age, health history, and other measurements.",
        })

    return items


def analyze_data(data: dict[str, Any]) -> dict[str, Any]:
    """Run the 27 rules on one patient record and return the result."""
    errors = validate_patient_data(data)
    triggered: list[dict[str, str]] = []
    inactive: list[dict[str, str]] = []
    warnings: list[str] = []
    explanations: list[dict[str, str]] = []
    safety_flags: list[dict[str, str]] = []

    if errors:
        block_rule = _rule(
            "C004", "Invalid or missing input blocks analysis", "Validation",
            "Blocked", "; ".join(errors), "Project logic",
        )
        return _empty_result(
            errors, block_rule,
            "Analysis was not performed because one or more inputs are invalid.",
        )

    if data["age"] < 20:
        eligibility_rule = _rule(
            "C003", "Age below project eligibility", "Age", "Not eligible",
            "This educational project is scoped to adults aged 20 years and older.",
            "Project scope",
        )
        return _empty_result(
            ["This project supports adults aged 20 years and older."],
            eligibility_rule,
            "Analysis was not performed because the age is outside the project's defined scope.",
        )

    inactive.extend([
        "C003 — Age below project eligibility",
        "C004 — Invalid or missing input blocks analysis",
    ])

    age = int(data["age"])
    glucose = float(data["glucose"])
    glucose_type = data["glucose_type"]
    bmi = float(data["bmi"])
    systolic = int(data["systolic_bp"])
    diastolic = int(data["diastolic_bp"])
    family_history = data["family_history"]
    insulin = data.get("insulin")

    # age
    if age >= 45:
        triggered.append(_rule("A001", "Age 45 or older", "Age", "Risk factor present",
            "Age 45 or older is a recognized type 2 diabetes risk factor; it does not determine the glucose category.",
            "CDC Diabetes Risk Factors"))
        inactive.append("A002 — Age below 45")
    else:
        triggered.append(_rule("A002", "Age below 45", "Age", "Context only",
            "The age-related risk factor at 45 years or older is not present; this does not mean there is no risk.",
            "Project logic"))
        inactive.append("A001 — Age 45 or older")

    # family history
    if family_history:
        triggered.append(_rule("F001", "Parent or sibling with type 2 diabetes", "Family History",
            "Risk factor present",
            "A parent or sibling with type 2 diabetes is a recognized risk factor. It does not change the glucose category.",
            "CDC Diabetes Risk Factors"))
        inactive.append("F002 — No reported family history")
    else:
        triggered.append(_rule("F002", "No reported parent or sibling with type 2 diabetes",
            "Family History", "Context only",
            "No such family history was reported. This does not rule out risk.",
            "Project logic"))
        inactive.append("F001 — Parent or sibling with type 2 diabetes")

    # BMI
    bmi_label, bmi_rule, bmi_explanation = classify_bmi(bmi)
    triggered.append(_rule(bmi_rule, BMI_RULES[bmi_rule], "BMI", bmi_label, bmi_explanation, BMI_SOURCE))
    inactive.extend(f"{rid} — {name}" for rid, name in BMI_RULES.items() if rid != bmi_rule)

    # blood pressure
    bp_label, bp_rule, bp_explanation = classify_blood_pressure(systolic, diastolic)
    triggered.append(_rule(bp_rule, BP_RULES[bp_rule], "Blood Pressure", bp_label, bp_explanation, BP_SOURCE))
    inactive.extend(f"{rid} — {name}" for rid, name in BP_RULES.items() if rid != bp_rule)

    if bp_rule == "BP005":
        message = "Blood pressure is in a severe range. Seek prompt medical guidance; if concerning symptoms occur, seek emergency medical help."
        warnings.append(message)
        safety_flags.append({"level": "urgent_review", "indicator": "Blood Pressure", "message": message})

    # insulin is optional
    if insulin is None:
        triggered.append(_rule("I002", "Insulin value not provided", "Insulin", "Not Provided",
            "Insulin is optional and is not used in the final classification.", "Project logic"))
        inactive.append("I001 — Insulin value provided")
    else:
        triggered.append(_rule("I001", "Insulin value provided", "Insulin",
            f"{insulin} µIU/mL (display only)",
            "The value is displayed without a medical category because interpretation depends on context and laboratory methods.",
            "MedlinePlus Insulin Blood Test"))
        inactive.append("I002 — Insulin value not provided")

    # fasting thresholds only apply to fasting readings
    glucose_class: str | None = None
    glucose_rule: str | None = None
    if glucose_type == "Random":
        triggered.append(_rule("C001", "Random glucose disables fasting thresholds", "Combined Logic",
            "Fasting rules disabled",
            "Random glucose is shown as context only; fasting thresholds were not applied.",
            "Project logic"))
        inactive.append("C002 — Unknown glucose type disables fasting thresholds")
        glucose_message = "Random glucose is shown as context only; fasting thresholds were not applied."
    elif glucose_type == "Unknown":
        triggered.append(_rule("C002", "Unknown glucose type disables fasting thresholds", "Combined Logic",
            "Fasting rules disabled",
            "The measurement type is unknown, so fasting thresholds cannot be safely applied.",
            "Project logic"))
        inactive.append("C001 — Random glucose disables fasting thresholds")
        glucose_message = "Measurement type is unknown; no fasting glucose classification was produced."
    else:  # validation restricts this branch to "Fasting"
        inactive.extend([
            "C001 — Random glucose disables fasting thresholds",
            "C002 — Unknown glucose type disables fasting thresholds",
        ])
        if glucose < 100:
            glucose_class, glucose_rule = "Low Indicator Level", "G001"
            glucose_message = "Fasting glucose is below 100 mg/dL, within the reference range used by this educational system."
            rule_name = GLUCOSE_RULES[glucose_rule]
        elif glucose < 126:
            glucose_class, glucose_rule = "Moderate Indicator Level", "G002"
            glucose_message = "Fasting glucose is 100 to below 126 mg/dL, within the impaired fasting glucose range."
            rule_name = GLUCOSE_RULES[glucose_rule]
        else:
            glucose_class, glucose_rule = "High Indicator Level", "G003"
            glucose_message = "Fasting glucose is 126 mg/dL or higher, reaching a laboratory threshold that requires clinical confirmation. This application does not diagnose."
            rule_name = GLUCOSE_RULES[glucose_rule]

        triggered.append(_rule(glucose_rule, rule_name, "Glucose", glucose_class, glucose_message, GLUCOSE_SOURCE))
        inactive.extend(f"{rid} — {name}" for rid, name in GLUCOSE_RULES.items() if rid != glucose_rule)

        if glucose < 70:
            low_message = (
                "The entered glucose value is below 70 mg/dL. The Low Indicator label does not mean "
                "this low reading is necessarily healthy; seek qualified medical advice, especially if symptoms are present."
            )
            warnings.append(low_message)
            safety_flags.append({"level": "attention", "indicator": "Glucose", "message": low_message})

    # C006: compare the categories, not the raw numbers
    systolic_level = _bp_component_level(systolic, "systolic")
    diastolic_level = _bp_component_level(diastolic, "diastolic")
    if systolic_level != diastolic_level:
        triggered.append(_rule("C006", "Use the higher BP category when numbers differ",
            "Combined Logic", f"Selected: {bp_label}",
            "Systolic and diastolic components reach different categories; the higher category is displayed.",
            "AHA/ACC category structure"))
    else:
        inactive.append("C006 — Use the higher BP category when numbers differ")

    # C007: BMI never changes the glucose result
    triggered.append(_rule("C007", "BMI remains independent of glucose classification",
        "Combined Logic", "Independent indicator",
        "BMI is reported separately and never adds points or changes the glucose classification.",
        "Project logic"))

    # C005: a missing insulin value does not block
    if insulin is None:
        triggered.append(_rule("C005", "Missing insulin does not block analysis",
            "Combined Logic", "Analysis continues",
            "Insulin is optional; its absence does not prevent other indicator analysis.",
            "Project logic"))
    else:
        inactive.append("C005 — Missing insulin does not block analysis")

    indicators = {
        "glucose": {
            "value": glucose, "unit": "mg/dL", "type": glucose_type,
            "classification": glucose_class or "Not classified", "rule_id": glucose_rule,
        },
        "bmi": {"value": bmi, "unit": "kg/m²", "classification": bmi_label, "rule_id": bmi_rule},
        "blood_pressure": {
            "systolic": systolic, "diastolic": diastolic, "unit": "mmHg",
            "classification": bp_label, "rule_id": bp_rule,
        },
        "family_history": {"value": family_history, "display": "Yes" if family_history else "No"},
        "age": {"value": age, "unit": "years"},
        "insulin": {
            "value": insulin, "unit": "µIU/mL",
            "display": "Not Provided" if insulin is None else str(insulin),
        },
    }

    if glucose_class is None:
        final_label = "Insufficient Data"
        summary = glucose_message
    else:
        final_label = glucose_class
        summary = (
            f"The final classification is based only on fasting glucose ({glucose:g} mg/dL). "
            "BMI, blood pressure, age, family history, and insulin are reported separately "
            "and do not change this classification."
        )

    for item in triggered:
        explanations.append({
            "rule_id": item["rule_id"],
            "title": item["name"],
            "why": item["explanation"],
            "effect": item["result"],
        })

    quality_notes = []
    if glucose_type != "Fasting":
        quality_notes.append("Glucose measurement type does not support fasting-threshold classification.")
    if insulin is None:
        quality_notes.append("Insulin is optional and was not supplied.")
    if glucose_type == "Fasting":
        quality_notes.append("Fasting classification assumes the measurement was collected after the required fasting period.")
    data_quality = {
        "status": "valid_with_notes" if quality_notes else "valid",
        "issues": [],
        "notes": quality_notes,
        "required_fields_valid": True,
    }

    recommendations = _build_recommendations(glucose_class, glucose, glucose_type, bp_rule, bmi_rule)

    return {
        "valid": True,
        "errors": [],
        "classification": glucose_class,
        "classification_label": final_label,
        "triggered_rules": triggered,
        "not_triggered_rules": inactive,
        "warnings": warnings,
        "indicators": indicators,
        "summary": summary,
        "engine_version": ENGINE_VERSION,
        "data_quality": data_quality,
        "explanations": explanations,
        "recommendations": recommendations,
        "safety_flags": safety_flags,
        "rule_audit": {
            "triggered": triggered,
            "not_triggered": [_inactive(
                item.split(" — ", 1)[0],
                item.split(" — ", 1)[1] if " — " in item else item,
            ) for item in inactive],
            "total_project_rules": RULE_COUNT,
            "evaluated_triggered_count": len(triggered),
            "evaluated_not_triggered_count": len(inactive),
        },
        "analysis_timestamp_utc": datetime.now(timezone.utc).isoformat(),
    }


REPORT_VERSION = "2.0"

DISCLAIMER = (
    "This educational application is not a medical device and does not diagnose, "
    "predict, or estimate the probability of diabetes. It applies disclosed rules "
    "to entered values only. A single reading cannot confirm a diagnosis. "
    "Discuss concerning readings and health questions with a qualified healthcare professional."
)

SCOPE_NOTE = (
    "This project is designed for adults aged 20 years and older. Its glucose "
    "classification uses fasting glucose thresholds only when the measurement "
    "type is confirmed as fasting. BMI, blood pressure, age, family history, "
    "and insulin are reported separately and are not combined into a risk score."
)

PRIORITY_ORDER = {
    "urgent_review": 0,
    "attention": 1,
    "medical_review": 2,
    "follow_up": 3,
    "maintenance": 4,
    "information": 5,
}


def _safe_dict(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _safe_list(value: Any) -> list[Any]:
    return value if isinstance(value, list) else []


def _display(value: Any, fallback: str = "Not available") -> str:
    if value is None or value == "":
        return fallback
    if isinstance(value, float):
        return f"{value:g}"
    return str(value)


def _normalise_recommendations(items: Any) -> list[dict[str, str]]:
    normalised: list[dict[str, str]] = []
    for item in _safe_list(items):
        if isinstance(item, str):
            normalised.append({
                "category": "general",
                "priority": "information",
                "title": "Recommended next step",
                "message": item,
            })
        elif isinstance(item, dict):
            normalised.append({
                "category": _display(item.get("category"), "general"),
                "priority": _display(item.get("priority"), "information"),
                "title": _display(item.get("title"), "Recommended next step"),
                "message": _display(item.get("message"), "No additional details provided."),
            })
    return sorted(
        normalised,
        key=lambda item: PRIORITY_ORDER.get(item["priority"], 99),
    )


def _normalise_rules(items: Any) -> list[dict[str, str]]:
    output: list[dict[str, str]] = []
    for item in _safe_list(items):
        if isinstance(item, dict):
            output.append({
                "rule_id": _display(item.get("rule_id"), "Unspecified"),
                "name": _display(item.get("name"), "Unnamed rule"),
                "indicator": _display(item.get("indicator"), "General"),
                "result": _display(item.get("result"), "Triggered"),
                "explanation": _display(item.get("explanation"), "No explanation supplied."),
                "source": _display(item.get("source"), "Not specified"),
                "status": "triggered",
            })
        elif isinstance(item, str):
            rule_id, separator, name = item.partition(" — ")
            output.append({
                "rule_id": rule_id if separator else "Unspecified",
                "name": name if separator else item,
                "indicator": "General",
                "result": "Not triggered",
                "explanation": "This rule was not activated for the supplied inputs.",
                "source": "Not specified",
                "status": "not_triggered",
            })
    return output


def _input_summary(data: Any) -> dict[str, Any]:
    source = _safe_dict(data)
    keys = (
        "age", "glucose", "glucose_type", "bmi", "height", "weight",
        "systolic_bp", "diastolic_bp", "family_history", "insulin",
    )
    return {key: source.get(key) for key in keys if key in source}


def _indicator_sections(indicators: Any) -> dict[str, dict[str, Any]]:
    source = _safe_dict(indicators)
    glucose = _safe_dict(source.get("glucose"))
    bmi = _safe_dict(source.get("bmi"))
    bp = _safe_dict(source.get("blood_pressure"))
    age = _safe_dict(source.get("age"))
    family = _safe_dict(source.get("family_history"))
    insulin = _safe_dict(source.get("insulin"))

    glucose_type = _display(glucose.get("type"), "Unknown")
    glucose_class = _display(glucose.get("classification"), "Not classified")
    glucose_is_fasting = glucose_type.lower() == "fasting"

    return {
        "glucose": {
            "name": "Glucose",
            "value": glucose.get("value"),
            "unit": _display(glucose.get("unit"), "mg/dL"),
            "measurement_type": glucose_type,
            "classification": glucose_class,
            "rule_id": glucose.get("rule_id"),
            "used_for_final_classification": glucose_is_fasting,
            "interpretation": (
                "Used as the sole basis for the project's glucose classification."
                if glucose_is_fasting
                else "Not classified using fasting thresholds because the measurement is not confirmed as fasting."
            ),
        },
        "bmi": {
            "name": "BMI",
            "value": bmi.get("value"),
            "unit": _display(bmi.get("unit"), "kg/m²"),
            "classification": _display(bmi.get("classification"), "Not available"),
            "rule_id": bmi.get("rule_id"),
            "used_for_final_classification": False,
            "interpretation": "Reported independently; BMI is a screening measure and is not a diagnosis.",
        },
        "blood_pressure": {
            "name": "Blood Pressure",
            "systolic": bp.get("systolic"),
            "diastolic": bp.get("diastolic"),
            "unit": _display(bp.get("unit"), "mmHg"),
            "classification": _display(bp.get("classification"), "Not available"),
            "rule_id": bp.get("rule_id"),
            "used_for_final_classification": False,
            "interpretation": "Reported independently; one reading cannot establish a diagnosis.",
        },
        "age": {
            "name": "Age",
            "value": age.get("value"),
            "unit": _display(age.get("unit"), "years"),
            "used_for_final_classification": False,
            "interpretation": "Context only; it does not change the glucose classification.",
        },
        "family_history": {
            "name": "Family History",
            "value": family.get("value"),
            "display": _display(family.get("display")),
            "used_for_final_classification": False,
            "interpretation": "Context only; it does not change the glucose classification.",
        },
        "insulin": {
            "name": "Insulin",
            "value": insulin.get("value"),
            "unit": _display(insulin.get("unit"), "µIU/mL"),
            "display": _display(insulin.get("display")),
            "used_for_final_classification": False,
            "interpretation": "Optional display-only value; no insulin category is inferred.",
        },
    }


def _build_contributors(indicators: dict[str, dict[str, Any]]) -> list[str]:
    glucose = indicators["glucose"]
    if glucose["used_for_final_classification"]:
        return [
            f"Fasting glucose: {_display(glucose['value'])} {glucose['unit']} "
            "(the only indicator used for the final glucose classification)."
        ]
    return [
        "No glucose indicator contributes to a final glucose classification "
        "because the measurement is not confirmed as fasting."
    ]


def _build_contextual_text(indicators: dict[str, dict[str, Any]]) -> list[str]:
    bmi = indicators["bmi"]
    bp = indicators["blood_pressure"]
    age = indicators["age"]
    family = indicators["family_history"]
    insulin = indicators["insulin"]
    return [
        f"BMI: {_display(bmi['value'])} {bmi['unit']} — {bmi['classification']} (independent screening indicator)",
        f"Blood pressure: {_display(bp['systolic'])}/{_display(bp['diastolic'])} {bp['unit']} — {bp['classification']} (independent indicator)",
        f"Age: {_display(age['value'])} {age['unit']} (context only)",
        f"Family history: {family['display']} (context only)",
        f"Insulin: {insulin['display']} (display only)",
    ]


def _build_quality_notes(result: dict[str, Any], indicators: dict[str, dict[str, Any]]) -> dict[str, Any]:
    quality = _safe_dict(result.get("data_quality"))
    notes = [str(item) for item in _safe_list(quality.get("notes"))]
    issues = [str(item) for item in _safe_list(quality.get("issues"))]
    if not indicators["glucose"]["used_for_final_classification"]:
        note = "Fasting glucose thresholds were not applied."
        if note not in notes:
            notes.append(note)
    if indicators["insulin"]["value"] is None:
        note = "Insulin was not provided; this does not block the analysis."
        if note not in notes:
            notes.append(note)
    return {
        "status": _display(quality.get("status"), "not specified"),
        "issues": issues,
        "notes": notes,
    }


def _build_safety_section(result: dict[str, Any]) -> dict[str, Any]:
    flags = []
    for item in _safe_list(result.get("safety_flags")):
        if isinstance(item, dict):
            flags.append({
                "level": _display(item.get("level"), "information"),
                "indicator": _display(item.get("indicator"), "General"),
                "message": _display(item.get("message")),
            })
    warnings = [str(item) for item in _safe_list(result.get("warnings"))]
    # keep warnings that no flag covers yet
    known_messages = {flag["message"] for flag in flags}
    for warning in warnings:
        if warning not in known_messages:
            flags.append({
                "level": "attention",
                "indicator": "General",
                "message": warning,
            })
    flags.sort(key=lambda item: PRIORITY_ORDER.get(item["level"], 99))
    return {"flags": flags, "has_alerts": bool(flags)}


def _build_rule_audit(result: dict[str, Any]) -> dict[str, Any]:
    audit = _safe_dict(result.get("rule_audit"))
    triggered_source = audit.get("triggered", result.get("triggered_rules", []))
    inactive_source = audit.get("not_triggered", result.get("not_triggered_rules", []))
    triggered = _normalise_rules(triggered_source)
    inactive = _normalise_rules(inactive_source)
    declared_total = audit.get("total_project_rules", 27)
    return {
        "declared_project_rule_count": declared_total,
        "triggered_count": len(triggered),
        "not_triggered_count": len(inactive),
        "triggered": triggered,
        "not_triggered": inactive,
        "note": (
            "Rule counts describe rule activation only. They are not a severity score, "
            "risk score, or probability."
        ),
    }


def build_report(data: dict, result: dict) -> dict[str, Any]:
    """Turn an analysis result into the report dict used by the UI and exports."""
    result = _safe_dict(result)
    valid = bool(result.get("valid"))

    if not valid:
        errors = [str(item) for item in _safe_list(result.get("errors"))]
        if not errors:
            errors = ["Analysis could not be completed because the input was invalid or incomplete."]
        report = {
            "report_version": REPORT_VERSION,
            "engine_version": _display(result.get("engine_version"), "Unknown"),
            "status": "blocked",
            "classification": "Insufficient Data",
            "summary": _display(result.get("summary"), "Analysis could not be completed."),
            "triggered_rules": _normalise_rules(result.get("triggered_rules")),
            "contributing_indicators": [],
            "contextual_indicators": [],
            "indicators_without_triggered_rules": _normalise_rules(result.get("not_triggered_rules")),
            "input_summary": _input_summary(data),
            "recommendations": [{
                "category": "data_quality",
                "priority": "information",
                "title": "Correct the input data",
                "message": "Correct the input errors and run the analysis again.",
            }],
            "data_quality": {
                "status": "blocked",
                "issues": errors,
                "notes": [],
            },
            "safety": _build_safety_section(result),
            "explanations": _safe_list(result.get("explanations")),
            "rule_audit": _build_rule_audit(result),
            "disclaimer": DISCLAIMER,
            "scope_note": SCOPE_NOTE,
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "analysis_timestamp_utc": result.get("analysis_timestamp_utc"),
        }
        report["recommendation_text"] = [item["message"] for item in report["recommendations"]]
        return report

    indicators = _indicator_sections(result.get("indicators"))
    recommendations = _normalise_recommendations(result.get("recommendations"))
    if not recommendations:
        recommendations = _normalise_recommendations([
            "Discuss questions about health measurements with a qualified healthcare professional.",
            "A single reading is not enough to establish a diagnosis.",
        ])

    rules = _normalise_rules(result.get("triggered_rules"))
    inactive = _normalise_rules(result.get("not_triggered_rules"))
    safety = _build_safety_section(result)
    quality = _build_quality_notes(result, indicators)
    audit = _build_rule_audit(result)

    contributors = _build_contributors(indicators)
    contextual = _build_contextual_text(indicators)
    recommendation_text = [item["message"] for item in recommendations]

    report = {
        "report_version": REPORT_VERSION,
        "engine_version": _display(result.get("engine_version"), "Unknown"),
        "status": "complete",
        "classification": _display(result.get("classification_label"), "Insufficient Data"),
        "summary": _display(result.get("summary"), "No summary supplied."),
        "triggered_rules": rules,
        "contributing_indicators": contributors,
        "contextual_indicators": contextual,
        "indicators_without_triggered_rules": inactive,
        "input_summary": _input_summary(data),
        "recommendations": recommendations,
        "recommendation_text": recommendation_text,
        "indicators": indicators,
        "data_quality": quality,
        "safety": safety,
        "explanations": _safe_list(result.get("explanations")),
        "rule_audit": audit,
        "disclaimer": DISCLAIMER,
        "scope_note": SCOPE_NOTE,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "analysis_timestamp_utc": result.get("analysis_timestamp_utc"),
    }
    return report


def report_to_markdown(report: dict[str, Any]) -> str:
    report = _safe_dict(report)
    lines = [
        "# GlycoSense — Diabetes Risk Analysis Report",
        "",
        f"**Report version:** {_display(report.get('report_version'))}  ",
        f"**Engine version:** {_display(report.get('engine_version'))}  ",
        f"**Status:** {_display(report.get('status'))}  ",
        f"**Generated (UTC):** {_display(report.get('generated_at_utc'))}",
        "",
        "## Assessment",
        "",
        f"**{_display(report.get('classification'))}**",
        "",
        _display(report.get("summary")),
        "",
        "## Indicator overview",
        "",
    ]

    indicators = _safe_dict(report.get("indicators"))
    if indicators:
        glucose = indicators.get("glucose", {})
        bmi = indicators.get("bmi", {})
        bp = indicators.get("blood_pressure", {})
        lines.extend([
            f"- **Glucose:** {_display(glucose.get('value'))} {_display(glucose.get('unit'))}; "
            f"{_display(glucose.get('classification'))}; type: {_display(glucose.get('measurement_type'))}.",
            f"- **BMI:** {_display(bmi.get('value'))} {_display(bmi.get('unit'))}; "
            f"{_display(bmi.get('classification'))}.",
            f"- **Blood pressure:** {_display(bp.get('systolic'))}/{_display(bp.get('diastolic'))} "
            f"{_display(bp.get('unit'))}; {_display(bp.get('classification'))}.",
        ])
    else:
        lines.append("Indicator details are unavailable.")

    lines.extend(["", "## Contributing indicator", ""])
    lines.extend(f"- {item}" for item in _safe_list(report.get("contributing_indicators")))
    lines.extend(["", "## Contextual indicators", ""])
    lines.extend(f"- {item}" for item in _safe_list(report.get("contextual_indicators")))

    lines.extend(["", "## Safety notices", ""])
    safety = _safe_dict(report.get("safety"))
    flags = _safe_list(safety.get("flags"))
    if flags:
        for flag in flags:
            if isinstance(flag, dict):
                lines.append(
                    f"- **{_display(flag.get('level'))} — {_display(flag.get('indicator'))}:** "
                    f"{_display(flag.get('message'))}"
                )
    else:
        lines.append("No additional safety notice was returned by the analysis engine.")

    lines.extend(["", "## Recommendations", ""])
    for item in _safe_list(report.get("recommendations")):
        if isinstance(item, dict):
            lines.append(
                f"- **{_display(item.get('title'))}:** {_display(item.get('message'))}"
            )
        else:
            lines.append(f"- {item}")

    lines.extend(["", "## Rule audit", ""])
    audit = _safe_dict(report.get("rule_audit"))
    lines.append(
        f"- Declared project rules: {_display(audit.get('declared_project_rule_count'))}"
    )
    lines.append(f"- Triggered rule records: {_display(audit.get('triggered_count'), '0')}")
    lines.append(f"- Not-triggered rule records: {_display(audit.get('not_triggered_count'), '0')}")
    lines.append(f"- {_display(audit.get('note'))}")

    lines.extend(["", "## Data quality", ""])
    quality = _safe_dict(report.get("data_quality"))
    lines.append(f"- Status: {_display(quality.get('status'))}")
    for issue in _safe_list(quality.get("issues")):
        lines.append(f"- Issue: {issue}")
    for note in _safe_list(quality.get("notes")):
        lines.append(f"- Note: {note}")

    lines.extend([
        "",
        "## Scope and disclaimer",
        "",
        _display(report.get("scope_note"), SCOPE_NOTE),
        "",
        _display(report.get("disclaimer"), DISCLAIMER),
        "",
    ])
    return "\n".join(lines)


# chart colours
THEME = {
    "background": "#FFFFFF",
    "surface": "#F6F8FC",
    "text": "#253247",
    "muted": "#718096",
    "grid": "#E8EDF4",
    "blue": "#4778C7",
    "blue_light": "#91ACD8",
    "green": "#36A879",
    "amber": "#E5AD43",
    "orange": "#D98A62",
    "red": "#D96A66",
    "red_dark": "#B84D59",
    "grey": "#AAB5C4",
}

GLUCOSE_BANDS = [
    (0, 100, "Below 100", THEME["green"]),
    (100, 126, "100–125", THEME["amber"]),
    (126, 220, "126+", THEME["red"]),
]
BMI_BANDS = [
    (10, 18.5, "Below 18.5", THEME["blue_light"]),
    (18.5, 25, "18.5–24.9", THEME["green"]),
    (25, 30, "25–29.9", THEME["amber"]),
    (30, 35, "30–34.9", THEME["orange"]),
    (35, 40, "35–39.9", THEME["red"]),
    (40, 50, "40+", THEME["red_dark"]),
]


def _number(value: Any, fallback: float | None = None) -> float | None:
    try:
        converted = float(value)
    except (TypeError, ValueError):
        return fallback
    return converted if math.isfinite(converted) else fallback


def _base_chart(
    figsize: tuple[float, float] = (7.2, 3.0),
    *,
    title: str | None = None,
    xlabel: str | None = None,
    ylabel: str | None = None,
) -> tuple[Figure, Any]:
    fig, ax = plt.subplots(figsize=figsize, dpi=110)
    fig.patch.set_facecolor(THEME["background"])
    ax.set_facecolor(THEME["background"])
    if title:
        ax.set_title(title, loc="left", fontsize=11, fontweight="bold",
                     color=THEME["text"], pad=14)
    if xlabel:
        ax.set_xlabel(xlabel, fontsize=8.5, color=THEME["muted"], labelpad=8)
    if ylabel:
        ax.set_ylabel(ylabel, fontsize=8.5, color=THEME["muted"], labelpad=8)
    ax.tick_params(axis="both", labelsize=8, colors=THEME["muted"], length=0, pad=6)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(THEME["grid"])
    ax.spines["bottom"].set_color(THEME["grid"])
    fig.tight_layout(pad=1.6)
    return fig, ax


def _empty_chart(message: str, title: str = "Chart unavailable",
                 figsize: tuple[float, float] = (7.2, 2.6)) -> Figure:
    fig, ax = _base_chart(figsize, title=title)
    ax.text(0.5, 0.5, message, transform=ax.transAxes, ha="center", va="center",
            color=THEME["muted"], fontsize=9, wrap=True)
    ax.set_axis_off()
    fig.tight_layout()
    return fig


def _add_reference_bands(
    ax: Any,
    bands: Iterable[tuple[float, float, str, str]],
    *,
    y: float = 0,
    height: float = 0.36,
    label_y: float = -0.32,
    fontsize: int = 8,
) -> None:
    for start, end, label, color in bands:
        ax.barh([y], [end - start], left=start, color=color, height=height,
                edgecolor="white", linewidth=1.2, zorder=2)
        ax.text((start + end) / 2, label_y, label, ha="center", va="top",
                fontsize=fontsize, color=THEME["muted"])


def _marker_label(ax: Any, value: float, y: float, text: str, xmin: float, xmax: float) -> None:
    ax.axvline(value, color=THEME["text"], linewidth=2, ymin=0.17, ymax=0.88, zorder=4)
    x_position = min(max(value, xmin + (xmax - xmin) * 0.08),
                     xmax - (xmax - xmin) * 0.08)
    ax.text(x_position, y, text, ha="center", va="bottom", fontsize=8.5,
            fontweight="bold", color=THEME["text"], zorder=5)


def glucose_reference_chart(glucose: float, glucose_type: str) -> Figure:
    value = _number(glucose)
    kind = str(glucose_type or "Unknown").strip().title()
    if kind != "Fasting":
        return _empty_chart(
            "Fasting reference bands are not applied to this measurement type.",
            title="Glucose measurement",
            figsize=(8, 2.0),
        )
    if value is None or value < 0:
        return _empty_chart("Enter a valid non-negative glucose value.",
                            title="Fasting glucose reference")

    fig, ax = _base_chart(
        (8, 2.25),
        title="Fasting glucose reference",
        xlabel="Fasting glucose (mg/dL)",
    )
    xmin, xmax = 0.0, max(220.0, value * 1.08)
    bands = list(GLUCOSE_BANDS)
    # stretch the last band when the value is off the scale
    if xmax > 220:
        bands[-1] = (126, xmax, "126+", THEME["red"])
    _add_reference_bands(ax, bands)
    _marker_label(ax, value, 0.34, f"Entered: {value:g}", xmin, xmax)
    ax.set_xlim(xmin, xmax)
    ax.set_ylim(-0.55, 0.62)
    ax.set_yticks([])
    ax.grid(axis="x", color=THEME["grid"], linewidth=0.8, zorder=0)
    ax.set_axisbelow(True)
    fig.tight_layout()
    return fig


def bmi_reference_chart(bmi: float) -> Figure:
    value = _number(bmi)
    if value is None or value <= 0:
        return _empty_chart("Enter a valid positive BMI value.",
                            title="Adult BMI reference")
    fig, ax = _base_chart(
        (8, 2.25),
        title="Adult BMI reference",
        xlabel="BMI (kg/m²) — adult screening categories",
    )
    xmin = 10.0
    xmax = max(50.0, value * 1.08)
    bands = list(BMI_BANDS)
    if xmax > 50:
        bands[-1] = (40, xmax, "40+", THEME["red_dark"])
    _add_reference_bands(ax, bands, fontsize=7.5)
    _marker_label(ax, value, 0.34, f"Entered: {value:g}", xmin, xmax)
    ax.set_xlim(xmin, xmax)
    ax.set_ylim(-0.55, 0.62)
    ax.set_yticks([])
    ax.grid(axis="x", color=THEME["grid"], linewidth=0.8, zorder=0)
    ax.set_axisbelow(True)
    fig.tight_layout()
    return fig


def blood_pressure_chart(systolic: float, diastolic: float) -> Figure:
    sys_value = _number(systolic)
    dia_value = _number(diastolic)
    if sys_value is None or dia_value is None or sys_value <= 0 or dia_value <= 0:
        return _empty_chart("Valid systolic and diastolic values are required.",
                            title="Blood pressure")
    labels = ["Systolic", "Diastolic"]
    values = [sys_value, dia_value]
    fig, ax = _base_chart(
        (7.2, 2.8),
        title="Blood pressure readings",
        xlabel="Pressure (mmHg)",
    )
    bars = ax.barh(labels, values, color=[THEME["blue"], THEME["blue_light"]],
                   height=0.48, edgecolor="none", zorder=3)
    ax.bar_label(bars, labels=[f"{v:g} mmHg" for v in values], padding=6,
                 fontsize=8.5, color=THEME["text"])
    ax.set_xlim(0, max(values) * 1.28)
    ax.xaxis.set_major_locator(MaxNLocator(nbins=5, integer=True))
    ax.grid(axis="x", color=THEME["grid"], linewidth=0.8, zorder=0)
    ax.set_axisbelow(True)
    fig.tight_layout()
    return fig


def indicator_bar_chart(data: dict) -> Figure:
    if not isinstance(data, dict):
        return _empty_chart("Blood pressure data is unavailable.", title="Blood pressure")
    return blood_pressure_chart(data.get("systolic_bp"), data.get("diastolic_bp"))


def triggered_rules_chart(result: dict) -> Figure:
    rules = result.get("triggered_rules", []) if isinstance(result, dict) else []
    counts: Counter[str] = Counter()
    for rule in rules:
        if isinstance(rule, dict):
            group = str(rule.get("indicator", "Other"))
            counts[group] += 1
    if not counts:
        return _empty_chart("No triggered-rule details are available.",
                            title="Rule activity")
    labels = list(counts.keys())
    values = [counts[label] for label in labels]
    fig, ax = _base_chart((7.2, max(2.8, 0.48 * len(labels) + 1.2)),
                          title="Triggered rules by indicator",
                          xlabel="Number of triggered rules")
    bars = ax.barh(labels[::-1], values[::-1], color=THEME["blue_light"],
                   height=0.55, edgecolor="none", zorder=3)
    ax.bar_label(bars, padding=5, fontsize=8.5, color=THEME["text"])
    ax.set_xlim(0, max(values) + 1.2)
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    ax.grid(axis="x", color=THEME["grid"], linewidth=0.8, zorder=0)
    ax.set_axisbelow(True)
    fig.tight_layout()
    return fig


DEMO_CASES = {
    "normal_fasting": {"name_en":"Typical fasting range","name_ar":"سكر صائم ضمن النطاق المرجعي","description_en":"Fasting glucose below 100 mg/dL.","description_ar":"قراءة سكر صائم أقل من 100 مجم/ديسيلتر.","data":{"age":32,"glucose":92.0,"glucose_type":"Fasting","height_cm":168.0,"weight_kg":64.0,"systolic_bp":116,"diastolic_bp":74,"family_history":False,"insulin":None}},
    "moderate_fasting": {"name_en":"Moderate fasting indicator","name_ar":"مؤشر سكر صائم متوسط","description_en":"Fasting glucose in the 100–125 mg/dL interval.","description_ar":"قراءة صائم بين 100 و125 مجم/ديسيلتر.","data":{"age":46,"glucose":112.0,"glucose_type":"Fasting","height_cm":174.0,"weight_kg":79.0,"systolic_bp":132,"diastolic_bp":84,"family_history":True,"insulin":14.2}},
    "high_fasting": {"name_en":"High fasting indicator","name_ar":"مؤشر سكر صائم مرتفع","description_en":"Fasting glucose at or above 126 mg/dL.","description_ar":"قراءة صائم 126 مجم/ديسيلتر أو أكثر.","data":{"age":58,"glucose":138.0,"glucose_type":"Fasting","height_cm":161.0,"weight_kg":78.0,"systolic_bp":146,"diastolic_bp":92,"family_history":True,"insulin":19.5}},
    "low_glucose": {"name_en":"Low glucose safety notice","name_ar":"تنبيه قراءة جلوكوز منخفضة","description_en":"Shows why a value below 70 is not reassuring.","description_ar":"توضح أن قراءة أقل من 70 لا تعني نتيجة مطمئنة.","data":{"age":39,"glucose":65.0,"glucose_type":"Fasting","height_cm":170.0,"weight_kg":68.0,"systolic_bp":118,"diastolic_bp":76,"family_history":False,"insulin":None}},
    "random_glucose": {"name_en":"Random glucose","name_ar":"سكر عشوائي","description_en":"Fasting thresholds are not applied to random glucose.","description_ar":"لا تُطبق حدود سكر الصائم على القراءة العشوائية.","data":{"age":41,"glucose":164.0,"glucose_type":"Random","height_cm":172.0,"weight_kg":73.0,"systolic_bp":124,"diastolic_bp":78,"family_history":True,"insulin":None}},
    "unknown_glucose": {"name_en":"Unknown measurement type","name_ar":"نوع قياس غير معروف","description_en":"Shows the insufficient-data pathway.","description_ar":"توضح مسار عدم كفاية البيانات عند عدم معرفة نوع القياس.","data":{"age":36,"glucose":108.0,"glucose_type":"Unknown","height_cm":165.0,"weight_kg":62.0,"systolic_bp":120,"diastolic_bp":79,"family_history":False,"insulin":None}},
    "bp_attention": {"name_en":"Blood pressure attention","name_ar":"حالة تتطلب مراجعة ضغط الدم","description_en":"Displays glucose separately from a higher BP category.","description_ar":"تعرض السكر بشكل مستقل عن تصنيف ضغط الدم الأعلى.","data":{"age":52,"glucose":96.0,"glucose_type":"Fasting","height_cm":169.0,"weight_kg":76.0,"systolic_bp":184,"diastolic_bp":122,"family_history":True,"insulin":11.0}},
}


def build_patient_data(profile: dict) -> dict:
    d=profile["data"]; h=float(d["height_cm"])/100
    return {"age":int(d["age"]),"glucose":float(d["glucose"]),"glucose_type":d["glucose_type"],
            "bmi":round(float(d["weight_kg"])/(h*h),2),"systolic_bp":int(d["systolic_bp"]),
            "diastolic_bp":int(d["diastolic_bp"]),"family_history":bool(d["family_history"]),
            "insulin":None if d.get("insulin") is None else float(d["insulin"])}


def run_assessment(patient_data: dict[str, Any]) -> dict[str, Any]:
    """Run the analysis and package it together with its report."""
    result = analyze_data(patient_data)
    return {"schema_version":"1.0","engine_type":"rule_based","patient_data":dict(patient_data),
            "analysis":result,"report":build_report(patient_data,result)}


def assessment_markdown(payload: dict[str, Any]) -> str:
    return report_to_markdown(payload.get("report",{}))


st.set_page_config(
    page_title="GlycoSense | Health Assessment",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="collapsed",
)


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


def patient_data_from_state() -> dict[str, Any]:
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
    patient_data = patient_data_from_state()
    st.session_state.assessment_payload = run_assessment(patient_data)
    st.session_state.page = "Results"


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