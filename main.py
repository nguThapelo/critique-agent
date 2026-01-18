import streamlit as st
import PyPDF2
import io
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="Critiquer", layout="centered")
st.title("Critiquer")
st.markdown("Upload your document and get tailored feedback")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
uploaded_file = st.file_uploader("Upload a PDF", type=["pdf"])
job_role = st.text_input("Enter the job role")
analyze = st.button("Analyze Doc")

def extract_text_from_pdf(pdf_file):
    pdf_reader = PyPDF2.PdfReader(pdf_file)
    text = ""
    for page in pdf_reader.pages:
        text += page.extract_text() + "\n"
    return text

def extract_text_from_file(uploaded_file):
    if uploaded_file.type == "application/pdf":
        return extract_text_from_pdf(io.BytesIO(uploaded_file.read()))
    return uploaded_file.read().decode("utf-8")

if analyze and uploaded_file:
    try:
        file_content = extract_text_from_file(uploaded_file)
        if not file_content.strip():
            st.error("File is empty")
            st.stop()

        prompt = f"""Analyze this resume for {job_role or 'this job role'}:
{file_content}

Provide:
1. Content improvements
2. Better phrasing suggestions
3. Skills optimization
4. Job-specific recommendations"""

        client = OpenAI(api_key=OPENAI_API_KEY)
        response = client.chat.completions.create(  # ✅ FIXED
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are an expert resume reviewer"},
                {"role": "user", "content": prompt},
            ],
            temperature=0.7,
            max_tokens=1000
        )
        
        st.markdown("### 📋 Analysis Results")
        st.markdown(response.choices[0].message.content)
    except Exception as e:
        st.error(f"Error: {str(e)}")
