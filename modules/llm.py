import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if api_key:
    genai.configure(api_key=api_key)


def generate_response(prompt):
    model = genai.GenerativeModel("gemini-2.5-flash")
    response = model.generate_content(prompt)
    return response.text


def tutor_answer(question, context):
    prompt = f"""
You are QuestLearn AI, a helpful educational tutor.

Use the study material context below to answer the student's doubt.

Context:
{context}

Student Question:
{question}

Give the answer in this format:
1. Simple explanation
2. Step-by-step explanation
3. Example
4. Key exam point
"""

    return generate_response(prompt)