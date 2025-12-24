import os
from cryptography.fernet import Fernet


def get_fernet():
    key = os.getenv("FERNET_KEY")
    if not key:
        # generate ephemeral key for development if not provided
        key = Fernet.generate_key().decode()
    if isinstance(key, str):
        key = key.encode()
    return Fernet(key)


def encrypt(value: str) -> str:
    f = get_fernet()
    return f.encrypt(value.encode()).decode()


def decrypt(token: str) -> str:
    f = get_fernet()
    return f.decrypt(token.encode()).decode()
