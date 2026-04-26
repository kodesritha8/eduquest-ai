import os
import streamlit as st
import pandas as pd

from modules.database import (
    init_db,
    create_or_get_user,
    get_user_by_name,
    update_user_xp,
    save_quiz_result,
    get_badges,
    get_leaderboard,
    get_user_results,
    add_weak_topic,
    get_weak_topics
)

from modules.gamification import get_level, calculate_xp, assign_badges
from modules.rag import add_pdf_to_chroma, retrieve_context
from modules.llm import tutor_answer
from modules.quiz import generate_quiz, evaluate_quiz

# Initialize DB
init_db()

# SESSION
if "user" not in st.session_state:
    st.session_state.user = None
if "quiz" not in st.session_state:
    st.session_state.quiz = None

# NAVIGATION
menu = st.sidebar.radio(
    "Navigation",
    ["Home", "Teacher Upload", "Student Login"]
)

# HOME
if menu == "Home":
    st.title("EduQuest AI")
    st.write("Gamified AI Learning Platform")

# TEACHER UPLOAD
elif menu == "Teacher Upload":
    st.title("Teacher Upload")

    subject = st.text_input("Subject")
    uploaded_file = st.file_uploader("Upload PDF", type=["pdf"])

    if st.button("Upload"):
        if uploaded_file and subject:
            path = os.path.join("data", "uploaded_pdfs", uploaded_file.name)

            with open(path, "wb") as f:
                f.write(uploaded_file.getbuffer())

            chunks = add_pdf_to_chroma(path, subject)
            st.write("Stored chunks:", chunks)
        else:
            st.write("Enter subject and upload file")

# STUDENT LOGIN
elif menu == "Student Login":
    st.title("Student Login")

    name = st.text_input("Enter Name")

    if st.button("Login"):
        if name.strip():
            user = create_or_get_user(name)
            st.session_state.user = {
                "id": user[0],
                "name": user[1],
                "xp": user[2],
                "level": user[3]
            }

    if st.session_state.user:
        user = get_user_by_name(st.session_state.user["name"])

        st.subheader("Player Info")
        st.write("Name:", user[1])
        st.write("XP:", user[2])
        st.write("Level:", user[3])

        student_menu = st.radio(
            "Select Mode",
            [
                "AI Mentor",
                "Quiz Battle",
                "Boss Battle",
                "Badges, XP & Levels",
                "Leaderboard",
                "Progress Dashboard"
            ]
        )

        # AI MENTOR
        if student_menu == "AI Mentor":
            st.header("AI Mentor")

            subject = st.text_input("Subject")
            question = st.text_area("Ask your doubt")

            if st.button("Get Answer"):
                if subject and question:
                    context = retrieve_context(question, subject)
                    answer = tutor_answer(question, context)
                    st.write(answer)
                else:
                    st.write("Enter subject and question")

        # QUIZ
        elif student_menu == "Quiz Battle":
            st.header("Quiz Battle")

            subject = st.text_input("Subject")
            topic = st.text_input("Topic")
            difficulty = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"])

            if st.button("Generate Quiz"):
                if subject and topic:
                    context = retrieve_context(topic, subject)
                    st.session_state.quiz = generate_quiz(context, subject, topic)
                else:
                    st.write("Enter subject and topic")

            if st.session_state.quiz:
                answers = {}

                for i, q in enumerate(st.session_state.quiz):
                    answers[i] = st.radio(q["question"], q["options"], key=i)

                if st.button("Submit Quiz"):
                    score, feedback = evaluate_quiz(st.session_state.quiz, answers)
                    total = len(st.session_state.quiz)

                    xp = calculate_xp(score, total)
                    user = get_user_by_name(st.session_state.user["name"])

                    new_xp = user[2] + xp
                    level = get_level(new_xp)

                    update_user_xp(user[0], new_xp, level)

                    st.write("Score:", score, "/", total)
                    st.write("XP Earned:", xp)

        # BOSS
        elif student_menu == "Boss Battle":
            st.header("Boss Battle")
            st.write("Hard level quiz mode")

        # FIXED BADGES OUTPUT
        elif student_menu == "Badges, XP & Levels":
            st.header("Badges, XP & Levels")

            user = get_user_by_name(st.session_state.user["name"])
            badges = get_badges(user[0])

            st.write("Total XP:", user[2])
            st.write("Current Level:", user[3])

            st.subheader("Badges Earned")

            if badges:
                for badge in badges:
                    # Handles tuple or string safely
                    if isinstance(badge, tuple):
                        st.write("-", badge[0])
                    else:
                        st.write("-", badge)
            else:
                st.write("No badges yet")

        # LEADERBOARD
        elif student_menu == "Leaderboard":
            st.header("Leaderboard")

            data = get_leaderboard()
            df = pd.DataFrame(data, columns=["Name", "XP", "Level"])
            st.dataframe(df)

        # PROGRESS
        elif student_menu == "Progress Dashboard":
            st.header("Progress Dashboard")

            results = get_user_results(user[0])

            if results:
                df = pd.DataFrame(results)
                st.dataframe(df)
            else:
                st.write("No data available")