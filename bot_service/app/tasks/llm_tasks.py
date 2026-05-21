from app.infra.celery_app import celery_app


@celery_app.task(name="app.tasks.llm_tasks.llm_request", bind=True, max_retries=3)
def llm_request(self, tg_chat_id: int, prompt: str) -> None:
    import httpx
    from app.core.config import settings

    headers = {
        "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": settings.OPENROUTER_SITE_URL,
        "X-Title": settings.OPENROUTER_APP_NAME,
    }
    payload = {
        "model": settings.OPENROUTER_MODEL,
        "messages": [{"role": "user", "content": prompt}],
    }

    try:
        with httpx.Client(timeout=60.0) as client:
            response = client.post(
                f"{settings.OPENROUTER_BASE_URL}/chat/completions",
                json=payload,
                headers=headers,
            )
        response.raise_for_status()
        llm_text = response.json()["choices"][0]["message"]["content"]
    except Exception as exc:
        llm_text = f"Ошибка при обращении к LLM: {exc}"

    telegram_url = f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/sendMessage"
    proxy = httpx.Proxy("http://127.0.0.1:10808")
    try:
        with httpx.Client(timeout=30.0, proxy=proxy) as client:
            client.post(
                telegram_url,
                json={"chat_id": tg_chat_id, "text": llm_text[:4000]},
            )
    except Exception as exc:
        print(f"Failed to send Telegram message: {exc}")
