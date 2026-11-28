"""Central Arabic/English copy used by the two-page application."""
TEXT = {
"en":{
"app_subtitle":"DIABETES INDICATOR ANALYSIS","step_input":"01 / INPUT","step_result":"02 / RESULTS","input_page":"Patient input","result_page":"Analysis results","language":"Language",
"hero_title":"Understand the indicators. See the reasoning.","hero_subtitle":"A transparent educational review of selected health measurements — without hidden scores or probability claims.",
"demo_title":"Start with a sample case","demo_desc":"Load a synthetic profile instantly, or enter values manually.","choose_demo":"Choose a demo case","load_demo":"Load sample into form","demo_loaded":"Sample loaded. Review the values, then run the analysis.",
"manual_title":"Enter measurements","manual_desc":"BMI is calculated automatically from height and weight.","age":"Age (years)","glucose":"Glucose (mg/dL)","glucose_type":"Measurement type","fasting":"Fasting","random":"Random","unknown":"Unknown",
"height":"Height (cm)","weight":"Weight (kg)","systolic":"Systolic BP (mmHg)","diastolic":"Diastolic BP (mmHg)","family":"Parent or sibling with type 2 diabetes?","yes":"Yes","no":"No","insulin_toggle":"Add optional insulin value","insulin":"Insulin (µIU/mL)",
"bmi_preview":"CALCULATED BMI","required_note":"Designed for adults aged 20+. Technical input limits are not medical thresholds.","analyze":"Analyze this case","clear":"Clear form",
"result_empty":"No analysis yet","result_empty_desc":"Complete the input page or load a sample, then run analysis to see its result here.","go_input":"Go to patient input","result_title":"Your analysis","synthetic":"SYNTHETIC DEMO CASE","manual":"MANUAL ENTRY",
"glucose_result":"FASTING GLUCOSE INDICATOR","low":"LOW INDICATOR LEVEL","moderate":"MODERATE INDICATOR LEVEL","high":"HIGH INDICATOR LEVEL","insufficient":"INSUFFICIENT DATA",
"low_desc":"No elevated fasting-glucose indicator was detected by this project's thresholds. This does not rule out diabetes.","moderate_desc":"The fasting glucose value is in the 100–125 mg/dL interval. Clinical interpretation requires context.","high_desc":"The fasting glucose value is at or above 126 mg/dL and requires clinical confirmation. This application does not diagnose.",
"other_indicators":"Other indicators","bmi":"Body mass index","blood_pressure":"Blood pressure","family_history":"Family history","recommendations":"Recommended next steps","rules":"Why this result appeared","triggered":"Triggered rules","warnings":"Important notices","charts":"Visual analysis","report":"Export report","download_json":"Download JSON","download_md":"Download Markdown",
"disclaimer":"Educational use only. Not a medical device and not a diagnosis. A single reading cannot confirm or exclude diabetes. Discuss health concerns with a qualified healthcare professional.",
"glucose_not_fasting":"Fasting thresholds were not applied because the measurement type is not confirmed as fasting.","validation":"Please review these input issues:","normal_bp":"Normal range","family_yes":"Reported","family_no":"Not reported","rule":"Rule","explanation":"Explanation","source":"Source","priority":"Priority","data_saved":"The selected case and its exact input values produced this result."
},
"ar":{
"app_subtitle":"تحليل مؤشرات السكري","step_input":"01 / إدخال البيانات","step_result":"02 / النتائج","input_page":"إدخال البيانات","result_page":"نتائج التحليل","language":"اللغة",
"hero_title":"افهم المؤشرات. واعرف سبب النتيجة.","hero_subtitle":"مراجعة تعليمية واضحة للقياسات الصحية، دون درجات مخفية أو ادعاءات باحتمالية الإصابة.",
"demo_title":"ابدأ بحالة تجريبية","demo_desc":"حمّل ملف حالة افتراضية تلقائيًا، أو أدخل القيم يدويًا.","choose_demo":"اختر حالة تجريبية","load_demo":"تحميل الحالة في النموذج","demo_loaded":"تم تحميل الحالة. راجع القيم ثم شغّل التحليل.",
"manual_title":"إدخال القياسات","manual_desc":"يتم حساب مؤشر كتلة الجسم تلقائيًا من الطول والوزن.","age":"العمر (سنة)","glucose":"الجلوكوز (مجم/ديسيلتر)","glucose_type":"نوع القياس","fasting":"صائم","random":"عشوائي","unknown":"غير معروف",
"height":"الطول (سم)","weight":"الوزن (كجم)","systolic":"الضغط الانقباضي (mmHg)","diastolic":"الضغط الانبساطي (mmHg)","family":"وجود تاريخ سكري من النوع الثاني لدى أحد الوالدين أو الأشقاء؟","yes":"نعم","no":"لا","insulin_toggle":"إضافة قيمة الأنسولين (اختياري)","insulin":"الأنسولين (µIU/mL)",
"bmi_preview":"مؤشر كتلة الجسم المحسوب","required_note":"المشروع مخصص للبالغين من عمر 20 سنة. حدود الإدخال التقنية ليست حدودًا طبية.","analyze":"تحليل الحالة","clear":"مسح البيانات",
"result_empty":"لا توجد نتيجة حتى الآن","result_empty_desc":"أكمل صفحة الإدخال أو حمّل حالة تجريبية ثم شغّل التحليل لعرض النتيجة هنا.","go_input":"الانتقال لإدخال البيانات","result_title":"نتيجة التحليل","synthetic":"حالة تجريبية افتراضية","manual":"إدخال يدوي",
"glucose_result":"مؤشر سكر الدم الصائم","low":"مستوى المؤشر منخفض","moderate":"مستوى المؤشر متوسط","high":"مستوى المؤشر مرتفع","insufficient":"بيانات غير كافية",
"low_desc":"لم تظهر قراءة سكر صائم مرتفعة وفق حدود المشروع. هذه النتيجة لا تستبعد الإصابة بالسكري.","moderate_desc":"تقع قراءة سكر الصائم ضمن نطاق 100–125 مجم/ديسيلتر. التفسير الطبي يحتاج إلى سياق.","high_desc":"تبلغ قراءة سكر الصائم 126 مجم/ديسيلتر أو أكثر، وتحتاج إلى تأكيد طبي. التطبيق لا يقدم تشخيصًا.",
"other_indicators":"مؤشرات أخرى","bmi":"مؤشر كتلة الجسم","blood_pressure":"ضغط الدم","family_history":"التاريخ العائلي","recommendations":"الخطوات المقترحة","rules":"لماذا ظهرت هذه النتيجة؟","triggered":"القواعد المفعّلة","warnings":"تنبيهات مهمة","charts":"التحليل المرئي","report":"تصدير التقرير","download_json":"تنزيل JSON","download_md":"تنزيل Markdown",
"disclaimer":"للاستخدام التعليمي فقط. ليس جهازًا طبيًا ولا يقدم تشخيصًا. لا تكفي قراءة واحدة لتأكيد السكري أو استبعاده. ناقش المخاوف الصحية مع مختص رعاية صحية مؤهل.",
"glucose_not_fasting":"لم تُطبق حدود سكر الصائم لأن نوع القياس غير مؤكد أنه صائم.","validation":"يرجى مراجعة مشكلات الإدخال التالية:","normal_bp":"ضمن النطاق الطبيعي","family_yes":"موجود","family_no":"غير مُبلغ عنه","rule":"القاعدة","explanation":"التفسير","source":"المصدر","priority":"الأولوية","data_saved":"تم استخدام الحالة المختارة وقيمها الفعلية في إنتاج هذه النتيجة."
}}


