import sqlite3

def init_db():
    conn = sqlite3.connect('lms_database.db')
    cursor = conn.cursor()

    # 1. Employees Table (Login కోసం)
    cursor.execute('''CREATE TABLE IF NOT EXISTS employees (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        department TEXT
    )''')

    # 2. Courses Table (Admin upload చేసే కోర్సులు)
    cursor.execute('''CREATE TABLE IF NOT EXISTS courses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        description TEXT,
        video_url TEXT,
        category TEXT
    )''')

    conn.commit()
    conn.close()
    print("LMS Database Ready!")

if __name__ == "__main__":
    init_db()