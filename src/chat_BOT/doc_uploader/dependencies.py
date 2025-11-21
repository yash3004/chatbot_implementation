from .doc_db import DocumentDB

_doc_db = None

def get_doc_db() -> DocumentDB:
    global _doc_db
    if _doc_db is None:
        _doc_db = DocumentDB()
    return _doc_db