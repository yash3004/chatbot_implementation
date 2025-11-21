from .chat_db import ChatDB

_chat_db = None

def get_chat_db() -> ChatDB:
    global _chat_db
    if _chat_db is None:
        _chat_db = ChatDB()
    return _chat_db