import json
import re
import streamlit as st
from openai import OpenAI

st.set_page_config(
    page_title="SEO OpenAI Tool",
    page_icon="🔎",
    layout="centered"
)

st.title("🔎 SEO Title & Introduction Generator")
st.caption("أدخل الكلمة المفتاحية ومفتاح OpenAI، وسيقوم النظام بتحليل نتائج البحث وتوليد عناوين ومقدمة.")

with st.sidebar:
    st.header("الإعدادات")
    api_key = st.text_input("OpenAI API Key", type="password", help="لن يتم حفظ المفتاح داخل المشروع.")
    model = st.selectbox(
        "اختر الموديل",
        ["gpt-5.1", "gpt-5-mini", "gpt-4.1"],
        index=0
    )
    max_title_chars = st.number_input("الحد الأقصى لحروف العنوان", min_value=40, max_value=90, value=69)

keyword = st.text_input("الكلمة المفتاحية", placeholder="مثال: تفسير أكل الحلويات في المنام للمتزوجة")

SYSTEM_PROMPT = """
أنت خبير SEO عربي محترف ومحرر محتوى يعرف كيف يحلل نتائج البحث وينتج عناوين ومقدمات طبيعية.

مهمتك عند استلام كلمة مفتاحية:
1- استخدم البحث على الويب لفهم نتائج Google/الويب المتاحة حول الكلمة المفتاحية.
2- حلل نية المستخدم بدقة.
3- حلل أنماط عناوين المنافسين دون نسخها.
4- استخرج فجوة أو فرصة محتوى يمكن استغلالها.
5- ولّد 5 عناوين SEO مختلفة لا تتجاوز الحد المطلوب من الأحرف.
6- اختر أفضل عنوان بناءً على قوة الكلمة المفتاحية، وضوح النية، قابلية النقر، والتميز عن المنافسين.
7- اكتب مقدمة عربية طبيعية ومباشرة تلبي نية المستخدم.

قواعد مهمة:
- لا تستخدم مقدمات عامة مثل: في عالم الأحلام، في عصرنا الحالي، لا شك أن.
- لا تنسخ عناوين المنافسين.
- لا تستخدم مبالغة أو وعود مضللة.
- يجب أن تكون المقدمة طبيعية وبأسلوب بشري.
- يجب أن يكون كل عنوان أقل من أو يساوي الحد المطلوب من الأحرف.
- أخرج JSON فقط بدون Markdown وبدون شرح خارجي.

صيغة الإخراج المطلوبة:
{
  "search_intent": "",
  "competitor_patterns": [""],
  "content_gap": "",
  "best_title": "",
  "titles": ["", "", "", "", ""],
  "introduction": ""
}
"""


def extract_json(text: str) -> dict:
    """يحاول استخراج JSON حتى لو رجع النموذج نصًا زائدًا."""
    text = text.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if not match:
            raise
        return json.loads(match.group(0))


def generate_seo(api_key: str, keyword: str, model: str, max_title_chars: int) -> dict:
    client = OpenAI(api_key=api_key)

    user_prompt = f"""
حلل نتائج البحث المتاحة للكلمة المفتاحية التالية:
{keyword}

المطلوب:
- تحليل نية البحث.
- تحليل أنماط المنافسين.
- استخراج فرصة محتوى.
- توليد 5 عناوين SEO لا تتجاوز {max_title_chars} حرفًا.
- اختيار أفضل عنوان.
- كتابة مقدمة عربية طبيعية ومباشرة.
"""

    response = client.responses.create(
        model=model,
        tools=[{"type": "web_search"}],
        input=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt}
        ]
    )

    return extract_json(response.output_text)


if st.button("توليد النتيجة", type="primary"):
    if not api_key.strip():
        st.error("ضع مفتاح OpenAI أولاً من القائمة الجانبية.")
    elif not keyword.strip():
        st.error("اكتب الكلمة المفتاحية أولاً.")
    else:
        with st.spinner("جاري تحليل النتائج وتوليد العناوين والمقدمة..."):
            try:
                data = generate_seo(api_key, keyword, model, int(max_title_chars))

                st.subheader("نية البحث")
                st.write(data.get("search_intent", ""))

                st.subheader("أنماط المنافسين")
                patterns = data.get("competitor_patterns", [])
                if patterns:
                    for item in patterns:
                        st.write(f"- {item}")
                else:
                    st.write("لم يتم استخراج أنماط واضحة.")

                st.subheader("فجوة / فرصة المحتوى")
                st.write(data.get("content_gap", ""))

                st.subheader("أفضل عنوان")
                best_title = data.get("best_title", "")
                st.success(f"{best_title} — {len(best_title)} حرف")

                st.subheader("5 عناوين مقترحة")
                titles = data.get("titles", [])
                for i, title in enumerate(titles, start=1):
                    length = len(title)
                    status = "✅" if length <= max_title_chars else "⚠️"
                    st.write(f"{i}. {title} — {length} حرف {status}")

                st.subheader("المقدمة")
                st.write(data.get("introduction", ""))

                st.download_button(
                    "تحميل النتيجة JSON",
                    data=json.dumps(data, ensure_ascii=False, indent=2),
                    file_name="seo_result.json",
                    mime="application/json"
                )

            except Exception as e:
                st.error("حدث خطأ أثناء التشغيل.")
                st.code(str(e))
