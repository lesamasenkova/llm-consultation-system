"""
Интеграционные тесты для OpenRouter-клиента.
Используют respx для мока HTTP без реального интернета.
"""
import pytest
import respx
from httpx import Response

from app.services.openrouter_client import call_openrouter


MOCK_RESPONSE = {
    "choices": [
        {"message": {"content": "Python — отличный язык программирования!"}}
    ]
}


@pytest.mark.asyncio
async def test_call_openrouter_returns_text():
    """Клиент должен корректно парсить ответ OpenRouter и вернуть текст."""
    with respx.mock:
        respx.post("https://openrouter.ai/api/v1/chat/completions").mock(
            return_value=Response(200, json=MOCK_RESPONSE)
        )
        result = await call_openrouter("Что такое Python?")

    assert result == "Python — отличный язык программирования!"


@pytest.mark.asyncio
async def test_call_openrouter_raises_on_error():
    """При не-200 ответе клиент должен выбросить RuntimeError."""
    with respx.mock:
        respx.post("https://openrouter.ai/api/v1/chat/completions").mock(
            return_value=Response(429, json={"error": "rate limit"})
        )
        with pytest.raises(RuntimeError, match="429"):
            await call_openrouter("test")


@pytest.mark.asyncio
async def test_call_openrouter_makes_http_request():
    """Клиент должен реально сделать POST-запрос к OpenRouter."""
    with respx.mock as mock:
        route = mock.post("https://openrouter.ai/api/v1/chat/completions").mock(
            return_value=Response(200, json=MOCK_RESPONSE)
        )
        await call_openrouter("Привет!")
        assert route.called
