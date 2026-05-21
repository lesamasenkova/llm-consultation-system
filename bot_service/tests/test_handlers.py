"""
Мок-тесты для Telegram-обработчиков.
Используют fakeredis и pytest-mock, без реального Redis и Celery.
"""
from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from jose import jwt

from app.core.config import settings
from app.bot.handlers import cmd_token, handle_text, _redis_key


def make_token(sub: str = "42", expire_delta: timedelta = timedelta(hours=1)) -> str:
    now = datetime.now(timezone.utc)
    return jwt.encode(
        {"sub": sub, "role": "user", "iat": now, "exp": now + expire_delta},
        settings.JWT_SECRET,
        algorithm=settings.JWT_ALG,
    )


def make_message(text: str, user_id: int = 123, chat_id: int = 456) -> MagicMock:
    """Создаёт mock-объект Message aiogram."""
    message = MagicMock()
    message.text = text
    message.from_user = MagicMock()
    message.from_user.id = user_id
    message.chat = MagicMock()
    message.chat.id = chat_id
    message.answer = AsyncMock()
    return message


# ── Тесты команды /token ─────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_token_command_saves_to_redis(fake_redis):
    """Валидный /token должен сохранять токен в Redis."""
    token = make_token()
    message = make_message(f"/token {token}", user_id=111)

    with patch("app.bot.handlers.get_redis", return_value=AsyncMock(return_value=fake_redis)):
        # Патчим get_redis чтобы возвращал fakeredis
        import app.bot.handlers as handlers_module
        with patch.object(handlers_module, "get_redis", new=AsyncMock(return_value=fake_redis)):
            await cmd_token(message)

    saved = await fake_redis.get(_redis_key(111))
    assert saved == token
    message.answer.assert_called_once()
    assert "принят" in message.answer.call_args[0][0]


@pytest.mark.asyncio
async def test_token_command_rejects_invalid_token(fake_redis):
    """Невалидный токен должен быть отклонён."""
    message = make_message("/token this.is.garbage", user_id=222)

    import app.bot.handlers as handlers_module
    with patch.object(handlers_module, "get_redis", new=AsyncMock(return_value=fake_redis)):
        await cmd_token(message)

    saved = await fake_redis.get(_redis_key(222))
    assert saved is None
    assert "невалиден" in message.answer.call_args[0][0]


# ── Тесты обработчика обычных сообщений ────────────────────────────────────

@pytest.mark.asyncio
async def test_handle_text_without_token(fake_redis):
    """Без токена бот должен отказать и не вызывать Celery."""
    message = make_message("Расскажи о Python", user_id=333)

    import app.bot.handlers as handlers_module
    with patch.object(handlers_module, "get_redis", new=AsyncMock(return_value=fake_redis)):
        with patch.object(handlers_module.llm_request, "delay") as mock_delay:
            await handle_text(message)
            mock_delay.assert_not_called()

    assert "не авторизованы" in message.answer.call_args[0][0]


@pytest.mark.asyncio
async def test_handle_text_with_valid_token_calls_celery(fake_redis):
    """С валидным токеном бот должен вызывать llm_request.delay с правильными аргументами."""
    token = make_token(sub="99")
    user_id = 444
    chat_id = 555
    await fake_redis.set(_redis_key(user_id), token)

    message = make_message("Что такое машинное обучение?", user_id=user_id, chat_id=chat_id)

    import app.bot.handlers as handlers_module
    with patch.object(handlers_module, "get_redis", new=AsyncMock(return_value=fake_redis)):
        with patch.object(handlers_module.llm_request, "delay") as mock_delay:
            await handle_text(message)
            mock_delay.assert_called_once_with(
                tg_chat_id=chat_id,
                prompt="Что такое машинное обучение?",
            )

    assert "принят" in message.answer.call_args[0][0]
