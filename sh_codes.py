import secrets
import string

ALPHABET = string.digits + string.ascii_letters

def make_code(length=6):
    return "".join(secrets.choice(ALPHABET) for _ in range(length))