import os

# Flask secret key for session management
SECRET_KEY = "my_secret_key_change_in_production"

# Database path
DATABASE = "keys/encrypted_keys.db"

# Master key file path (persisted so encrypted keys survive restarts)
MASTER_KEY_FILE = "keys/master.key"

def get_or_create_master_key():
    """Load the master Fernet key from disk, or create one if it doesn't exist or is invalid."""
    from cryptography.fernet import Fernet
    os.makedirs("keys", exist_ok=True)

    if os.path.exists(MASTER_KEY_FILE):
        with open(MASTER_KEY_FILE, "rb") as f:
            key = f.read().strip()
        # Validate the key before returning it
        try:
            Fernet(key)
            return key
        except Exception:
            # Key is invalid/corrupted — regenerate it
            pass

    # Generate and save a fresh valid key
    key = Fernet.generate_key()
    with open(MASTER_KEY_FILE, "wb") as f:
        f.write(key)
    return key
