import sqlite3

DB_NAME = 'database.db'

def init_database():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    print("Creating tables in database...")
    
    # 1. USERS TABLE
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL,
            department TEXT NOT NULL
        )
    ''')
    
    # 2. COURSES TABLE
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            department TEXT NOT NULL,
            description TEXT,
            video_file TEXT,
            pdf_file TEXT,
            quiz_url TEXT
        )
    ''')
    
    # 3. REPORTS (AUDIT LOGS) TABLE
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            department TEXT NOT NULL,
            action TEXT NOT NULL,
            timestamp TEXT NOT NULL
        )
    ''')
    
    # 🟢 నువ్వు లాగిన్ అవ్వడానికి ఒక డెమో ADMIN అకౌంట్ ని క్రియేట్ చేస్తున్నాం
    try:
        cursor.execute('''
            INSERT INTO users (username, password, role, department) 
            VALUES (?, ?, ?, ?)
        ''', ('admin', 'admin123', 'Admin', 'ALL DEPT'))
        print("Default admin account created! (User: admin , Pass: admin123)")
    except sqlite3.IntegrityError:
        # అడ్మిన్ ఆల్రెడీ ఉంటే స్కిప్ చేస్తుంది
        pass
        
    conn.commit()
    conn.close()
    print("Database initialization completed successfully!")

if __name__ == '__main__':
    init_database()