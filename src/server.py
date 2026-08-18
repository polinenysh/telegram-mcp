from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from mcp.server import MCPServer
from mcp.server.mcpserver import Context

from config import get_telegram_bot_token
from telegram_client import TelegramClient


@asynccontextmanager
async def lifespan(server: MCPServer) -> AsyncIterator[TelegramClient]:
    """Создаёт HTTP-клиент при запуске сервера и корректно закрывает его."""
    client = TelegramClient(token=get_telegram_bot_token())
    try:
        yield client
    finally:
        await client.close()


mcp = MCPServer(
    name="telegram-mcp",
    description="MCP-сервер для работы с Telegram через Telegram Bot API.",
    lifespan=lifespan,
)


@mcp.tool()
async def send_message(
    chat_id: str,
    text: str,
    ctx: Context[TelegramClient],
) -> str:
    """Отправить текстовое сообщение в указанный Telegram-чат."""
    result = await ctx.request_context.lifespan_context.send_message(
        chat_id=chat_id,
        text=text,
    )

    message = result["result"]
    message_id = message["message_id"]

    return (
        f"Сообщение успешно отправлено в чат {chat_id}. "
        f"ID сообщения: {message_id}."
    )


@mcp.tool()
async def get_recent_messages(
    chat_id: str,
    ctx: Context[TelegramClient],
    limit: int = 10,
) -> str:
    """Получить последние доступные текстовые сообщения из Telegram-чата."""
    messages = await ctx.request_context.lifespan_context.get_recent_messages(
        chat_id=chat_id,
        limit=limit,
    )

    if not messages:
        return f"В доступных обновлениях нет сообщений из чата {chat_id}."

    formatted_messages = []

    for message in messages:
        text = message.get("text")
        if text is None:
            text = "[сообщение без текстового содержимого]"

        sender = message.get("from", {})
        first_name = sender.get("first_name", "Unknown")
        username = sender.get("username")
        sender_name = f"{first_name} (@{username})" if username else first_name

        formatted_messages.append(f"{sender_name}: {text}")

    return "\n".join(formatted_messages)


@mcp.tool()
async def get_chat_info(
    chat_id: str,
    ctx: Context[TelegramClient],
) -> str:
    """Получить информацию об указанном Telegram-чате."""
    result = await ctx.request_context.lifespan_context.get_chat_info(
        chat_id=chat_id,
    )

    chat = result["result"]

    lines = [
        f"Chat ID: {chat.get('id')}",
        f"Тип: {chat.get('type')}",
    ]

    title = chat.get("title")
    username = chat.get("username")
    first_name = chat.get("first_name")
    last_name = chat.get("last_name")

    if title:
        lines.append(f"Название: {title}")
    if username:
        lines.append(f"Username: @{username}")
    if first_name:
        lines.append(f"Имя: {first_name}")
    if last_name:
        lines.append(f"Фамилия: {last_name}")

    return "\n".join(lines)


if __name__ == "__main__":
    mcp.run()
