# Architecture Documentation

## System Overview

The YouTube RAG Chatbot is built using a modern microservices architecture with a clear separation between frontend, backend, and data layers.

```
┌─────────────────────────────────────────────────────────────┐
│                         Frontend                             │
│                    (Vue.js + Tailwind)                       │
└─────────────────────┬───────────────────────────────────────┘
                      │ HTTP/REST API
┌─────────────────────▼───────────────────────────────────────┐
│                      Backend API                             │
│                    (FastAPI + Python)                        │
├──────────────────────────────────────────────────────────────┤
│  ┌────────────┐  ┌────────────┐  ┌──────────────────────┐  │
│  │  YouTube   │  │    RAG     │  │    LLM Service       │  │
│  │  Service   │  │  Pipeline  │  │  (Gemini/Gemma)      │  │
│  └────────────┘  └────────────┘  └──────────────────────┘  │
│         │               │                    │               │
│         └───────────────┴────────────────────┘               │
│                         │                                    │
│                ┌────────▼─────────┐                          │
│                │  Vector Store    │                          │
│                │  Manager         │                          │
│                └────────┬─────────┘                          │
└─────────────────────────┼──────────────────────────────────┘
                          │
                ┌─────────▼──────────┐
                │  Vector Database   │
                │  (FAISS/Chroma)    │
                └────────────────────┘
```

## Component Details

### 1. Frontend (Vue.js)

**Location**: `/frontend/src/`

**Key Components**:
- `App.vue`: Main application container
- `VideoManager.vue`: Video library management
- `ChatInterface.vue`: Chat UI and message display

**Features**:
- Modern, responsive UI with Tailwind CSS
- Real-time chat interface
- Video library management
- Citation display with clickable timestamps
- System status monitoring

**Technology Stack**:
- Vue 3 (Composition API)
- Vite (Build tool)
- Tailwind CSS (Styling)
- Lucide Icons
- Axios (HTTP client)

### 2. Backend API (FastAPI)

**Location**: `/backend/`

**Main Files**:
- `main.py`: FastAPI application and routes
- `config.py`: Configuration management
- `models.py`: Pydantic data models

**API Endpoints**:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Root endpoint |
| `/health` | GET | Health check and system status |
| `/videos/add` | POST | Add a new video to knowledge base |
| `/videos` | GET | List all indexed videos |
| `/chat` | POST | Ask a question about videos |
| `/config` | GET | Get system configuration |

**Features**:
- RESTful API design
- Automatic API documentation (Swagger/ReDoc)
- CORS support
- Request validation with Pydantic
- Error handling

### 3. YouTube Service

**Location**: `/backend/youtube_service.py`

**Responsibilities**:
- Extract video IDs from URLs
- Fetch video metadata via YouTube Data API v3
- Download transcripts/captions
- Handle multiple transcript formats (manual, auto-generated)
- Format timestamps
- Generate timestamped URLs

**Key Methods**:
- `extract_video_id()`: Parse YouTube URLs
- `get_video_metadata()`: Fetch video info
- `get_transcript()`: Download captions
- `format_timestamp()`: Convert seconds to HH:MM:SS
- `get_video_url_with_timestamp()`: Create timestamped links

### 4. RAG Pipeline

**Location**: `/backend/rag_pipeline.py`

**Responsibilities**:
- Orchestrate the entire RAG workflow
- Coordinate between vector store, LLM, and YouTube service
- Process queries and generate responses
- Create citations with timestamps

**RAG Workflow**:

```
User Question
     │
     ▼
┌─────────────────┐
│  Query Vector   │  Convert question to embedding
│  Store          │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Retrieve Top-K │  Get most relevant chunks
│  Chunks         │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Build Context  │  Format chunks with metadata
│  Prompt         │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Generate       │  LLM generates answer
│  Response       │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Create         │  Add citations and timestamps
│  Citations      │
└────────┬────────┘
         │
         ▼
    Response
```

### 5. Vector Store Manager

**Location**: `/backend/vector_store.py`

**Responsibilities**:
- Manage vector database operations
- Create embeddings from text
- Store and retrieve document chunks
- Handle video metadata
- Persist data to disk

**Key Features**:
- Support for multiple vector databases (FAISS, Chroma, Pinecone)
- Efficient chunking with overlap
- Metadata tracking (video ID, timestamp, title)
- Similarity search with filtering
- Persistent storage

**Embedding Process**:

```
Video Transcript
     │
     ▼
┌─────────────────┐
│  Combine        │  Join segments with timestamps
│  Segments       │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Split into     │  RecursiveCharacterTextSplitter
│  Chunks         │  (size: 1000, overlap: 200)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Create         │  HuggingFace embeddings
│  Embeddings     │  (all-MiniLM-L6-v2)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Store in       │  FAISS/Chroma with metadata
│  Vector DB      │
└─────────────────┘
```

