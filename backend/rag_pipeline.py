"""RAG pipeline implementation for question answering."""

import time
from typing import List, Dict, Any, Optional
from vector_store import VectorStoreManager
from llm_service import LLMService
from youtube_service import YouTubeService
from models import Citation


class RAGPipeline:
    """Advanced RAG pipeline for YouTube video question answering."""
    
    def __init__(self):
        """Initialize RAG pipeline components."""
        self.vector_store = VectorStoreManager()
        self.llm_service = LLMService()
        self.youtube_service = YouTubeService()
    
    def query(
        self,
        question: str,
        video_ids: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Query the RAG pipeline with a question.
        
        Args:
            question: User's question
            video_ids: Optional list of video IDs to search within
            
        Returns:
            Dictionary containing answer, citations, and metadata
        """
        start_time = time.time()
        
        # Step 1: Retrieve relevant chunks from vector store
        relevant_chunks = self.vector_store.search(
            query=question,
            video_ids=video_ids
        )
        
        if not relevant_chunks:
            return {
                'answer': "I couldn't find any relevant information in the indexed videos to answer your question.",
                'citations': [],
                'sources_used': 0,
                'processing_time': time.time() - start_time
            }
        
        # Step 2: Prepare context for LLM
        context_chunks = [
            {
                'text': chunk['text'],
                'timestamp': self.youtube_service.format_timestamp(chunk['timestamp']),
                'video_id': chunk['video_id'],
                'title': chunk['title']
            }
            for chunk in relevant_chunks
        ]
        
        # Step 3: Generate response using LLM
        prompt = self.llm_service.create_rag_prompt(question, context_chunks)
        answer = self.llm_service.generate_response(prompt)
        
        # Step 4: Create citations
        citations = self._create_citations(relevant_chunks)
        
        processing_time = time.time() - start_time
        
        return {
            'answer': answer,
            'citations': citations,
            'sources_used': len(set(chunk['video_id'] for chunk in relevant_chunks)),
            'processing_time': processing_time
        }
    
    def _create_citations(self, chunks: List[Dict[str, Any]]) -> List[Citation]:
        """
        Create citation objects from retrieved chunks.
        
        Args:
            chunks: List of retrieved chunks with metadata
            
        Returns:
            List of Citation objects
        """
        citations = []
        seen = set()  # Avoid duplicate citations
        
        for chunk in chunks:
            video_id = chunk['video_id']
            timestamp = chunk['timestamp']
            
            # Create unique key to avoid duplicates
            key = f"{video_id}_{int(timestamp)}"
            if key in seen:
                continue
            seen.add(key)
            
            citation = Citation(
                text=chunk['text'][:200] + "..." if len(chunk['text']) > 200 else chunk['text'],
                timestamp=timestamp,
                video_id=video_id,
                video_url=self.youtube_service.get_video_url_with_timestamp(
                    video_id, timestamp
                ),
                formatted_time=self.youtube_service.format_timestamp(timestamp)
            )
            citations.append(citation)
        
        return citations
    
    def add_video(self, video_url: str) -> Dict[str, Any]:
        """
        Add a video to the knowledge base.
        
        Args:
            video_url: YouTube video URL or ID
            
        Returns:
            Dictionary with success status and metadata
        """
        try:
            # Extract video ID
            video_id = self.youtube_service.extract_video_id(video_url)
            
            # Check if video already exists
            existing_metadata = self.vector_store.get_video_metadata(video_id)
            if existing_metadata:
                return {
                    'success': True,
                    'video_id': video_id,
                    'message': 'Video already indexed',
                    'metadata': existing_metadata,
                    'transcript_segments': 0
                }
            
            # Fetch video metadata
            metadata = self.youtube_service.get_video_metadata(video_id)
            
            # Fetch transcript
            transcript = self.youtube_service.get_transcript(video_id)
            
            # Add to vector store
            num_chunks = self.vector_store.add_video_transcript(
                video_id=video_id,
                transcript=transcript,
                metadata=metadata.dict()
            )
            
            return {
                'success': True,
                'video_id': video_id,
                'message': f'Video successfully indexed with {num_chunks} chunks',
                'metadata': metadata,
                'transcript_segments': len(transcript)
            }
            
        except Exception as e:
            return {
                'success': False,
                'video_id': '',
                'message': f'Error adding video: {str(e)}',
                'metadata': None,
                'transcript_segments': 0
            }
    
    def list_videos(self) -> List[Dict[str, Any]]:
        """List all indexed videos."""
        return self.vector_store.list_videos()
    
    def get_video_count(self) -> int:
        """Get the number of indexed videos."""
        return self.vector_store.get_video_count()
    
    def get_llm_provider(self) -> str:
        """Get the current LLM provider information."""
        return self.llm_service.get_provider_info()
