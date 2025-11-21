from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect, Request, Query
from ..dependencies import get_embedding_service, get_vector_store, get_llm_service
from ..services import EmbeddingService, VectorStore, LLMService
from .dependencies import get_chat_db
from .chat_db import ChatDB
from typing import Optional
import json

router = APIRouter(
    prefix="/chat",
    tags=["chat"],
    responses={404: {"description": "Not found"}}
)

@router.get("/history")
async def get_chat_history(
    user_id: str = Query("default_user"),
    chat_db: ChatDB = Depends(get_chat_db)
):
    return chat_db.get_all_chats(user_id)

@router.websocket("/ws")
async def chat_websocket(
    websocket: WebSocket,
    chat_id: Optional[str] = Query(None),
    user_id: str = Query("default_user"),
    chat_db: ChatDB = Depends(get_chat_db),
    embedding_service: EmbeddingService = Depends(get_embedding_service),
    vector_store: VectorStore = Depends(get_vector_store),
    llm_service: LLMService = Depends(get_llm_service)
):
    await websocket.accept()
    
    # Get or create chat
    if chat_id:
        chat = chat_db.get_chat(user_id, chat_id)
        if not chat:
            await websocket.send_json({"error": "Chat not found"})
            return
    else:
        chat = chat_db.new_chat(user_id)
    
    # Send chat history
    for message in chat.chat_history:
        if message["role"] in ["user", "assistant"]:
            await websocket.send_json(message)
    
    try:
        while True:
            # Receive message
            data = await websocket.receive_text()
            message_data = json.loads(data)
            user_message = message_data.get("message", "")
            
            if not user_message:
                continue
            
            # Save user message
            chat_db.save_message(chat.chat_id, "user", user_message)
            
            # Generate embedding and search
            query_embedding = embedding_service.embed_text(user_message)
            search_results = vector_store.search(query_embedding, limit=3)
            
            # Prepare context
            context = "\n\n".join([result["text"] for result in search_results])
            
            # Generate response
            prompt = f"""Based on the following context, answer the user's question. If the context doesn't contain relevant information, say so clearly.

Context:
{context}

Question: {user_message}

Answer:"""
            
            response = llm_service.generate_response(prompt)
            
            # Save assistant response
            chat_db.save_message(chat.chat_id, "assistant", response, {"sources": len(search_results)})
            
            # Send response
            await websocket.send_json({
                "role": "assistant",
                "content": response,
                "timestamp": chat.chat_history[-1]["timestamp"]
            })
            
    except WebSocketDisconnect:
        pass

@router.get("/health")
async def health_check():
    return {"status": "healthy", "service": "chat"}