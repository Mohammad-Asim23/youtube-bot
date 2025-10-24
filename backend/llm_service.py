"""LLM service for generating responses using Gemini or local models."""

from typing import Optional
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.language_models.llms import LLM
from langchain_core.callbacks.manager import CallbackManagerForLLMRun
from config import settings
import httpx


class OllamaLLM(LLM):
    """Custom LLM wrapper for Ollama."""
    
    model: str = "gemma3:4b"
    base_url: str = "http://localhost:11434"
    
    @property
    def _llm_type(self) -> str:
        return "ollama"
    
    def _call(
        self,
        prompt: str,
        stop: Optional[list] = None,
        run_manager: Optional[CallbackManagerForLLMRun] = None,
        **kwargs
    ) -> str:
        """Call Ollama API."""
        try:
            response = httpx.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": settings.temperature,
                    }
                },
                timeout=60.0
            )
            response.raise_for_status()
            return response.json()["response"]
        except Exception as e:
            raise ValueError(f"Error calling Ollama: {str(e)}")


class LLMService:
    """Service for LLM interactions."""
    
    def __init__(self):
        """Initialize LLM service."""
        self.llm = None
        self.provider = "none"
        self._initialize_llm()
    
    def _initialize_llm(self):
        """Initialize the appropriate LLM based on configuration."""
        if settings.use_local_llm:
            # Use local Ollama model
            self.llm = OllamaLLM(
                model=settings.local_llm_model,
                base_url=settings.ollama_base_url
            )
            self.provider = f"ollama:{settings.local_llm_model}"
        elif settings.gemini_api_key:
            # Use Gemini API
            self.llm = ChatGoogleGenerativeAI(
                model="gemini-2.5-flash",
                google_api_key=settings.gemini_api_key,
                temperature=settings.temperature
            )
            self.provider = "gemini-2.5-flash"
        else:
            raise ValueError(
                "No LLM configured. Please set GEMINI_API_KEY or USE_LOCAL_LLM=true"
            )
    
    def generate_response(self, prompt: str) -> str:
        """
        Generate a response from the LLM.
        
        Args:
            prompt: The prompt to send to the LLM
            
        Returns:
            Generated response text
        """
        if not self.llm:
            raise ValueError("LLM not initialized")
        
        try:
            if isinstance(self.llm, ChatGoogleGenerativeAI):
                response = self.llm.invoke(prompt)
                return response.content
            else:
                return self.llm(prompt)
        except Exception as e:
            raise ValueError(f"Error generating response: {str(e)}")
    
    def create_rag_prompt(self, question: str, context_chunks: list) -> str:
        """
        Create a RAG prompt with context and question.
        
        Args:
            question: User's question
            context_chunks: List of relevant context chunks with metadata
            
        Returns:
            Formatted prompt string
        """
        context_text = "\n\n".join([
            f"[Source {i+1} - Timestamp: {chunk['timestamp']}]\n{chunk['text']}"
            for i, chunk in enumerate(context_chunks)
        ])
        
        prompt = f"""You are a helpful AI assistant that answers questions about YouTube videos based on their transcripts.

Context from video transcript(s):
{context_text}

User Question: {question}

Instructions:
1. Answer the question based ONLY on the provided context
2. If the context doesn't contain enough information, say so clearly
3. Be specific and cite which source(s) you're using
4. Keep your answer concise and relevant
5. Do NOT make up information or hallucinate facts

Answer:"""
        
        return prompt
    
    def get_provider_info(self) -> str:
        """Get information about the current LLM provider."""
        return self.provider
