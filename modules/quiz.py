import json
import re
from modules.llm import generate_response


def extract_json(text):
    match = re.search(r"\[.*\]", text, re.DOTALL)
    if match:
        return match.group(0)
    return text


def generate_quiz(context, subject, topic, difficulty="Easy", num_questions=5):
    prompt = f"""
Generate {num_questions} multiple-choice questions.

Subject: {subject}
Topic: {topic}
Difficulty: {difficulty}

Use this study material:
{context}

Return ONLY valid JSON in this format:

[
  {{
    "question": "Question text",
    "options": ["A", "B", "C", "D"],
    "answer": "correct option text",
    "explanation": "short explanation"
  }}
]
"""

    response = generate_response(prompt)

    try:
        json_text = extract_json(response)
        return json.loads(json_text)
    except Exception:
        return [
            {
                "question": "Quiz generation failed. Try again.",
                "options": ["Retry", "Upload PDF", "Check API", "Change topic"],
                "answer": "Retry",
                "explanation": response
            }
        ]


def evaluate_quiz(quiz, user_answers):
    score = 0
    feedback = []

    for i, q in enumerate(quiz):
        selected = user_answers.get(i)
        correct = q["answer"]

        if selected == correct:
            score += 1
            status = "Correct"
        else:
            status = "Wrong"

        feedback.append({
            "question": q["question"],
            "selected": selected,
            "correct": correct,
            "status": status,
            "explanation": q["explanation"]
        })

    return score, feedback