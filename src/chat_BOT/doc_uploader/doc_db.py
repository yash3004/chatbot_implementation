from typing import List, Dict
from datetime import datetime

class DocumentDB:
    def __init__(self):
        self._documents: Dict[str, Dict] = {}
    
    def save_document(self, filename: str, chunks_count: int, metadata: Dict = None) -> str:
        doc_id = filename  # Simple ID based on filename
        doc_info = {
            "doc_id": doc_id,
            "filename": filename,
            "chunks_count": chunks_count,
            "uploaded_at": datetime.utcnow().isoformat(),
            "metadata": metadata or {}
        }
        self._documents[doc_id] = doc_info
        return doc_id
    
    def get_document(self, doc_id: str) -> Dict:
        return self._documents.get(doc_id)
    
    def list_documents(self) -> List[Dict]:
        return list(self._documents.values())