import hashlib
from functools import wraps
from flask import session, redirect, url_for, flash
from database.db import connect_db

def hash_password(password: str) -> str:
    """Hash a password using SHA-256."""
    return hashlib.sha256(password.encode()).hexdigest()

def login(username: str, password: str) -> bool:
    """Validate credentials against the database. Returns True if valid."""
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("SELECT password FROM users WHERE username=?", (username,))
    row = cur.fetchone()
    conn.close()
    if not row:
        return False
    return row[0] == hash_password(password)

def signup(username: str, password: str) -> tuple:
    """
    Register a new user.
    Returns (True, None) on success.
    Returns (False, error_message) on failure.
    """
    if not username or not password:
        return False, "Username and password are required."
    if len(username) < 3:
        return False, "Username must be at least 3 characters."
    if len(password) < 6:
        return False, "Password must be at least 6 characters."

    conn = connect_db()
    cur = conn.cursor()
    cur.execute("SELECT id FROM users WHERE username=?", (username,))
    if cur.fetchone():
        conn.close()
        return False, "Username already exists. Please choose another."

    cur.execute("INSERT INTO users(username, password) VALUES(?, ?)",
                (username, hash_password(password)))
    conn.commit()
    conn.close()
    return True, None

def login_required(f):
    """Decorator to protect routes — redirects to login if not authenticated."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get("logged_in"):
            flash("Please log in to access this page.", "warning")
            return redirect(url_for("login_route"))
        return f(*args, **kwargs)
    return decorated_function
