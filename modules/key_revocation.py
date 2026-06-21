from database.db import connect_db

def revoke_key(key_id: int) -> bool:
    """Set a key's status to Revoked. Returns True if a row was updated."""
    conn = connect_db()
    cur = conn.cursor()
    cur.execute(
        "UPDATE keys_table SET status='Revoked' WHERE id=? AND status != 'Revoked'",
        (key_id,)
    )
    affected = cur.rowcount
    conn.commit()
    conn.close()
    return affected > 0
