# YouTube RAG Chatbot 🎥🤖

An AI chatbot that understands YouTube videos by reading their captions/transcripts and answering user questions with high accuracy using Advanced Retrieval-Augmented Generation (RAG).

## 🎯 Features

- **YouTube Integration**: Fetch video metadata, captions (SRT/VTT), and auto-captions
- **RAG Pipeline**: Advanced retrieval with LangChain, vector embeddings, and grounded responses
- **Accurate Citations**: Every answer includes timestamps and links back to exact video moments
- **Multi-Video Support**: Query across multiple videos, playlists, or channels
- **Low Latency**: Optimized retrieval and response generation

## 🧰 Tech Stack

- **Backend**: Python, FastAPI
- **Frontend**: Vue.js 3 (Composition API)
- **RAG Framework**: LangChain
- **Vector Database**: FAISS (local), Chroma, or Pinecone
- **LLM**: Gemini API / Gemma 3:4b (local via Ollama)
- **YouTube API**: YouTube Data API v3

## 📦 Installation

### Prerequisites

- Python 3.9+
- Node.js 16+
- (Optional) Ollama for local Gemma model

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Frontend Setup

```bash
cd frontend
npm install
```

## 🔑 Configuration

Create a `.env` file in the `backend` directory:

```env
# YouTube Data API v3
YOUTUBE_API_KEY=your_youtube_api_key_here

# Gemini API (Google AI Studio)
GEMINI_API_KEY=your_gemini_api_key_here

# Optional: For local Gemma model via Ollama
USE_LOCAL_LLM=false
LOCAL_LLM_MODEL=gemma:4b

# Vector Database (faiss, chroma, pinecone)
VECTOR_DB=faiss

# Optional: Pinecone configuration
PINECONE_API_KEY=your_pinecone_api_key
PINECONE_ENVIRONMENT=your_environment
PINECONE_INDEX_NAME=youtube-rag

# Server Configuration
HOST=0.0.0.0
PORT=8000
```

## 🚀 Running the Application

### Start Backend

```bash
cd backend
source venv/bin/activate
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Start Frontend

```bash
cd frontend
npm run dev
```

Access the application at `http://localhost:5173`

## 📖 API Documentation

Once the backend is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## 🔧 Usage

1. **Add a Video**: Enter a YouTube URL or video ID
2. **Process Transcript**: The system will fetch and embed the video transcript
3. **Ask Questions**: Chat with the video content
4. **Get Citations**: Receive answers with exact timestamps

## 🏗️ Project Structure

```
youtube-rag-chatbot/
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── config.py               # Configuration management
│   ├── models.py               # Pydantic models
│   ├── youtube_service.py      # YouTube API integration
│   ├── rag_pipeline.py         # RAG implementation
│   ├── vector_store.py         # Vector database management
│   ├── llm_service.py          # LLM integration
│   └── requirements.txt        # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── components/         # Vue components
│   │   ├── views/              # Page views
│   │   ├── services/           # API services
│   │   └── App.vue             # Root component
│   ├── package.json
│   └── vite.config.js
└── README.md
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

MIT License