### 6. LLM Service

**Location**: `/backend/llm_service.py`

**Responsibilities**:
- Interface with LLM providers (Gemini, Ollama)
- Generate responses from prompts
- Create RAG-optimized prompts
- Handle different LLM configurations

**Supported LLMs**:
- **Gemini Pro**: Google's cloud LLM (via API)
- **Gemma 3:4b**: Local LLM (via Ollama)

**Prompt Engineering**:

The service creates specialized prompts that:
1. Provide relevant context from transcripts
2. Include source metadata and timestamps
3. Instruct the LLM to ground answers in context
4. Prevent hallucination
5. Encourage citation of sources

## Data Flow

### Adding a Video

```
1. User submits YouTube URL
   ↓
2. Extract video ID
   ↓
3. Fetch metadata from YouTube API
   ↓
4. Download transcript/captions
   ↓
5. Split transcript into chunks
   ↓
6. Create embeddings for each chunk
   ↓
7. Store embeddings + metadata in vector DB
   ↓
8. Save metadata to disk
   ↓
9. Return success response
```

### Asking a Question

```
1. User submits question
   ↓
2. Convert question to embedding
   ↓
3. Search vector DB for similar chunks
   ↓
4. Retrieve top-K most relevant chunks
   ↓
5. Build context prompt with chunks
   ↓
6. Send prompt to LLM
   ↓
7. LLM generates grounded answer
   ↓
8. Create citations from retrieved chunks
   ↓
9. Return answer + citations + metadata
```

## Configuration

### Environment Variables

All configuration is managed through environment variables (`.env` file):

**Required**:
- `YOUTUBE_API_KEY`: YouTube Data API v3 key
- `GEMINI_API_KEY`: Gemini API key (if not using local LLM)

**Optional**:
- `USE_LOCAL_LLM`: Use Ollama instead of Gemini
- `VECTOR_DB`: Choice of vector database
- `CHUNK_SIZE`: Text chunk size
- `CHUNK_OVERLAP`: Overlap between chunks
- `TOP_K_RESULTS`: Number of chunks to retrieve
- `TEMPERATURE`: LLM temperature

### RAG Parameters

**Chunk Size** (`CHUNK_SIZE=1000`):
- Larger chunks: More context, but less precise
- Smaller chunks: More precise, but may miss context

**Chunk Overlap** (`CHUNK_OVERLAP=200`):
- Ensures important information at chunk boundaries isn't lost

**Top-K Results** (`TOP_K_RESULTS=5`):
- More results: Better coverage, but more noise
- Fewer results: More focused, but may miss relevant info

**Temperature** (`TEMPERATURE=0.3`):
- Lower: More deterministic, factual
- Higher: More creative, but risk of hallucination

## Scalability Considerations

### Current Limitations

1. **FAISS**: In-memory vector store, limited by RAM
2. **Single Server**: No horizontal scaling
3. **Synchronous Processing**: Video processing blocks API

### Scaling Strategies

**For Production**:

1. **Vector Database**:
   - Use Pinecone or Chroma Cloud for distributed storage
   - Enables horizontal scaling

2. **Async Processing**:
   - Use Celery + Redis for background video processing
   - Return immediately and notify when complete

3. **Caching**:
   - Cache frequent queries with Redis
   - Cache video metadata

4. **Load Balancing**:
   - Multiple API instances behind load balancer
   - Shared vector database

5. **CDN**:
   - Serve frontend from CDN
   - Cache static assets

## Security Considerations

1. **API Keys**: Never commit to version control
2. **CORS**: Restrict to specific origins in production
3. **Rate Limiting**: Add rate limiting to API endpoints
4. **Input Validation**: All inputs validated with Pydantic
5. **Authentication**: Add user authentication for production

## Performance Optimization

1. **Embedding Model**: Using lightweight `all-MiniLM-L6-v2`
2. **Chunking**: Optimized chunk size for balance
3. **Vector Search**: FAISS provides fast similarity search
4. **Async Operations**: FastAPI's async support
5. **Caching**: Vector store persisted to disk

## Future Enhancements

1. **Multi-Video Search**: Search across multiple videos simultaneously
2. **Playlist Support**: Index entire playlists at once
3. **Channel Indexing**: Index all videos from a channel
4. **Comments Integration**: Include video comments in context
5. **Live Chat**: Support for live stream chat
6. **Video Summarization**: Generate automatic summaries
7. **Semantic Search**: Improve search with semantic understanding
8. **User Accounts**: Save chat history and preferences
9. **Export**: Export conversations and citations
10. **Analytics**: Track popular questions and videos
