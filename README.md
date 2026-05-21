# Двухсервисная система LLM-консультаций

## Архитектура

Система состоит из двух независимых сервисов. Auth Service (FastAPI) выдаёт JWT-токены и управляет пользователями. Bot Service содержит Telegram-бота, Celery-воркера, RabbitMQ как брокер и Redis как хранилище состояний.

### Компоненты

| Сервис | Роль |
|--------|------|
| **Auth Service** | Регистрация, логин, выпуск JWT. Единственное место создания токенов. |
| **Bot Service** | Telegram-бот. Принимает JWT, валидирует его, отправляет задачи в очередь. |
| **Celery Worker** | Забирает задачи из RabbitMQ, вызывает LLM, отправляет ответ пользователю. |
| **RabbitMQ** | Брокер задач Celery. |
| **Redis** | Backend результатов Celery + хранилище JWT → Telegram user_id. |

## Демонстрация работы

### 1. Регистрация пользователя
![Регистрация](screenshots/01_register.png)

### 2. Логин и получение токена
![Логин](screenshots/02_login.png)

### 3. Получение профиля /auth/me
![Профиль](screenshots/03_me.png)

### 4. Отправка токена боту
![Токен в Telegram](screenshots/04_telegram_token.png)

### 5. Ответ LLM через бота
![Ответ бота](screenshots/05_telegram_answer.png)

### 6. RabbitMQ — активные очереди
![RabbitMQ](screenshots/06_rabbitmq.png)

### 7. Тесты Auth Service
![Тесты Auth](screenshots/07_tests_auth.png)

### 8. Тесты Bot Service
![Тесты Bot](screenshots/08_tests_bot.png)

## Пользовательский сценарий

1. Пользователь регистрируется в Auth Service через Swagger (http://localhost:8000/docs)
2. Выполняет логин через POST /auth/login, получает JWT-токен
3. Отправляет токен боту командой /token jwt
4. Бот сохраняет токен в Redis, привязав к Telegram user_id
5. При любом текстовом сообщении бот валидирует JWT, публикует задачу в RabbitMQ
6. Celery worker обрабатывает задачу, вызывает OpenRouter LLM, отправляет ответ

## Запуск

### Настройка

Укажи токены в bot_service/.env:
- TELEGRAM_BOT_TOKEN=ваш_токен
- OPENROUTER_API_KEY=ваш_ключ

### Шаг 1 — Запуск инфраструктуры (Redis + RabbitMQ)
sudo docker start redis rabbitmq

### Шаг 2 — Запуск Auth Service (отдельный терминал)
cd auth_service
source .venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

### Шаг 3 — Запуск Celery Worker (отдельный терминал)
cd bot_service
source .venv/bin/activate
unset ALL_PROXY all_proxy no_proxy NO_PROXY
HTTPS_PROXY=http://127.0.0.1:10808 HTTP_PROXY=http://127.0.0.1:10808 celery -A app.infra.celery_app worker --loglevel=info -I app.tasks.llm_tasks

### Шаг 4 — Запуск бота (отдельный терминал)
cd bot_service
source .venv/bin/activate
unset ALL_PROXY all_proxy no_proxy NO_PROXY
python -m app.main

## Тестирование

Auth Service:
cd auth_service && source .venv/bin/activate && pytest tests/ -v

Bot Service:
cd bot_service && source .venv/bin/activate && unset ALL_PROXY all_proxy && pytest tests/ -v

## Структура проекта

project/
├── auth_service/
│   ├── app/
│   │   ├── core/         # config, security, exceptions
│   │   ├── db/           # base, session, models
│   │   ├── schemas/      # pydantic schemas
│   │   ├── repositories/ # доступ к БД
│   │   ├── usecases/     # бизнес-логика
│   │   ├── api/          # routes, deps, router
│   │   └── main.py
│   └── tests/
├── bot_service/
│   ├── app/
│   │   ├── core/         # config, jwt validation
│   │   ├── infra/        # redis, celery
│   │   ├── tasks/        # celery tasks
│   │   ├── services/     # openrouter client
│   │   ├── bot/          # handlers, dispatcher
│   │   └── main.py
│   └── tests/
├── screenshots/          # скриншоты работы системы
└── docker-compose.yml

## Email при регистрации

masenkova@email.com
