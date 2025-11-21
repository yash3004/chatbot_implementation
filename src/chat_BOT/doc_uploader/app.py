from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from ..dependencies import get_embedding_service, get_vector_store, get_document_processor
from ..services import EmbeddingService, VectorStore, DocumentProcessor
from .dependencies import get_doc_db
from .doc_db import DocumentDB
import tempfile
import os

router = APIRouter(
    prefix="/documents",
    tags=["documents"],
    responses={404: {"description": "Not found"}}
)

@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    embedding_service: EmbeddingService = Depends(get_embedding_service),
    vector_store: VectorStore = Depends(get_vector_store),
    document_processor: DocumentProcessor = Depends(get_document_processor),
    doc_db: DocumentDB = Depends(get_doc_db)
):
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    
    with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
        content = await file.read()
        tmp_file.write(content)
        tmp_file_path = tmp_file.name
    
    try:
        text = document_processor.extract_text_from_pdf(tmp_file_path)
        chunks = document_processor.chunk_text(text)
        embeddings = embedding_service.embed_batch(chunks)
        
        metadata = [{"filename": file.filename, "chunk_id": i} for i in range(len(chunks))]
        vector_store.add_documents(chunks, embeddings, metadata)
        
        # Save document info
        doc_db.save_document(file.filename, len(chunks))
        
        return {
            "message": "Document uploaded successfully",
            "filename": file.filename,
            "chunks_processed": len(chunks)
        }
    finally:
        os.unlink(tmp_file_path)

@router.get("/list")
async def list_documents(doc_db: DocumentDB = Depends(get_doc_db)):
    return doc_db.list_documents()

@router.get("/status")
async def get_status(vector_store: VectorStore = Depends(get_vector_store)):
    try:
        info = vector_store.client.get_collection(vector_store.collection_name)
        return {
            "collection_name": vector_store.collection_name,
            "points_count": info.points_count,
            "status": "healthy"
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}