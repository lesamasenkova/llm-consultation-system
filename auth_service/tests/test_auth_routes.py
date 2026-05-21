"""
Интеграционные тесты для Auth Service endpoint-ов.
Используют in-memory SQLite и httpx ASGITransport.
"""
import pytest

USER_EMAIL = "ivanov@email.com"
USER_PASSWORD = "testpassword123"


async def register_user(client, email=USER_EMAIL, password=USER_PASSWORD):
    return await client.post(
        "/auth/register",
        json={"email": email, "password": password},
    )


async def login_user(client, email=USER_EMAIL, password=USER_PASSWORD):
    return await client.post(
        "/auth/login",
        data={"username": email, "password": password},
    )


# ── Позитивные сценарии ──────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_register_success(client):
    """Регистрация нового пользователя должна возвращать 201 и данные пользователя."""
    resp = await register_user(client)
    assert resp.status_code == 201
    data = resp.json()
    assert data["email"] == USER_EMAIL
    assert data["role"] == "user"
    assert "id" in data
    assert "password_hash" not in data


@pytest.mark.asyncio
async def test_login_returns_token(client):
    """После регистрации логин должен возвращать JWT-токен."""
    await register_user(client)
    resp = await login_user(client)
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_me_returns_profile(client):
    """GET /auth/me с валидным токеном должен вернуть профиль пользователя."""
    await register_user(client)
    login_resp = await login_user(client)
    token = login_resp.json()["access_token"]

    resp = await client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["email"] == USER_EMAIL


@pytest.mark.asyncio
async def test_health(client):
    """Health endpoint должен отвечать 200."""
    resp = await client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


# ── Негативные сценарии ──────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_register_duplicate_email_returns_409(client):
    """Повторная регистрация с тем же email должна возвращать 409."""
    await register_user(client)
    resp = await register_user(client)
    assert resp.status_code == 409


@pytest.mark.asyncio
async def test_login_wrong_password_returns_401(client):
    """Логин с неверным паролем должен возвращать 401."""
    await register_user(client)
    resp = await client.post(
        "/auth/login",
        data={"username": USER_EMAIL, "password": "wrongpassword"},
    )
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_me_without_token_returns_401(client):
    """Запрос к /auth/me без токена должен возвращать 401."""
    resp = await client.get("/auth/me")
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_me_with_invalid_token_returns_401(client):
    """Запрос к /auth/me с мусорным токеном должен возвращать 401."""
    resp = await client.get(
        "/auth/me",
        headers={"Authorization": "Bearer this.is.not.a.token"},
    )
    assert resp.status_code == 401
