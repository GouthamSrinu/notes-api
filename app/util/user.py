import bcrypt, jwt

from datetime import datetime, timedelta, timezone

from app.core.config import get_settings

def hash_password(plain_password: str) -> str:
    hashed = bcrypt.hashpw(plain_password.encode("utf-8"),bcrypt.gensalt())
    return hashed.decode("utf-8")

def verify_password(plain_password:str, hashed_password:str) -> bool:
    return bcrypt.checkpw(plain_password.encode("utf-8"),hashed_password.encode("utf-8"))

settings = get_settings()

ALGORITHM = "HS256"


def create_access_token(subject: str) -> str:
    expire =  datetime.now(timezone.utc)+timedelta(minutes=settings.access_token_expire_minutes)
    payload = {"sub": subject, "exp": expire}
    return jwt.encode(payload, settings.secret_key, algorithm=ALGORITHM)

def decode_access_token(token: str) -> dict:
    return jwt.decode(token, settings.secret_key, algorithms=[ALGORITHM])
