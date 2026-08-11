import os
from datetime import datetime, timedelta, timezone

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, InvalidHash
from dotenv import load_dotenv

load_dotenv()  # reads the .env file so os.getenv() below can find JWT_SECRET

# --- Password hashing: Argon2id with OWASP-recommended parameters ---
# memory_cost is in KiB: 65536 KiB = 64MB, matching the training brief exactly.
ph = PasswordHasher(memory_cost=65536, time_cost=3, parallelism=1)


def hash_password(password: str) -> str:
    """Turn a plain-text password into an irreversible Argon2id hash."""
    return ph.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    """Check a plain-text password against a stored hash. Never decrypts anything."""
    try:
        return ph.verify(hashed_password, password)
    except (VerifyMismatchError, InvalidHash):
        return False


# --- JWT creation & verification ---
JWT_SECRET = os.getenv("JWT_SECRET")
if not JWT_SECRET:
    raise RuntimeError(
        "JWT_SECRET is not set. Create a .env file (see .env.example) with a JWT_SECRET value."
    )

JWT_ALGORITHM = "HS256"
JWT_EXPIRE_MINUTES = int(os.getenv("JWT_EXPIRE_MINUTES", "60"))


def create_access_token(data: dict) -> str:
    """Builds a signed JWT — the 'VIP wristband' — containing the given claims."""
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=JWT_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, JWT_SECRET, algorithm=JWT_ALGORITHM)


def decode_access_token(token: str) -> dict:
    """Verifies the JWT's signature and expiry. Raises jwt exceptions if invalid."""
    return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
