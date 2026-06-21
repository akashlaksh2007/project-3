from cryptography.fernet import Fernet
from config import get_or_create_master_key

# Load or create a persistent master key — survives app restarts
MASTER_KEY = get_or_create_master_key()
cipher = Fernet(MASTER_KEY)

def encrypt_data(data: str) -> str:
    """Encrypt a plaintext string and return the encrypted string."""
    return cipher.encrypt(data.encode()).decode()

def decrypt_data(data: str) -> str:
    """Decrypt an encrypted string and return the plaintext."""
    return cipher.decrypt(data.encode()).decode()
