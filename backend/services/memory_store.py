"""
INSIGHT AI — Session-level conversation memory store.
Keeps last N messages per session_id in memory with strict user-level isolation.
"""
from typing import Optional
from core.config import MAX_SESSION_MESSAGES

_store: dict[str, list[dict]] = {}


def _composite_key(session_id: str, user_id: Optional[str] = None) -> str:
    clean_user = (user_id or "anonymous").strip()
    clean_session = (session_id or "default").strip()
    return f"{clean_user}:{clean_session}"


def get_messages(session_id: str, user_id: Optional[str] = None) -> list[dict]:
    key = _composite_key(session_id, user_id)
    return list(_store.get(key, []))


def set_messages(session_id: str, messages: list[dict], user_id: Optional[str] = None) -> None:
    key = _composite_key(session_id, user_id)
    _store[key] = messages[-MAX_SESSION_MESSAGES:]


def append_messages(session_id: str, new_messages: list[dict], user_id: Optional[str] = None) -> None:
    key = _composite_key(session_id, user_id)
    existing = _store.get(key, [])
    combined = existing + new_messages
    _store[key] = combined[-MAX_SESSION_MESSAGES:]


def clear_session(session_id: str, user_id: Optional[str] = None) -> None:
    key = _composite_key(session_id, user_id)
    _store.pop(key, None)


def all_sessions() -> list[str]:
    return list(_store.keys())
