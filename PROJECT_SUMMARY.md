# YouTube RAG Chatbot - Project Summary

## 📋 Overview

A production-ready AI chatbot that understands YouTube videos by reading their transcripts and answering questions with high accuracy using Advanced Retrieval-Augmented Generation (RAG). Every answer is grounded in real video content with citations and timestamps.

## 🎯 Project Goals Achieved

✅ **YouTube Integration**: Fetch video metadata, captions, and transcripts  
✅ **RAG Pipeline**: LangChain-based retrieval with vector embeddings  
✅ **Accurate Citations**: Every answer includes exact timestamps  
✅ **Low Latency**: Optimized for fast responses  
✅ **Modern UI**: Beautiful Vue.js interface with Tailwind CSS  
✅ **Flexible LLM**: Support for Gemini API and local Gemma model  
✅ **Multiple Vector DBs**: FAISS, Chroma, and Pinecone support  

## 📁 Project Structure

```
youtube-rag-chatbot/
├── backend/                      # Python FastAPI backend
│   ├── main.py                   # FastAPI application & routes
│   ├── config.py                 # Configuration management
│   ├── models.py                 # Pydantic data models
│   ├── youtube_service.py        # YouTube API integration
│   ├── rag_pipeline.py           # RAG implementation
│   ├── vector_store.py           # Vector database management
│   ├── llm_service.py            # LLM integration (Gemini/Gemma)
│   ├── requirements.txt          # Python dependencies
│   ├── .env.example              # Environment variables template
│   └── .env                      # Your API keys (create this)
│
├── frontend/                     # Vue.js frontend
│   ├── src/
│   │   ├── App.vue               # Main application
│   │   ├── components/
│   │   │   ├── VideoManager.vue  # Video library UI
│   │   │   └── ChatInterface.vue # Chat UI
│   │   ├── services/
│   │   │   └── api.js            # API client
│   │   ├── main.js               # Vue entry point
│   │   └── style.css             # Global styles
│   ├── package.json              # Node dependencies
│   ├── vite.config.js            # Vite configuration
│   ├── tailwind.config.js        # Tailwind CSS config
│   └── index.html                # HTML entry point
│
├── README.md                     # Main documentation
├── SETUP_GUIDE.md                # Detailed setup instructions
├── ARCHITECTURE.md               # System architecture docs
├── API_EXAMPLES.md               # API usage examples
├── TROUBLESHOOTING.md            # Common issues & solutions
├── FEATURES.md                   # Feature documentation
├── .gitignore                    # Git ignore rules
└── start.sh                      # Quick start script
```

## 🛠️ Technology Stack

### Backend
- **Framework**: FastAPI (Python)
- **RAG**: LangChain
- **Vector DB**: FAISS (default), Chroma, Pinecone
- **Embeddings**: HuggingFace Sentence Transformers
- **LLM**: Google Gemini Pro / Gemma 3:4b (Ollama)
- **YouTube**: YouTube Data API v3, youtube-transcript-api

### Frontend
- **Framework**: Vue.js 3 (Composition API)
- **Build Tool**: Vite
- **Styling**: Tailwind CSS
- **Icons**: Lucide Vue
- **HTTP Client**: Axios

### Infrastructure
- **Vector Store**: FAISS (local), Chroma (persistent), Pinecone (cloud)
- **Embeddings**: sentence-transformers/all-MiniLM-L6-v2
- **API Docs**: OpenAPI/Swagger (auto-generated)

## 🚀 Quick Start

### 1. Prerequisites
- Python 3.9+
- Node.js 16+
- YouTube Data API key
- Gemini API key (or Ollama for local LLM)

### 2. Setup Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Create .env file
cp .env.example .env
# Edit .env and add your API keys

# Start backend
python main.py
```

Backend runs at: `http://localhost:8000`

### 3. Setup Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at: `http://localhost:5173`

### 4. Get API Keys

**YouTube Data API v3:**
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create project → Enable YouTube Data API v3
3. Create API key

**Gemini API:**
1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create API key

Add both keys to `backend/.env`:
```env
YOUTUBE_API_KEY=your_youtube_api_key_here
GEMINI_API_KEY=your_gemini_api_key_here
```

## 📖 Key Features

### 1. Video Management
- Add YouTube videos by URL or ID
- View indexed videos with thumbnails
- Display video metadata (views, likes, channel)
- Real-time processing feedback

### 2. RAG-Powered Chat
- Ask natural language questions
- Get accurate answers with citations
- Clickable timestamps to video moments
- Multi-video search capability

### 3. Citation System
- Every answer includes sources
- Exact timestamps for verification
- Direct links to video moments
- Excerpt from transcript

### 4. Flexible Configuration
- Choose vector database (FAISS/Chroma/Pinecone)
- Use cloud or local LLM
- Adjust RAG parameters
- Configure chunk sizes and retrieval

## 🔧 Configuration

Key settings in `backend/.env`:

```env
# Required
YOUTUBE_API_KEY=your_key
GEMINI_API_KEY=your_key

# Optional - Vector Database
VECTOR_DB=faiss  # or chroma, pinecone

# Optional - Local LLM
USE_LOCAL_LLM=false
LOCAL_LLM_MODEL=gemma:4b

# Optional - RAG Parameters
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
TOP_K_RESULTS=5
TEMPERATURE=0.3
```

## 📊 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | System health check |
| `/videos/add` | POST | Add YouTube video |
| `/videos` | GET | List all videos |
| `/chat` | POST | Ask a question |
| `/config` | GET | Get configuration |

Full API docs: `http://localhost:8000/docs`

## 🎨 UI Features

- **Modern Design**: Clean, professional interface
- **Responsive**: Works on all screen sizes
- **Real-Time**: Live updates and feedback
- **Intuitive**: Easy to use, no learning curve
- **Accessible**: Keyboard shortcuts and clear labels

## 🔒 Security

- API keys stored in `.env` (not in code)
- Input validation with Pydantic
- CORS configuration
- Error handling without data leaks
- `.gitignore` prevents key commits

## 📈 Performance

- **Fast Embeddings**: Lightweight model (384 dimensions)
- **Efficient Search**: FAISS optimized for speed
- **Async API**: Non-blocking operations
- **Persistent Storage**: Vector store cached on disk
- **Configurable**: Adjust for your hardware

## 🧪 Testing

### Test Backend
```bash
curl http://localhost:8000/health
```

### Test Video Addition
```bash
curl -X POST http://localhost:8000/videos/add \
  -H "Content-Type: application/json" \
  -d '{"video_url": "https://youtube.com/watch?v=..."}'
```

### Test Chat
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the main topic?"}'
```

## 📚 Documentation

- **README.md**: Overview and quick start
- **SETUP_GUIDE.md**: Detailed installation guide
- **ARCHITECTURE.md**: System design and components
- **API_EXAMPLES.md**: API usage examples
- **TROUBLESHOOTING.md**: Common issues and fixes
- **FEATURES.md**: Complete feature list

## 🐛 Troubleshooting

Common issues:

1. **"Module not found"**: Activate virtual environment
2. **"API key not configured"**: Check `.env` file
3. **"Transcripts disabled"**: Video has no captions
4. **"Port in use"**: Kill process or use different port
5. **CORS errors**: Check backend CORS settings

See [TROUBLESHOOTING.md](TROUBLESHOOTING.md) for more.

## 🚀 Deployment

### Backend (Railway/Render/Heroku)
1. Push code to GitHub
2. Connect to deployment platform
3. Set environment variables
4. Deploy

### Frontend (Vercel/Netlify)
1. Build: `npm run build`
2. Deploy `dist/` folder
3. Set API URL environment variable

### Production Checklist
- [ ] Set production API keys
- [ ] Configure CORS for your domain
- [ ] Use Pinecone or Chroma Cloud
- [ ] Enable rate limiting
- [ ] Set up monitoring
- [ ] Configure CDN for frontend
- [ ] Enable HTTPS

## 🎯 Use Cases

- **Education**: Study video lectures, find specific topics
- **Research**: Analyze interviews, extract key information
- **Content Creation**: Research for scripts, find quotes
- **Business**: Analyze webinars, extract action items
- **Personal**: Remember information, organize knowledge

## 🔮 Future Enhancements

- [ ] Multi-video conversations
- [ ] Playlist indexing
- [ ] Channel-wide search
- [ ] Video summarization
- [ ] User authentication
- [ ] Chat history persistence
- [ ] Export functionality
- [ ] Analytics dashboard
- [ ] Comment integration
- [ ] Live chat support

## 📝 Notes

### API Key Placeholders
The project includes placeholder comments for API keys:
- `YOUTUBE_API_KEY`: Get from Google Cloud Console
- `GEMINI_API_KEY`: Get from Google AI Studio

You must add your own keys to use the application.

### Local LLM Option
For privacy or offline use, install Ollama:
```bash
# Install Ollama
brew install ollama  # macOS

# Pull model
ollama pull gemma:4b

# Update .env
USE_LOCAL_LLM=true
```

### Vector Database Choice
- **FAISS**: Best for development, small datasets
- **Chroma**: Good for medium datasets, persistent
- **Pinecone**: Best for production, large scale

## 🤝 Contributing

This is a complete, production-ready project. Feel free to:
- Add new features
- Improve documentation
- Fix bugs
- Optimize performance
- Add tests

## 📄 License

MIT License - Free to use and modify

## 🎉 Success Criteria

✅ All objectives met:
- YouTube integration working
- RAG pipeline implemented
- Citations with timestamps
- Low latency responses
- Modern UI/UX
- Comprehensive documentation
- Easy setup process
- Production-ready code

## 🏁 Getting Started

1. **Read**: [SETUP_GUIDE.md](SETUP_GUIDE.md)
2. **Setup**: Install dependencies and configure
3. **Run**: Start backend and frontend
4. **Test**: Add a video and ask questions
5. **Explore**: Check API docs and features
6. **Deploy**: Follow deployment guide for production

---

**Project Status**: ✅ Complete and Ready to Use

**Last Updated**: 2024

**Version**: 1.0.0
