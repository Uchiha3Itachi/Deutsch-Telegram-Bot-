
import sqlite3

def init_db():
    conn = sqlite3.connect("german_learning.db")
    cursor = conn.cursor()

    # Users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            telegram_id INTEGER UNIQUE NOT NULL,
            level TEXT DEFAULT 'Beginner',
            language TEXT DEFAULT 'English',
            current_lesson_id INTEGER DEFAULT 0,
            current_quiz_id INTEGER DEFAULT 0,
            progress TEXT DEFAULT '{}'
        )
    """)

    # Vocabulary table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS vocabulary (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            level TEXT NOT NULL,
            category TEXT NOT NULL,
            german_word TEXT NOT NULL,
            english_meaning TEXT NOT NULL,
            arabic_meaning TEXT,
            example_sentence TEXT,
            pronunciation_tip TEXT
        )
    """)

    # Lessons table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS lessons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            level TEXT NOT NULL,
            category TEXT NOT NULL,
            title_english TEXT NOT NULL,
            title_arabic TEXT,
            content_english TEXT NOT NULL,
            content_arabic TEXT
        )
    """)

    # Quizzes table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS quizzes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            level TEXT NOT NULL,
            category TEXT NOT NULL,
            question_english TEXT NOT NULL,
            question_arabic TEXT,
            options_english TEXT NOT NULL, -- JSON string of options
            options_arabic TEXT,
            correct_answer_english TEXT NOT NULL,
            correct_answer_arabic TEXT
        )
    """)

    conn.commit()
    conn.close()

if __name__ == '__main__':
    init_db()
