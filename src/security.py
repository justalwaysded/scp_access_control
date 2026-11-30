import hashlib
import hmac
import os
from os import environ

PBKDF2_ITERATIONS = 100_000

def verify_pin(stored_password: str, provided_pin: str) -> bool:
    try:
        salt, stored_hash = stored_password.split('$')
    except ValueError:
        return False

    new_hash = hashlib.pbkdf2_hmac(
        'sha256',
        provided_pin.encode('utf-8'),
        salt.encode('utf-8'),
        PBKDF2_ITERATIONS
    ).hex()

    # Compare hashes using a function designed to be resistant to timing analysis.
    return hmac.compare_digest(stored_hash, new_hash)

def gen_salt_hash(pin: str) -> str:
    salt = os.urandom(16).hex()

    hash_obj = hashlib.pbkdf2_hmac('sha256', pin.encode(), salt.encode(), PBKDF2_ITERATIONS)
    return f"{salt}${hash_obj.hex()}"

def get_card_key() -> bytes:
    key_hex = os.environ.get("CARD_HMAC_KEY")

    if key_hex is None:
        raise RuntimeError("CARD_HMAC_KEY is not configured")

    if len(key_hex) != 64:
        raise RuntimeError("CARD_HMAC_KEY must contain 64 hexadecimal characters")

    try:
        return bytes.fromhex(key_hex)
    except ValueError:
        raise RuntimeError("CARD_HMAC_KEY must contain hexadecimal characters.")

def sign_card_payload(payload: str) -> str:
    key = get_card_key()

    digest = hmac.new(
        key,
        payload.encode("utf-8"),
        hashlib.sha256,
    ).digest()

    return digest[:8].hex().upper()

def verify_card_payload(payload: str, provided_signature: str) -> bool:
    key = get_card_key()

    digest = hmac.new(
        key,
        payload.encode("utf-8"),
        hashlib.sha256
    ).digest()

    calculated_signature = digest[:8].hex().upper()

    return hmac.compare_digest(calculated_signature, provided_signature.upper())