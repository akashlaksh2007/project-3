import secrets

def generate_key() -> str:
    """Generate a cryptographically secure random 32-byte hex key."""
    return secrets.token_hex(32)
