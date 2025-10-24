"""Vector store management for embeddings storage and retrieval."""

import os
from typing import List, Dict, Any, Optional
try:
    from langchain_huggingface import HuggingFaceEmbeddings
except ImportError:
    from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS, Chroma
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from config import settings
from models import TranscriptSegment
import pickle


class VectorStoreManager:
    """Manages vector store operations for transcript embeddings."""
    
    def __init__(self):
        """Initialize vector store manager."""
        self.embeddings = HuggingFaceEmbeddings(
            model_name=settings.embedding_model,
            model_kwargs={'device': 'cpu'},
            encode_kwargs={'normalize_embeddings': True}
        )
        
        self.vector_store = None
        self.video_metadata = {}  # Store video metadata separately
        self.store_path = "vector_store"
        self.metadata_path = "video_metadata.pkl"
        
        # Initialize text splitter
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
        
        self._load_or_create_store()
    
    def _load_or_create_store(self):
        """Load existing vector store or create a new one."""
        if settings.vector_db == "faiss":
            if os.path.exists(self.store_path):
                try:
                    self.vector_store = FAISS.load_local(
                        self.store_path,
                        self.embeddings,
                        allow_dangerous_deserialization=True
                    )
                    print("Loaded existing FAISS vector store")
                except Exception as e:
                    print(f"Error loading FAISS store: {e}. Creating new store.")
                    self.vector_store = None
        elif settings.vector_db == "chroma":
            self.vector_store = Chroma(
                persist_directory=self.store_path,
                embedding_function=self.embeddings
            )
            print("Initialized Chroma vector store")
        
        # Load video metadata
        if os.path.exists(self.metadata_path):
            try:
                with open(self.metadata_path, 'rb') as f:
                    self.video_metadata = pickle.load(f)
                print(f"Loaded metadata for {len(self.video_metadata)} videos")
            except Exception as e:
                print(f"Error loading metadata: {e}")
                self.video_metadata = {}
    
    def _save_store(self):
        """Save vector store to disk."""
        try:
            if settings.vector_db == "faiss" and self.vector_store:
                os.makedirs(self.store_path, exist_ok=True)
                self.vector_store.save_local(self.store_path)
            elif settings.vector_db == "chroma" and self.vector_store:
                self.vector_store.persist()
            
            # Save metadata
            with open(self.metadata_path, 'wb') as f:
                pickle.dump(self.video_metadata, f)
            
            print("Vector store and metadata saved successfully")
        except Exception as e:
            print(f"Error saving vector store: {e}")
    
    def add_video_transcript(
        self,
        video_id: str,
        transcript: List[TranscriptSegment],
        metadata: Dict[str, Any]
    ) -> int:
        """
        Add video transcript to vector store.
        
        Args:
            video_id: YouTube video ID
            transcript: List of transcript segments
            metadata: Video metadata
            
        Returns:
            Number of chunks created
        """
        # Combine transcript segments into text with timestamps
        full_text = ""
        timestamp_map = []  # Track which character ranges map to which timestamps
        
        for segment in transcript:
            start_char = len(full_text)
            full_text += segment.text + " "
            end_char = len(full_text)
            timestamp_map.append({
                'start_char': start_char,
                'end_char': end_char,
                'timestamp': segment.start,
                'duration': segment.duration
            })
        
        # Split text into chunks
        chunks = self.text_splitter.split_text(full_text)
        
        # Create documents with metadata
        documents = []
        for chunk in chunks:
            # Find the timestamp for this chunk (use the first segment that overlaps)
            chunk_start = full_text.find(chunk)
            timestamp = 0.0
            
            for tm in timestamp_map:
                if tm['start_char'] <= chunk_start < tm['end_char']:
                    timestamp = tm['timestamp']
                    break
            
            doc = Document(
                page_content=chunk,
                metadata={
                    'video_id': video_id,
                    'timestamp': timestamp,
                    'title': metadata.get('title', ''),
                    'channel': metadata.get('channel_title', '')
                }
            )
            documents.append(doc)
        
        # Add to vector store
        if self.vector_store is None:
            # Create new vector store
            if settings.vector_db == "faiss":
                self.vector_store = FAISS.from_documents(documents, self.embeddings)
            elif settings.vector_db == "chroma":
                self.vector_store = Chroma.from_documents(
                    documents,
                    self.embeddings,
                    persist_directory=self.store_path
                )
        else:
            # Add to existing store
            if settings.vector_db == "faiss":
                new_store = FAISS.from_documents(documents, self.embeddings)
                self.vector_store.merge_from(new_store)
            elif settings.vector_db == "chroma":
                self.vector_store.add_documents(documents)
        
        # Store video metadata
        self.video_metadata[video_id] = metadata
        
        # Save to disk
        self._save_store()
        
        return len(documents)
    
    def search(
        self,
        query: str,
        video_ids: Optional[List[str]] = None,
        k: int = None
    ) -> List[Dict[str, Any]]:
        """
        Search for relevant chunks in vector store.
        
        Args:
            query: Search query
            video_ids: Optional list of video IDs to filter by
            k: Number of results to return (default: settings.top_k_results)
            
        Returns:
            List of relevant chunks with metadata
        """
        if not self.vector_store:
            return []
        
        k = k or settings.top_k_results
        
        # Perform similarity search
        if video_ids:
            # Filter by video IDs
            filter_dict = {"video_id": {"$in": video_ids}} if settings.vector_db == "chroma" else None
            
            if settings.vector_db == "faiss":
                # FAISS doesn't support filtering, so we search more and filter manually
                results = self.vector_store.similarity_search_with_score(query, k=k*3)
                results = [
                    (doc, score) for doc, score in results
                    if doc.metadata.get('video_id') in video_ids
                ][:k]
            else:
                results = self.vector_store.similarity_search_with_score(
                    query, k=k, filter=filter_dict
                )
        else:
            results = self.vector_store.similarity_search_with_score(query, k=k)
        
        # Format results
        formatted_results = []
        for doc, score in results:
            formatted_results.append({
                'text': doc.page_content,
                'video_id': doc.metadata.get('video_id'),
                'timestamp': doc.metadata.get('timestamp', 0.0),
                'title': doc.metadata.get('title', ''),
                'channel': doc.metadata.get('channel', ''),
                'score': float(score)
            })
        
        return formatted_results
    
    def get_video_metadata(self, video_id: str) -> Optional[Dict[str, Any]]:
        """Get metadata for a specific video."""
        return self.video_metadata.get(video_id)
    
    def list_videos(self) -> List[Dict[str, Any]]:
        """List all videos in the vector store."""
        return list(self.video_metadata.values())
    
    def get_video_count(self) -> int:
        """Get the number of videos indexed."""
        return len(self.video_metadata)
    
    def delete_video(self, video_id: str) -> bool:
        """
        Delete a video from the vector store.
        Note: This is not fully implemented for FAISS as it doesn't support deletion.
        For production, consider using Chroma or Pinecone.
        """
        if video_id in self.video_metadata:
            del self.video_metadata[video_id]
            self._save_store()
            return True
        return False
