from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.responses import StreamingResponse
from loguru import logger
import os
import shutil
from pathlib import Path

from api.schemas import QueryRequest, QueryResponse, DocumentUploadResponse, ImageUploadResponse
from api.dependencies import get_rag_chain
from orchestrator.orchestrator import handle_query
from orchestrator.streaming.streaming_runner import stream_query
from fastapi.middleware.cors import CORSMiddleware

# Create upload directories
UPLOAD_DIR = Path("data/uploads")
DOCS_DIR = UPLOAD_DIR / "documents"
IMAGES_DIR = UPLOAD_DIR / "images"
DOCS_DIR.mkdir(parents=True, exist_ok=True)
IMAGES_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(
    title="RAG Document QA API",
    version="1.0.0",
    description="Production-ready RAG backend",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Vite dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def health():
    return {"status": "ok"}

@app.post("/query", response_model=QueryResponse)
def query_docs(payload: QueryRequest):
    try:
        rag_chain = get_rag_chain()
        result = rag_chain.run(payload.question)

        # Extract content from AIMessage if needed
        answer = result["answer"]
        if hasattr(answer, "content"):
            answer = answer.content

        return QueryResponse(
            answer=answer,
            sources=result["sources"],
        )

    except Exception as e:
        logger.exception("Query failed")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/chat")
def chat(payload: QueryRequest):
    return handle_query(
        user_id=payload.user_id,
        query=payload.question
    )


@app.post("/documents/upload", response_model=DocumentUploadResponse)
async def upload_document(file: UploadFile = File(...)):
    """Upload a document for RAG processing"""
    try:
        # Validate file type
        allowed_extensions = {".pdf", ".doc", ".docx", ".txt", ".csv", ".xlsx"}
        file_ext = Path(file.filename).suffix.lower()
        
        if file_ext not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"File type {file_ext} not allowed. Allowed types: {allowed_extensions}"
            )
        
        # Save file
        file_path = DOCS_DIR / file.filename
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        file_size = file_path.stat().st_size
        
        # TODO: Process document and add to vector store
        # from ingestion.pipeline import ingest_document
        # ingest_document(str(file_path))
        
        return DocumentUploadResponse(
            id=str(file_path.stem),
            filename=file.filename,
            size=file_size,
            message="Document uploaded successfully"
        )
    except Exception as e:
        logger.exception("Document upload failed")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/documents/{filename}")
async def delete_document(filename: str):
    """Delete a document"""
    try:
        file_path = DOCS_DIR / filename
        
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="Document not found")
        
        file_path.unlink()
        
        # TODO: Remove from vector store
        
        return {"message": "Document deleted successfully"}
    except Exception as e:
        logger.exception("Document deletion failed")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/documents/list")
async def list_documents():
    """List all uploaded documents"""
    try:
        documents = []
        for file_path in DOCS_DIR.glob("*"):
            if file_path.is_file():
                stat = file_path.stat()
                documents.append({
                    "id": file_path.stem,
                    "name": file_path.name,
                    "size": stat.st_size,
                    "uploaded_at": stat.st_ctime,
                })
        return {"documents": documents}
    except Exception as e:
        logger.exception("Failed to list documents")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/images/upload", response_model=ImageUploadResponse)
async def upload_image(file: UploadFile = File(...)):
    """Upload an image for WearDoor"""
    try:
        # Validate file type
        allowed_extensions = {".jpg", ".jpeg", ".png", ".gif", ".webp"}
        file_ext = Path(file.filename).suffix.lower()
        
        if file_ext not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"File type {file_ext} not allowed. Allowed types: {allowed_extensions}"
            )
        
        # Save file
        file_path = IMAGES_DIR / file.filename
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Generate URL (in production, use proper URL generation)
        image_url = f"/static/images/{file.filename}"
        
        return ImageUploadResponse(
            id=str(file_path.stem),
            filename=file.filename,
            url=image_url,
            message="Image uploaded successfully"
        )
    except Exception as e:
        logger.exception("Image upload failed")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/images/{filename}")
async def delete_image(filename: str):
    """Delete an image"""
    try:
        file_path = IMAGES_DIR / filename
        
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="Image not found")
        
        file_path.unlink()
        
        return {"message": "Image deleted successfully"}
    except Exception as e:
        logger.exception("Image deletion failed")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/images/list")
async def list_images():
    """List all uploaded images"""
    try:
        images = []
        for file_path in IMAGES_DIR.glob("*"):
            if file_path.is_file():
                stat = file_path.stat()
                images.append({
                    "id": file_path.stem,
                    "name": file_path.name,
                    "url": f"/static/images/{file_path.name}",
                    "uploaded_at": stat.st_ctime,
                })
        return {"images": images}
    except Exception as e:
        logger.exception("Failed to list images")
        raise HTTPException(status_code=500, detail=str(e))
    
@app.post("/chat/stream")
def chat_stream(payload: QueryRequest):
    return StreamingResponse(
        stream_query(payload.user_id, payload.question),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        },
    )
