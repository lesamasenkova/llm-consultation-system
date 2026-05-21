"""
Модульные тесты для функций безопасности (без БД, без FastAPI).
"""
import pytest
from jose import jwt

from app.core.config import settings
from app.core.security import create_access_token, decode_token, hash_password, verify_password


def test_hash_password_is_not_plain():
    """Хеш не должен совпадать с исходным паролем."""
    password = "supersecret"
    hashed = hash_password(password)
    assert hashed != password


def test_verify_password_correct():
    """Правильный пароль должен проходить проверку."""
    password = "mysecret"
    hashed = hash_password(password)
    assert verify_password(password, hashed) is True


def test_verify_password_wrong():
    """Неправильный пароль не должен проходить проверку."""
    hashed = hash_password("correct_password")
    assert verify_password("wrong_password", hashed) is False


def test_create_access_token_contains_fields():
    """Токен должен содержать sub, role, iat, exp."""
    token = create_access_token(sub="42", role="user")
    payload = decode_token(token)

    assert payload["sub"] == "42"
    assert payload["role"] == "user"
    assert "iat" in payload
    assert "exp" in payload


def test_decode_token_invalid_raises():
    """Мусорная строка должна вызывать ошибку при декодировании."""
    from jose import JWTError
    with pytest.raises(JWTError):
        decode_token("this.is.garbage")


def test_create_token_algorithm():
    """Токен должен быть подписан правильным алгоритмом."""
    token = create_access_token(sub="1", role="admin")
    header = jwt.get_unverified_header(token)
    assert header["alg"] == settings.JWT_ALG
