import sqlite3

conn = sqlite3.connect('lms_database.db')
cursor = conn.cursor()

# ఎంప్లాయిని యాడ్ చేస్తున్నాం
cursor.execute("INSERT OR IGNORE INTO employees (name, email, password, department) VALUES ('Murali', 'murali@test.com', '1234', 'Development')")

# కోర్సును యాడ్ చేస్తున్నాం
cursor.execute("INSERT OR IGNORE INTO courses (title, description, category) VALUES ('Python Basics', 'Learn Python from scratch.', 'Programming')")

conn.commit()
conn.close()
print("Test Data Added!")