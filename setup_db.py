import sqlite3

def setup():
    # కొత్త డేటాబేస్ ఫైల్ క్రియేట్ అవుతుంది
    conn = sqlite3.connect('lms_database.db')
    cursor = conn.cursor()
    
    # 1. Users టేబుల్ క్రియేట్ చేయడం
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            emp_id TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            password TEXT NOT NULL
        )
    ''')
    
    # 2. Courses టేబుల్ క్రియేట్ చేయడం (వీడియో లింక్ కాలమ్ తో సహా)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            category TEXT,
            video_url TEXT
        )
    ''')
    
    # ఒక టెస్ట్ యూజర్ ని యాడ్ చేయడం
    cursor.execute("INSERT INTO users (emp_id, name, password) VALUES (?, ?, ?)", 
                   ('123', 'Murali', '123'))
    
    conn.commit()
    conn.close()
    print("Database Freshly Created with Users and Courses tables!")

if __name__ == "__main__":
    setup()