from jose import ExpiredSignatureError, JWTError, jwt

from app.core.config import settings


def decode_and_validate(token: str) -> dict:
    """
    Проверяет подпись JWT и срок действия.
    Возвращает payload или выбрасывает ValueError.
    """
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALG])
    except ExpiredSignatureError:
        raise ValueError("Token has expired")
    except JWTError:
        raise ValueError("Invalid token")

    if "sub" not in payload:
        raise ValueError("Token missing 'sub' field")

    return payload
