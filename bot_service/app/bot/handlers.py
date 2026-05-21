from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from app.core.jwt import decode_and_validate
from app.infra.redis import get_redis
from app.tasks.llm_tasks import llm_request

router = Router()


def _redis_key(tg_user_id: int) -> str:
    return f"token:{tg_user_id}"


@router.message(Command("start"))
async def cmd_start(message: Message):
    await message.answer(
        "👋 Привет! Я LLM-бот.\n\n"
        "Чтобы получить доступ, сначала зарегистрируйтесь в Auth Service "
        "(Swagger: http://localhost:8000/docs), получите JWT-токен и отправьте его мне командой:\n\n"
        "<code>/token ваш_jwt_токен</code>",
        parse_mode="HTML",
    )


@router.message(Command("token"))
async def cmd_token(message: Message):
    """Принимает JWT-токен и сохраняет его в Redis, привязав к Telegram user_id."""
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        await message.answer("❌ Использование: /token <ваш_jwt_токен>")
        return

    token = parts[1].strip()

    # Валидируем токен перед сохранением
    try:
        decode_and_validate(token)
    except ValueError as e:
        await message.answer(f"❌ Токен невалиден: {e}\nПолучите новый токен в Auth Service.")
        return

    redis = await get_redis()
    await redis.set(_redis_key(message.from_user.id), token)
    await message.answer("✅ Токен принят и сохранён. Теперь вы можете задавать вопросы!")


@router.message()
async def handle_text(message: Message):
    """Обрабатывает текстовые сообщения: валидирует JWT и отправляет задачу в Celery."""
    redis = await get_redis()
    token = await redis.get(_redis_key(message.from_user.id))

    if not token:
        await message.answer(
            "🔒 Вы не авторизованы.\n"
            "Получите JWT в Auth Service и отправьте его командой /token <jwt>"
        )
        return

    # Валидируем токен (мог истечь)
    try:
        decode_and_validate(token)
    except ValueError as e:
        await redis.delete(_redis_key(message.from_user.id))
        await message.answer(
            f"❌ Ваш токен недействителен: {e}\n"
            "Получите новый токен и авторизуйтесь снова через /token"
        )
        return

    # Публикуем задачу в RabbitMQ через Celery
    llm_request.delay(tg_chat_id=message.chat.id, prompt=message.text)
    await message.answer("⏳ Запрос принят, обрабатываю...")
