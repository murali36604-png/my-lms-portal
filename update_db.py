import sqlite3

# డేటాబేస్ కి కనెక్ట్ అవ్వండి
conn = sqlite3.connect('database.db')
cursor = conn.cursor()

# certificate_file కాలమ్ ని యాడ్ చేయండి
try:
    cursor.execute("ALTER TABLE users ADD COLUMN certificate_file TEXT")
    print("✅ Success: 'certificate_file' column added to users table!")
except sqlite3.OperationalError:
    print("⚠️ Warning: 'certificate_file' column already exists.")

conn.commit()
conn.close()