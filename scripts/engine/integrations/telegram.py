"""Telegram Bot API notifier with bounded message splitting and explicit result states."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any
import requests


@dataclass(frozen=True, slots=True)
class TelegramSendResult:
    status: str
    sent_parts: int = 0
    total_parts: int = 0
    error_code: str | None = None


def split_message(message: str, limit: int = 3900) -> list[str]:
    if not isinstance(message, str) or not message.strip():
        return []
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 100:
        raise ValueError("Telegram mesaj sınırı en az 100 karakter olmalıdır.")
    chunks: list[str] = []
    current = ""
    for line in message.splitlines() or [message]:
        pieces = [line[i:i + limit] for i in range(0, len(line), limit)] or [""]
        for piece in pieces:
            candidate = piece if not current else current + "\n" + piece
            if len(candidate) <= limit:
                current = candidate
            else:
                if current:
                    chunks.append(current)
                current = piece
    if current:
        chunks.append(current)
    return chunks


class TelegramClient:
    def __init__(self, bot_token: str | None, chat_id: str | None, *,
                 timeout: int = 20, max_attempts: int = 3,
                 session: Any = None, message_limit: int = 3900):
        self.bot_token, self.chat_id = bot_token, chat_id
        self.timeout, self.max_attempts = timeout, max_attempts
        self.session = session or requests.Session()
        self.message_limit = message_limit

    def send(self, message: str) -> TelegramSendResult:
        if not self.bot_token or not self.chat_id:
            return TelegramSendResult("SKIPPED", error_code="MISSING_TELEGRAM_CONFIG")
        chunks = split_message(message, self.message_limit)
        if not chunks:
            return TelegramSendResult("FAILED", error_code="EMPTY_MESSAGE")
        url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
        sent = 0
        for chunk in chunks:
            delivered = False
            for _ in range(self.max_attempts):
                try:
                    response = self.session.post(
                        url, json={"chat_id": self.chat_id, "text": chunk,
                                   "disable_web_page_preview": True},
                        timeout=self.timeout,
                    )
                    response.raise_for_status()
                    data = response.json()
                    if isinstance(data, dict) and data.get("ok") is True:
                        delivered = True
                        sent += 1
                        break
                    return TelegramSendResult("FAILED", sent, len(chunks), "API_REJECTED")
                except requests.Timeout:
                    continue
                except requests.HTTPError as exc:
                    status = exc.response.status_code if exc.response is not None else 0
                    return TelegramSendResult("FAILED", sent, len(chunks), f"HTTP_{status}")
                except (requests.RequestException, ValueError, TypeError):
                    return TelegramSendResult("FAILED", sent, len(chunks), "REQUEST_OR_RESPONSE_ERROR")
            if not delivered:
                return TelegramSendResult("FAILED", sent, len(chunks), "RETRIES_EXHAUSTED")
        return TelegramSendResult("SUCCEEDED", sent, len(chunks))
