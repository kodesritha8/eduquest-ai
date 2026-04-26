import sqlite3
from datetime import datetime

DB_PATH = "database/learning.db"


def get_connection():
    return sqlite3.connect(DB_PATH, check_same_thread=False)


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE,
        xp INTEGER DEFAULT 0,
        level TEXT DEFAULT 'Beginner'
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS quiz_results (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        subject TEXT,
        topic TEXT,
        score INTEGER,
        total INTEGER,
        xp_earned INTEGER,
        date TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS badges (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        badge_name TEXT,
        date TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS weak_topics (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        topic TEXT,
        mistakes INTEGER DEFAULT 1
    )
    """)

    conn.commit()
    conn.close()


def create_or_get_user(name):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users WHERE name=?", (name,))
    user = cursor.fetchone()

    if user is None:
        cursor.execute("INSERT INTO users (name) VALUES (?)", (name,))
        conn.commit()

    cursor.execute("SELECT * FROM users WHERE name=?", (name,))
    user = cursor.fetchone()
    conn.close()
    return user


def get_user_by_name(name):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE name=?", (name,))
    user = cursor.fetchone()
    conn.close()
    return user


def update_user_xp(user_id, xp, level):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET xp=?, level=? WHERE id=?", (xp, level, user_id))
    conn.commit()
    conn.close()


def save_quiz_result(user_id, subject, topic, score, total, xp_earned):
    conn = get_connection()
    cursor = conn.cursor()
    date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute("""
    INSERT INTO quiz_results 
    (user_id, subject, topic, score, total, xp_earned, date)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (user_id, subject, topic, score, total, xp_earned, date))

    conn.commit()
    conn.close()


def add_badge(user_id, badge_name):
    conn = get_connection()
    cursor = conn.cursor()
    date = datetime.now().strftime("%Y-%m-%d")

    cursor.execute(
        "SELECT * FROM badges WHERE user_id=? AND badge_name=?",
        (user_id, badge_name)
    )

    if cursor.fetchone() is None:
        cursor.execute(
            "INSERT INTO badges (user_id, badge_name, date) VALUES (?, ?, ?)",
            (user_id, badge_name, date)
        )

    conn.commit()
    conn.close()


def get_badges(user_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT badge_name, date FROM badges WHERE user_id=?", (user_id,))
    badges = cursor.fetchall()
    conn.close()
    return badges


def add_weak_topic(user_id, topic):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM weak_topics WHERE user_id=? AND topic=?",
        (user_id, topic)
    )

    if cursor.fetchone():
        cursor.execute(
            "UPDATE weak_topics SET mistakes = mistakes + 1 WHERE user_id=? AND topic=?",
            (user_id, topic)
        )
    else:
        cursor.execute(
            "INSERT INTO weak_topics (user_id, topic, mistakes) VALUES (?, ?, ?)",
            (user_id, topic, 1)
        )

    conn.commit()
    conn.close()


def get_weak_topics(user_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT topic, mistakes FROM weak_topics WHERE user_id=? ORDER BY mistakes DESC",
        (user_id,)
    )
    data = cursor.fetchall()
    conn.close()
    return data


def get_leaderboard():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT name, xp, level FROM users ORDER BY xp DESC")
    data = cursor.fetchall()
    conn.close()
    return data


def get_user_results(user_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT subject, topic, score, total, xp_earned, date 
    FROM quiz_results 
    WHERE user_id=? 
    ORDER BY date DESC
    """, (user_id,))
    data = cursor.fetchall()
    conn.close()
    return data