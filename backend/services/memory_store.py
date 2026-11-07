"""
INSIGHT AI — Session-level conversation memory store.
Keeps last N messages per session_id in memory.
"""
from core.config import MAX_SESSION_MESSAGES

_store: dict[str, list[dict]] = {}


def get_messages(session_id: str) -> list[dict]:
    return list(_store.get(session_id, []))


def set_messages(session_id: str, messages: list[dict]) -> None:
    _store[session_id] = messages[-MAX_SESSION_MESSAGES:]


def append_messages(session_id: str, new_messages: list[dict]) -> None:
    existing = _store.get(session_id, [])
    combined = existing + new_messages
    _store[session_id] = combined[-MAX_SESSION_MESSAGES:]


def clear_session(session_id: str) -> None:
    _store.pop(session_id, None)


def all_sessions() -> list[str]:
    return list(_store.keys())
