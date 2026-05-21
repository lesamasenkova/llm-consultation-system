from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """Хешируем пароль через bcrypt."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Проверяем пароль против сохранённого хеша."""
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(sub: str, role: str) -> str:
    """Создаём JWT-токен с полями sub, role, iat, exp."""
    now = datetime.now(timezone.utc)
    expire = now + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {
        "sub": sub,
        "role": role,
        "iat": now,
        "exp": expire,
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALG)


def decode_token(token: str) -> dict:
    """Декодируем и валидируем JWT. Выбрасываем JWTError при проблемах."""
    return jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALG])
