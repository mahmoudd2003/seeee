import os
import json
import streamlit as st
from openai import OpenAI

st.set_page_config(page_title="SEO Tool", layout="centered")

st.title("SEO Content Tool")

# 🔑 إدخال API Key من الواجهة
api_key = st.text_input("ضع OpenAI API Key", type="password")

if not api_key:
    st.warning("أدخل API Key للمتابعة")
    st.stop()

client = OpenAI(api_key=api_key)

# 🧭 Tabs
tab1, tab2 = st.tabs(["توليد عنوان ومقدمة", "تحسين المقال"])

# =========================
# 🟢 TAB 1: Title Generator
# =========================
with tab1:
    keyword = st.text_input("الكلمة المفتاحية")

    SYSTEM_PROMPT_1 = """
أنت خبير SEO عربي محترف.

مهمتك:
- تحليل نتائج البحث
- فهم نية المستخدم
- توليد 5 عناوين SEO (≤ 69 حرف)
- اختيار أفضل عنوان
- كتابة مقدمة طبيعية

ممنوع:
- الحشو
- الأسلوب الآلي
- المقدمات العامة

أخرج النتيجة JSON:
{
  "search_intent": "",
  "best_title": "",
  "titles": [],
  "introduction": ""
}
"""

    if st.button("توليد"):
        if not keyword:
            st.warning("أدخل الكلمة المفتاحية")
        else:
            with st.spinner("جاري التحليل..."):
                response = client.responses.create(
                    model="gpt-5.1",
                    tools=[{"type": "web_search"}],
                    input=[
                        {"role": "system", "content": SYSTEM_PROMPT_1},
                        {"role": "user", "content": f"حلل هذه الكلمة: {keyword}"}
                    ]
                )

                result = response.output_text

                try:
                    data = json.loads(result)

                    st.subheader("نية البحث")
                    st.write(data.get("search_intent"))

                    st.subheader("أفضل عنوان")
                    st.success(data.get("best_title"))

                    st.subheader("العناوين")
                    for t in data.get("titles", []):
                        st.write(f"- {t} ({len(t)} حرف)")

                    st.subheader("المقدمة")
                    st.write(data.get("introduction"))

                except:
                    st.write(result)

# =========================
# 🟢 TAB 2: Article Fixer
# =========================
with tab2:

    article = st.text_area("ضع نص المقال هنا", height=300)

    level = st.selectbox(
        "مستوى التحسين",
        ["خفيف (تصحيح فقط)", "متوسط (تصحيح + تقليل حشو)", "قوي (تحسين ترابط)"]
    )

    SYSTEM_PROMPT_2 = f"""
أنت محرر لغوي عربي محترف.

مهمتك:
تحسين النص فقط بدون إعادة كتابته.

القواعد:
- لا تغير المعنى
- لا تضف معلومات جديدة
- لا تعيد كتابة المقال
- حافظ على أسلوب الكاتب
- لا تجعل النص يبدو مكتوب بالذكاء الاصطناعي

حسب المستوى:
{level}

قم بـ:
- تصحيح الإملاء
- تصحيح اللغة
- إزالة الحشو
- تحسين الترابط

أخرج JSON:
{{
  "intent": "",
  "improved_text": "",
  "report": []
}}
"""

    if st.button("تحسين المقال"):
        if not article.strip():
            st.warning("أدخل نص المقال")
        else:
            with st.spinner("جاري تحسين المقال..."):
                response = client.responses.create(
                    model="gpt-5.1",
                    input=[
                        {"role": "system", "content": SYSTEM_PROMPT_2},
                        {"role": "user", "content": article}
                    ]
                )

                result = response.output_text

                try:
                    data = json.loads(result)

                    st.subheader("نية المستخدم")
                    st.write(data.get("intent"))

                    st.subheader("النص بعد التحسين")
                    st.write(data.get("improved_text"))

                    st.subheader("تقرير التعديلات")
                    for item in data.get("report", []):
                        st.write(f"- {item}")

                except:
                    st.write(result)
