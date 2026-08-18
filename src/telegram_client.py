from typing import Any

import httpx


class TelegramClient:
    """Клиент для работы с Telegram Bot API."""

    def __init__(self, token: str) -> None:
        self.base_url = f"https://api.telegram.org/bot{token}"
        self.http_client = httpx.AsyncClient(timeout=30.0)

    async def close(self) -> None:
        """Закрывает HTTP-клиент."""
        await self.http_client.aclose()

    async def _request(
        self,
        method: str,
        params: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Выполняет запрос к Telegram Bot API."""
        url = f"{self.base_url}/{method}"

        response = await self.http_client.get(
            url,
            params=params,
        )
        response.raise_for_status()

        data = response.json()

        if not data.get("ok"):
            description = data.get(
                "description",
                "Неизвестная ошибка Telegram API.",
            )
            raise RuntimeError(
                f"Ошибка Telegram API: {description}"
            )

        return data

    async def send_message(
        self,
        chat_id: str,
        text: str,
    ) -> dict[str, Any]:
        """Отправляет текстовое сообщение в чат."""
        return await self._request(
            "sendMessage",
            params={
                "chat_id": chat_id,
                "text": text,
            },
        )

    async def get_chat_info(
        self,
        chat_id: str,
    ) -> dict[str, Any]:
        """Возвращает информацию о чате."""
        return await self._request(
            "getChat",
            params={
                "chat_id": chat_id,
            },
        )

    async def get_recent_messages(
        self,
        chat_id: str,
        limit: int = 10,
    ) -> list[dict[str, Any]]:
        """
        Возвращает последние сообщения из указанного чата.

        Telegram Bot API не предоставляет отдельный метод для чтения
        истории чата. Поэтому здесь используется getUpdates.
        """
        limit = min(max(limit, 1), 100)

        data = await self._request(
            "getUpdates",
            params={
                # Negative offset asks Telegram for updates from the end of
                # the queue, so we inspect the newest available updates.
                "offset": -100,
                "limit": 100,
                "allowed_updates": '["message"]',
            },
        )

        updates = data.get("result", [])
        messages = []

        for update in updates:
            message = update.get("message")

            if message is None:
                continue

            message_chat = message.get("chat", {})
            message_chat_id = str(message_chat.get("id"))

            if message_chat_id != str(chat_id):
                continue

            messages.append(message)

        return messages[-limit:]
