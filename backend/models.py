"""Pydantic models for request/response validation."""

from pydantic import BaseModel, Field, HttpUrl
from typing import List, Optional, Dict, Any
from datetime import datetime


class VideoMetadata(BaseModel):
    """YouTube video metadata."""
    video_id: str
    title: str
    description: str
    channel_title: str
    published_at: str
    duration: str
    view_count: Optional[int] = None
    like_count: Optional[int] = None
    thumbnail_url: Optional[str] = None


class TranscriptSegment(BaseModel):
    """A segment of video transcript with timestamp."""
    text: str
    start: float
    duration: float
    
    @property
    def end(self) -> float:
        """Calculate end time of segment."""
        return self.start + self.duration


class VideoAddRequest(BaseModel):
    """Request to add a video to the knowledge base."""
    video_url: str = Field(..., description="YouTube video URL or video ID")
    
    class Config:
        json_schema_extra = {
            "example": {
                "video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
            }
        }


class VideoAddResponse(BaseModel):
    """Response after adding a video."""
    success: bool
    video_id: str
    message: str
    metadata: Optional[VideoMetadata] = None
    transcript_segments: int = 0


class Citation(BaseModel):
    """Citation with timestamp reference."""
    text: str
    timestamp: float
    video_id: str
    video_url: str
    formatted_time: str  # e.g., "1:23:45"


class ChatRequest(BaseModel):
    """Request to chat about video(s)."""
    question: str = Field(..., min_length=1, description="User's question")
    video_ids: Optional[List[str]] = Field(
        default=None,
        description="Specific video IDs to search (if None, searches all)"
    )
    session_id: Optional[str] = Field(
        default=None,
        description="Chat session ID for maintaining conversation history"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "question": "What is the main topic discussed in the video?",
                "video_ids": ["dQw4w9WgXcQ"],
                "session_id": "session_20241024_150000"
            }
        }


class ChatResponse(BaseModel):
    """Response to a chat query."""
    answer: str
    citations: List[Citation]
    sources_used: int
    processing_time: float


class VideoListResponse(BaseModel):
    """List of videos in the knowledge base."""
    videos: List[VideoMetadata]
    total: int


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    timestamp: str
    vector_db: str
    llm_provider: str
    videos_indexed: int


class ErrorResponse(BaseModel):
    """Error response."""
    error: str
    detail: Optional[str] = None
