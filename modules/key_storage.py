from database.db import connect_db

def save_key(name: str, encrypted_key: str) -> None:
    """Save a new encrypted key with Active status."""
    conn = connect_db()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO keys_table(key_name, encrypted_key, status) VALUES(?, ?, ?)",
        (name, encrypted_key, "Active")
    )
    conn.commit()
    conn.close()

def get_keys() -> list:
    """Retrieve all keys from the database."""
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM keys_table ORDER BY created_at DESC")
    data = cur.fetchall()
    conn.close()
    return data

def get_key_by_id(key_id: int):
    """Retrieve a single key by ID."""
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM keys_table WHERE id=?", (key_id,))
    data = cur.fetchone()
    conn.close()
    return data
