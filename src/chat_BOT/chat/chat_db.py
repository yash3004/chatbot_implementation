from typing import List, Dict, Optional
import uuid
from datetime import datetime

class Chat:
    def __init__(self, chat_id: str, user_id: str, org_id: str = None):
        self.chat_id = chat_id
        self.user_id = user_id
        self.org_id = org_id
        self.chat_history: List[Dict] = []
        self.created_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()
    
    def add_message(self, role: str, content: str, metadata: Dict = None):
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.utcnow().isoformat()
        }
        if metadata:
            message.update(metadata)
        self.chat_history.append(message)
        self.updated_at = datetime.utcnow()

class ChatDB:
    def __init__(self):
        self._chats: Dict[str, Chat] = {}
        self._user_chats: Dict[str, List[str]] = {}
    
    def new_chat(self, user_id: str, org_id: str = None) -> Chat:
        chat_id = str(uuid.uuid4())
        chat = Chat(chat_id, user_id, org_id)
        self._chats[chat_id] = chat
        
        if user_id not in self._user_chats:
            self._user_chats[user_id] = []
        self._user_chats[user_id].append(chat_id)
        
        return chat
    
    def get_chat(self, user_id: str, chat_id: str) -> Optional[Chat]:
        chat = self._chats.get(chat_id)
        if chat and chat.user_id == user_id:
            return chat
        return None
    
    def get_all_chats(self, user_id: str, org_id: str = None) -> List[Dict]:
        user_chat_ids = self._user_chats.get(user_id, [])
        chats = []
        for chat_id in user_chat_ids:
            chat = self._chats.get(chat_id)
            if chat and (org_id is None or chat.org_id == org_id):
                chats.append({
                    "chat_id": chat.chat_id,
                    "created_at": chat.created_at.isoformat(),
                    "updated_at": chat.updated_at.isoformat(),
                    "message_count": len(chat.chat_history)
                })
        return sorted(chats, key=lambda x: x["updated_at"], reverse=True)
    
    def save_message(self, chat_id: str, role: str, content: str, metadata: Dict = None):
        chat = self._chats.get(chat_id)
        if chat:
            chat.add_message(role, content, metadata)