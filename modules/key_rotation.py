from modules.key_generator import generate_key
from modules.encryption import encrypt_data
from modules.key_storage import save_key, get_key_by_id
from modules.key_revocation import revoke_key

def rotate_key(key_id: int) -> bool:
    """
    Rotate a key by:
    1. Revoking the old key.
    2. Generating a new key with the same name.
    Returns True on success, False if original key not found.
    """
    old_key = get_key_by_id(key_id)
    if not old_key:
        return False

    key_name = old_key[1]  # key_name column

    # Revoke the old key
    revoke_key(key_id)

    # Generate and store a new key
    new_key = generate_key()
    encrypted_new_key = encrypt_data(new_key)
    save_key(key_name, encrypted_new_key)

    return True
