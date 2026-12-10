"""Authentication helpers. Passwords are PBKDF2-SHA256 hashed in the database."""
from database import authenticate

def login(username, password):
    if not username.strip() or not password:
        return None
    return authenticate(username, password)