RULES_AR = {
"G001":"سكر صائم أقل من 100","G002":"سكر صائم من 100 إلى أقل من 126","G003":"سكر صائم 126 أو أكثر",
"B001":"فئة مؤشر كتلة الجسم: نقص الوزن","B002":"فئة مؤشر كتلة الجسم: وزن صحي","B003":"فئة مؤشر كتلة الجسم: زيادة الوزن",
"B004":"السمنة من الدرجة الأولى","B005":"السمنة من الدرجة الثانية","B006":"السمنة من الدرجة الثالثة",
"BP001":"ضغط الدم ضمن النطاق الطبيعي","BP002":"ضغط الدم مرتفع","BP003":"نطاق ارتفاع ضغط الدم - المرحلة الأولى",
"BP004":"نطاق ارتفاع ضغط الدم - المرحلة الثانية","BP005":"نطاق شديد لارتفاع ضغط الدم",
"F001":"وجود تاريخ عائلي لدى أحد الوالدين أو الأشقاء","F002":"لم يتم الإبلاغ عن تاريخ عائلي لدى الوالدين أو الأشقاء",
"A001":"العمر 45 سنة أو أكثر","A002":"العمر أقل من 45 سنة",
"I001":"تم إدخال قيمة الأنسولين","I002":"لم يتم إدخال قيمة الأنسولين",
"C001":"تعطيل حدود الصائم عند اختيار قياس عشوائي","C002":"تعطيل حدود الصائم عند عدم معرفة نوع القياس",
"C003":"العمر أقل من نطاق المشروع","C004":"إيقاف التحليل عند وجود بيانات غير صالحة أو ناقصة",
"C005":"غياب الأنسولين لا يمنع التحليل","C006":"اعتماد تصنيف ضغط الدم الأعلى بين الرقمين",
"C007":"مؤشر كتلة الجسم مستقل عن تصنيف الجلوكوز",
}
REC_AR = {
"Maintain healthy routines":"حافظ على العادات الصحية المتوازنة",
"Discuss the result with a healthcare professional":"ناقش النتيجة مع مختص رعاية صحية",
"Arrange clinical evaluation":"رتّب مراجعة طبية لتقييم النتيجة",
"Blood pressure needs prompt attention":"ضغط الدم يحتاج إلى اهتمام طبي سريع",
"Review the blood pressure reading":"ناقش قراءة ضغط الدم",
"Keep monitoring blood pressure":"استمر في متابعة ضغط الدم",
"Interpret BMI in context":"فسّر مؤشر كتلة الجسم ضمن السياق الصحي",
"A fasting comparison is unavailable":"لا تتوفر مقارنة باستخدام حدود سكر الصائم",
"Review the low glucose reading":"راجع قراءة الجلوكوز المنخفضة",
"Correct the input data":"صحح بيانات الإدخال",
}

