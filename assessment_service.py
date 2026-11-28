"""Stable application-service boundary; a future ML provider can implement this contract."""
from __future__ import annotations
from typing import Any, Protocol
from analysis import analyze_data
from report import build_report, report_to_markdown

class AnalysisProvider(Protocol):
    name: str
    def analyze(self, patient_data: dict[str, Any]) -> dict[str, Any]: ...

class RuleBasedProvider:
    name = "rule_based"
    def analyze(self, patient_data: dict[str, Any]) -> dict[str, Any]:
        return analyze_data(patient_data)

def run_assessment(patient_data: dict[str, Any], provider: AnalysisProvider | None = None) -> dict[str, Any]:
    active = provider or RuleBasedProvider()
    result = active.analyze(patient_data)
    return {"schema_version":"1.0","engine_type":active.name,"patient_data":dict(patient_data),
            "analysis":result,"report":build_report(patient_data,result)}

def assessment_markdown(payload: dict[str, Any]) -> str:
    return report_to_markdown(payload.get("report",{}))
