from fastapi import FastAPI
import uvicorn
from .dependencies import get_config
from .chat.app import router as chat_router
from .doc_uploader.app import router as doc_router

def create_app() -> FastAPI:
    config = get_config()
    
    app = FastAPI(
        title=config.fastapi.title,
        description=config.fastapi.description,
        version="1.0.0"
    )
    
    app.include_router(chat_router)
    app.include_router(doc_router)
    
    @app.get("/")
    async def root():
        return {"message": "RAG Chatbot API", "status": "running"}
    
    @app.get("/health")
    async def health():
        return {"status": "healthy"}
    
    return app

def start_server():
    config = get_config()
    app = create_app()
    uvicorn.run(
        app,
        host=config.fastapi.host,
        port=config.fastapi.port,
        workers=config.fastapi.workers
    )

def start_sasd():
    start_server()
    