REC_MESSAGE_AR = {
"Maintain healthy routines":"استمر في اتباع عادات يومية متوازنة، وناقش الفحوصات الدورية المناسبة مع مختص.",
"Discuss the result with a healthcare professional":"ناقش النتيجة مع مختص رعاية صحية، واسأله عما إذا كانت إعادة الاختبار أو إجراء اختبار A1C مناسبًا.",
"Arrange clinical evaluation":"تحتاج هذه القراءة إلى تقييم سريري وتأكيد بالاختبارات المناسبة. لا تبدأ دواءً أو تغيّر علاجًا بناءً على تقرير التطبيق.",
"Blood pressure needs prompt attention":"اطلب إرشادًا طبيًا سريعًا. إذا ظهرت أعراض مقلقة، اطلب المساعدة الطبية الطارئة.",
"Review the blood pressure reading":"القياس الواحد لا يشخّص ارتفاع ضغط الدم. ناقش إعادة القياس وتفسير النتائج مع مختص.",
"Keep monitoring blood pressure":"استخدم طريقة قياس صحيحة، وناقش القراءات المرتفعة المتكررة مع مختص رعاية صحية.",
"Interpret BMI in context":"مؤشر كتلة الجسم أداة فحص ولا يصف الصحة بمفرده. يجب تفسيره في ضوء العمر والتاريخ الصحي والقياسات الأخرى.",
"A fasting comparison is unavailable":"لم تُستخدم حدود سكر الصائم لهذه القراءة. اسأل مختصًا عن الاختبار وتوقيت القياس المناسبين.",
"Review the low glucose reading":"القيمة الأقل من 70 مجم/ديسيلتر لا ينبغي اعتبارها نتيجة مطمئنة. اطلب مشورة طبية مؤهلة، خصوصًا عند وجود أعراض.",
"Correct the input data":"صحح أخطاء الإدخال ثم أعد تشغيل التحليل.",
}
