import fitz
import google.generativeai as genai
from django.conf import settings

genai.configure(api_key=settings.GEMINI_API_KEY)

def extract_text_from_pdf(pdf_path):
    text=""
    doc = fitz.open(pdf_path)
    for page in doc:
        text += page.get_text()
    return text

def screen_resume(resume_text, job_title, job_description):
    model = genai.GenerativeModel("gemini-1.5-flash")

    prompt = f"""
You are an expert HR assistant and resume screener.

You will be given a job description and a candidate's resume.
Your job is to evaluate how well the resume matches the job.

Job Title: {job_title}

Job Description:
{job_description}

Resume:
{resume_text}

Please respond in this exact format:
SCORE: <a number between 0 and 100>
FEEDBACK: <2 to 4 sentences explaining the score>
"""
    
    response = model.generate_content(prompt)
    return response.text