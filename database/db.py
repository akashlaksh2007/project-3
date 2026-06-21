import sqlite3
import os
from config import DATABASE

def connect_db():
    os.makedirs("keys", exist_ok=True)
    return sqlite3.connect(DATABASE)

def create_table():
    conn = connect_db()
    cur = conn.cursor()

    # Keys table
    cur.execute('''CREATE TABLE IF NOT EXISTS keys_table(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        key_name TEXT NOT NULL,
        encrypted_key TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'Active',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')

    # Users table
    cur.execute('''CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL UNIQUE,
        password TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')

    # Insert default admin if not exists
    cur.execute("SELECT * FROM users WHERE username='admin'")
    if not cur.fetchone():
        import hashlib
        hashed = hashlib.sha256("admin123".encode()).hexdigest()
        cur.execute("INSERT INTO users(username, password) VALUES(?, ?)", ("admin", hashed))

    conn.commit()
    conn.close()
