"""Synthetic demo profiles for GlycoSense. No real patient information."""
from __future__ import annotations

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
