"""Chat session management for per-video conversations."""

import json
import os
from datetime import datetime
from typing import List, Dict, Optional
from pathlib import Path
from pydantic import BaseModel


class ChatMessage(BaseModel):
    """Individual chat message."""
    role: str  # 'user' or 'assistant'
    content: str
    timestamp: str
    citations: Optional[List[Dict]] = None


class ChatSession(BaseModel):
    """Chat session for a specific video."""
    video_id: str
    session_id: str
    created_at: str
    updated_at: str
    messages: List[ChatMessage] = []
    title: Optional[str] = None


class ChatSessionManager:
    """Manages chat sessions and history."""
    
    def __init__(self, storage_dir: str = "data/chat_sessions"):
        """Initialize chat session manager."""
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
    
    def _get_session_file(self, video_id: str, session_id: str) -> Path:
        """Get the file path for a session."""
        video_dir = self.storage_dir / video_id
        video_dir.mkdir(exist_ok=True)
        return video_dir / f"{session_id}.json"
    
    def create_session(self, video_id: str, session_id: Optional[str] = None) -> ChatSession:
        """Create a new chat session for a video."""
        if session_id is None:
            session_id = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        now = datetime.now().isoformat()
        session = ChatSession(
            video_id=video_id,
            session_id=session_id,
            created_at=now,
            updated_at=now,
            messages=[]
        )
        
        self._save_session(session)
        return session
    
    def get_session(self, video_id: str, session_id: str) -> Optional[ChatSession]:
        """Retrieve a chat session."""
        session_file = self._get_session_file(video_id, session_id)
        
        if not session_file.exists():
            return None
        
        with open(session_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return ChatSession(**data)
    
    def get_or_create_session(self, video_id: str, session_id: Optional[str] = None) -> ChatSession:
        """Get existing session or create new one."""
        if session_id:
            session = self.get_session(video_id, session_id)
            if session:
                return session
        
        return self.create_session(video_id, session_id)
    
    def list_sessions(self, video_id: str) -> List[Dict]:
        """List all sessions for a video."""
        video_dir = self.storage_dir / video_id
        
        if not video_dir.exists():
            return []
        
        sessions = []
        for session_file in video_dir.glob("*.json"):
            with open(session_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # Return summary info
                sessions.append({
                    'session_id': data['session_id'],
                    'created_at': data['created_at'],
                    'updated_at': data['updated_at'],
                    'message_count': len(data.get('messages', [])),
                    'title': data.get('title', 'Untitled Chat')
                })
        
        # Sort by updated_at descending
        sessions.sort(key=lambda x: x['updated_at'], reverse=True)
        return sessions
    
    def add_message(self, video_id: str, session_id: str, role: str, 
                   content: str, citations: Optional[List[Dict]] = None) -> ChatSession:
        """Add a message to a session."""
        session = self.get_or_create_session(video_id, session_id)
        
        message = ChatMessage(
            role=role,
            content=content,
            timestamp=datetime.now().isoformat(),
            citations=citations
        )
        
        session.messages.append(message)
        session.updated_at = datetime.now().isoformat()
        
        # Auto-generate title from first user message
        if not session.title and role == 'user' and len(session.messages) == 1:
            session.title = content[:50] + ('...' if len(content) > 50 else '')
        
        self._save_session(session)
        return session
    
    def delete_session(self, video_id: str, session_id: str) -> bool:
        """Delete a chat session."""
        session_file = self._get_session_file(video_id, session_id)
        
        if session_file.exists():
            session_file.unlink()
            return True
        
        return False
    
    def clear_video_sessions(self, video_id: str) -> bool:
        """Clear all sessions for a video."""
        video_dir = self.storage_dir / video_id
        
        if video_dir.exists():
            for session_file in video_dir.glob("*.json"):
                session_file.unlink()
            video_dir.rmdir()
            return True
        
        return False
    
    def _save_session(self, session: ChatSession):
        """Save session to disk."""
        session_file = self._get_session_file(session.video_id, session.session_id)
        
        with open(session_file, 'w', encoding='utf-8') as f:
            json.dump(session.model_dump(), f, indent=2, ensure_ascii=False)
