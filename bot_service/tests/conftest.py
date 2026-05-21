import pytest
import fakeredis.aioredis as fakeredis


@pytest.fixture
def fake_redis():
    """Создаёт fakeredis-сервер для тестов."""
    return fakeredis.FakeRedis(decode_responses=True)
