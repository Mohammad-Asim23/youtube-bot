"""FastAPI application for YouTube RAG Chatbot."""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
from typing import List
import uvicorn

from config import settings
from models import (
    VideoAddRequest, VideoAddResponse,
    ChatRequest, ChatResponse,
    VideoListResponse, HealthResponse,
    ErrorResponse, VideoMetadata
)
from rag_pipeline import RAGPipeline
from chat_session import ChatSessionManager

# Initialize FastAPI app
app = FastAPI(
    title="YouTube RAG Chatbot API",
    description="AI chatbot that understands YouTube videos using RAG",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize RAG pipeline and chat session manager
rag_pipeline = RAGPipeline()
chat_manager = ChatSessionManager()


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint."""
    return {
        "message": "YouTube RAG Chatbot API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="healthy",
        timestamp=datetime.now().isoformat(),
        vector_db=settings.vector_db,
        llm_provider=rag_pipeline.get_llm_provider(),
        videos_indexed=rag_pipeline.get_video_count()
    )


@app.post("/videos/add", response_model=VideoAddResponse, tags=["Videos"])
async def add_video(request: VideoAddRequest):
    """
    Add a YouTube video to the knowledge base.
    
    This endpoint will:
    1. Extract the video ID from the URL
    2. Fetch video metadata from YouTube API
    3. Download and process the transcript
    4. Create embeddings and store in vector database
    """
    try:
        result = rag_pipeline.add_video(request.video_url)
        
        if not result['success']:
            raise HTTPException(status_code=400, detail=result['message'])
        
        return VideoAddResponse(**result)
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        import traceback
        error_detail = traceback.format_exc()
        print(f"Error adding video:\n{error_detail}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/videos", response_model=VideoListResponse, tags=["Videos"])
async def list_videos():
    """
    List all videos in the knowledge base.
    
    Returns metadata for all indexed videos.
    """
    try:
        videos = rag_pipeline.list_videos()
        
        # Convert to VideoMetadata objects
        video_metadata_list = [
            VideoMetadata(**video) for video in videos
        ]
        
        return VideoListResponse(
            videos=video_metadata_list,
            total=len(video_metadata_list)
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@app.post("/chat", response_model=ChatResponse, tags=["Chat"])
async def chat(request: ChatRequest):
    """
    Ask a question about indexed video(s) with session support.
    
    This endpoint will:
    1. Search the vector database for relevant transcript chunks
    2. Use RAG to generate a grounded answer
    3. Save the conversation to the session
    4. Return the answer with citations and timestamps
    """
    try:
        # Get or create session for the video
        video_id = request.video_ids[0] if request.video_ids else None
        session_id = request.session_id if hasattr(request, 'session_id') else None
        
        # Save user message
        if video_id and session_id:
            chat_manager.add_message(
                video_id=video_id,
                session_id=session_id,
                role='user',
                content=request.question
            )
        
        # Generate response
        result = rag_pipeline.query(
            question=request.question,
            video_ids=request.video_ids
        )
        
        # Save assistant response
        if video_id and session_id:
            chat_manager.add_message(
                video_id=video_id,
                session_id=session_id,
                role='assistant',
                content=result['answer'],
                citations=result.get('sources', [])
            )
        
        return ChatResponse(**result)
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@app.get("/videos/{video_id}/sessions", tags=["Chat Sessions"])
async def list_sessions(video_id: str):
    """
    List all chat sessions for a specific video.
    """
    try:
        sessions = chat_manager.list_sessions(video_id)
        return {"sessions": sessions, "total": len(sessions)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/videos/{video_id}/sessions", tags=["Chat Sessions"])
async def create_session(video_id: str):
    """
    Create a new chat session for a video.
    """
    try:
        session = chat_manager.create_session(video_id)
        return session.model_dump()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/videos/{video_id}/sessions/{session_id}", tags=["Chat Sessions"])
async def get_session(video_id: str, session_id: str):
    """
    Get a specific chat session with full message history.
    """
    try:
        session = chat_manager.get_session(video_id, session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        return session.model_dump()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/videos/{video_id}/sessions/{session_id}", tags=["Chat Sessions"])
async def delete_session(video_id: str, session_id: str):
    """
    Delete a chat session.
    """
    try:
        success = chat_manager.delete_session(video_id, session_id)
        if not success:
            raise HTTPException(status_code=404, detail="Session not found")
        return {"message": "Session deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/config", tags=["Configuration"])
async def get_config():
    """
    Get current configuration (non-sensitive values only).
    """
    return {
        "vector_db": settings.vector_db,
        "embedding_model": settings.embedding_model,
        "chunk_size": settings.chunk_size,
        "chunk_overlap": settings.chunk_overlap,
        "top_k_results": settings.top_k_results,
        "temperature": settings.temperature,
        "llm_provider": rag_pipeline.get_llm_provider(),
        "youtube_api_configured": bool(settings.youtube_api_key),
        "gemini_api_configured": bool(settings.gemini_api_key),
        "local_llm_enabled": settings.use_local_llm
    }


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=True
    )
