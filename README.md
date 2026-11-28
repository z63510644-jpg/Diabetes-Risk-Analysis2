# GlycoSense — Diabetes Indicator Analysis

A bilingual (English / Arabic) educational Streamlit application for transparent, rule-based review of selected adult health measurements.

> **Important:** GlycoSense is an educational software project. It is not a medical device, does not diagnose diabetes, and does not calculate disease probability. A single reading cannot confirm or exclude a diagnosis.

## Product experience

- Exactly two primary pages: **Patient Input** and **Analysis Results**.
- English / Arabic language switch in the top header.
- Responsive layout designed for desktop and tablet, with mobile-friendly stacking.
- Seven synthetic demonstration profiles covering:
  - fasting glucose below 100 mg/dL;
  - fasting glucose from 100 to below 126 mg/dL;
  - fasting glucose at or above 126 mg/dL;
  - low glucose safety notice;
  - random glucose (fasting thresholds disabled);
  - unknown measurement type;
  - a separate blood-pressure safety scenario.
- Loading a demo profile fills the same input form used for manual entry. The analysis result is generated from that exact profile.
- BMI is calculated from height and weight.
- Optional insulin field.
- Explainable rule activation, separate indicators, safety notices, recommendations, charts, and JSON / Markdown exports.

## Architecture

The UI does not call the rule engine directly. It uses an application service boundary:

```text
app.py
  ├── translations.py
  ├── demo_cases.py
  └── assessment_service.py
        ├── AnalysisProvider (interface / protocol)
        ├── RuleBasedProvider (current provider)
        ├── analysis.py
        ├── validation.py
        └── report.py
```

This provider boundary is an intentional extension point for a future machine-learning model. A future provider can implement the same `AnalysisProvider` contract and return the stable assessment structure, without rebuilding the two-page UI. The current project remains fully rule-based: **no ML model, probability, weighted score, or training data is included**.

### Main files

| File | Responsibility |
|---|---|
| `app.py` | Two-page responsive Streamlit UI |
| `assessment_service.py` | Stable service contract between UI and analysis provider |
| `analysis.py` | Explainable 27-rule analysis engine |
| `validation.py` | Input validation and technical guardrails |
| `rules.py` | Rule metadata |
| `report.py` | Structured report and Markdown generation |
| `charts.py` | Matplotlib visualizations |
| `demo_cases.py` | Synthetic demonstration profiles |
| `translations.py` | Central English / Arabic UI copy |
| `test_cases.py` | Original rule-engine tests |
| `test_quality.py` | Integration and regression tests |
| `.streamlit/config.toml` | Light theme and server configuration |

## Run locally

Python 3.10 or newer is recommended.

```bash
python -m venv .venv
```

Activate the environment:

**Windows**
```bash
.venv\Scripts\activate
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

Install dependencies and run:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL printed by Streamlit (normally `http://localhost:8501`).

## Run tests

```bash
python -m unittest discover -v
```

The tests use synthetic inputs. Passing software tests verifies expected software behavior only; it does not validate clinical accuracy or establish medical safety.

## Current analysis behavior

- The final glucose indicator is based only on fasting glucose.
- Random and unknown glucose measurements do not receive fasting-threshold classification.
- BMI and blood pressure are reported independently.
- Age and family history are contextual indicators.
- Insulin is optional and display-only.
- The project scope is adults aged 20 years and older.
- The 27 rules remain explainable and auditable.

### Fasting glucose bands used by this project

- Below 100 mg/dL: Low Indicator Level.
- 100 to below 126 mg/dL: Moderate Indicator Level.
- 126 mg/dL or above: High Indicator Level.

These are project interpretation bands based on the sources documented in the analysis engine. A value at a laboratory diagnostic threshold still requires appropriate clinical confirmation; the app does not diagnose.

## Deployment notes

For Streamlit Community Cloud:

1. Push the complete project folder to GitHub.
2. In Streamlit Community Cloud, create an app from the repository.
3. Select `app.py` as the main file.
4. Deploy using `requirements.txt`.

The app listens on Streamlit's default port 8501. Do not disable CORS or XSRF protection for a public deployment.

## Future machine-learning readiness

Before adding ML, the next engineering phase should define:
- a documented feature schema and data dictionary;
- provenance, consent, privacy, retention, and access controls for any real data;
- a clinically reviewed target label and cohort definition;
- train / validation / test separation and leakage checks;
- external validation and subgroup performance analysis;
- calibration and uncertainty reporting where appropriate;
- model versioning, monitoring, and rollback;
- a clinician-reviewed workflow and explicit non-diagnostic user messaging.

Synthetic demo cases are UI fixtures only. They must never be treated as training data or evidence of model performance.

## Sources

See the source references and clinical-threshold notes in `analysis.py` and the project documentation history. Medical thresholds should be reviewed against the current authoritative guideline versions before any clinical or public-health use.


## Clinical and technical references

The original project reference list is retained here for traceability. Verify current editions before using these thresholds outside an educational demonstration.

1. American Diabetes Association, *Standards of Care in Diabetes—2026, Section 2*: https://diabetesjournals.org/care/article/49/Supplement_1/S27/163926/2-Diagnosis-and-Classification-of-Diabetes
2. CDC, *Adult BMI Categories*: https://www.cdc.gov/bmi/adult-calculator/bmi-categories.html
3. American Heart Association / American College of Cardiology, *2025 High Blood Pressure Guideline*: https://professional.heart.org/en/science-news/2025-high-blood-pressure-guideline/top-things-to-know
4. CDC, *Diabetes Risk Factors*: https://www.cdc.gov/diabetes/risk-factors/
5. MedlinePlus, *Insulin in Blood Test*: https://medlineplus.gov/lab-tests/insulin-in-blood/
6. ADA, *Standards of Care in Diabetes—2026, Section 6*: https://doi.org/10.2337/dc26-s006
7. Streamlit, *Command-line interface*: https://docs.streamlit.io/develop/api-reference/cli
8. Streamlit, *Configuration options*: https://docs.streamlit.io/develop/concepts/configuration/options
