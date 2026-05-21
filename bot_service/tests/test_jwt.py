"""
Модульные тесты для JWT-валидации в Bot Service.
"""
import pytest
from datetime import datetime, timedelta, timezone

from jose import jwt

from app.core.config import settings
from app.core.jwt import decode_and_validate


def make_token(sub: str = "42", role: str = "user", expire_delta: timedelta = timedelta(hours=1)) -> str:
    """Вспомогательная функция создания тестового токена."""
    now = datetime.now(timezone.utc)
    payload = {
        "sub": sub,
        "role": role,
        "iat": now,
        "exp": now + expire_delta,
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALG)


def test_valid_token_returns_payload():
    """Валидный токен должен успешно декодироваться и вернуть payload с sub."""
    token = make_token(sub="42", role="user")
    payload = decode_and_validate(token)
    assert payload["sub"] == "42"
    assert payload["role"] == "user"


def test_garbage_token_raises_value_error():
    """Мусорная строка должна вызывать ValueError."""
    with pytest.raises(ValueError):
        decode_and_validate("this.is.garbage.not.a.token")


def test_expired_token_raises_value_error():
    """Истёкший токен должен вызывать ValueError."""
    token = make_token(expire_delta=timedelta(seconds=-1))
    with pytest.raises(ValueError, match="expired"):
        decode_and_validate(token)


def test_wrong_secret_raises_value_error():
    """Токен, подписанный другим секретом, должен вызывать ValueError."""
    payload = {"sub": "1", "exp": datetime.now(timezone.utc) + timedelta(hours=1)}
    token = jwt.encode(payload, "wrong_secret", algorithm=settings.JWT_ALG)
    with pytest.raises(ValueError):
        decode_and_validate(token)
