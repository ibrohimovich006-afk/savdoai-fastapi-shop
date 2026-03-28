import httpx

from app.core.config import settings


async def send_telegram_message(text: str):
    url = f"https://api.telegram.org/bot{settings.BOT_TOKEN}/sendMessage"
    data = {
        "chat_id": settings.CHAT_ID,
        "text": text,
    }

    async with httpx.AsyncClient() as client:
        await client.post(url, data=data)