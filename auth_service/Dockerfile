FROM python:3.11-slim

WORKDIR /app

# Устанавливаем uv
RUN pip install uv

# Копируем зависимости
COPY pyproject.toml .

# Устанавливаем зависимости через uv
RUN uv pip install --system -r pyproject.toml 2>/dev/null || \
    pip install fastapi uvicorn[standard] sqlalchemy aiosqlite \
    "pydantic[email]" pydantic-settings "python-jose[cryptography]" \
    "passlib[bcrypt]" python-multipart greenlet "bcrypt==4.3.0" \
    pytest pytest-asyncio httpx respx

COPY . .

EXPOSE 8000
