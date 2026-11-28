"""Regression and integration tests for the upgraded GlycoSense application."""
import unittest
from assessment_service import run_assessment, assessment_markdown
from demo_cases import DEMO_CASES, build_patient_data
from analysis import analyze_data
from report import build_report

class ApplicationQualityTests(unittest.TestCase):
    def test_all_demo_profiles_are_valid_and_have_consistent_bmi(self):
        for key, profile in DEMO_CASES.items():
            with self.subTest(profile=key):
                patient = build_patient_data(profile)
                result = analyze_data(patient)
                self.assertTrue(result["valid"])
                h = profile["data"]["height_cm"] / 100
                expected_bmi = round(profile["data"]["weight_kg"] / (h*h), 2)
                self.assertEqual(patient["bmi"], expected_bmi)

    def test_demo_cases_cover_three_fasting_levels_and_nonfasting(self):
        outcomes = {
            key: analyze_data(build_patient_data(profile))["classification_label"]
            for key, profile in DEMO_CASES.items()
        }
        self.assertEqual(outcomes["normal_fasting"], "Low Indicator Level")
        self.assertEqual(outcomes["moderate_fasting"], "Moderate Indicator Level")
        self.assertEqual(outcomes["high_fasting"], "High Indicator Level")
        self.assertEqual(outcomes["random_glucose"], "Insufficient Data")
        self.assertEqual(outcomes["unknown_glucose"], "Insufficient Data")

    def test_demo_payload_keeps_exact_patient_data_and_result(self):
        for key, profile in DEMO_CASES.items():
            patient = build_patient_data(profile)
            payload = run_assessment(patient)
            self.assertEqual(payload["patient_data"], patient)
            fresh_result = analyze_data(patient)
            self.assertEqual(payload["analysis"]["classification_label"], fresh_result["classification_label"])
            self.assertEqual(
                [r["rule_id"] for r in payload["analysis"]["triggered_rules"]],
                [r["rule_id"] for r in fresh_result["triggered_rules"]],
            )
            self.assertEqual(payload["engine_type"], "rule_based")
            self.assertEqual(payload["schema_version"], "1.0")

    def test_recommendations_are_structured_not_python_dict_strings(self):
        patient = build_patient_data(DEMO_CASES["moderate_fasting"])
        payload = run_assessment(patient)
        recommendations = payload["report"]["recommendations"]
        self.assertTrue(recommendations)
        for item in recommendations:
            self.assertIn("title", item)
            self.assertIn("message", item)
            self.assertNotIn("{'", item["message"])

    def test_exports_contain_assessment_and_disclaimer(self):
        patient = build_patient_data(DEMO_CASES["high_fasting"])
        payload = run_assessment(patient)
        markdown = assessment_markdown(payload)
        self.assertIn("GlycoSense", markdown)
        self.assertIn("High Indicator Level", markdown)
        self.assertIn("does not diagnose", markdown)

    def test_invalid_data_blocks_analysis_without_exception(self):
        payload = run_assessment({"age": 40, "glucose": 90})
        self.assertFalse(payload["analysis"]["valid"])
        self.assertEqual(payload["report"]["status"], "blocked")

if __name__ == "__main__":
    unittest.main(verbosity=2)
