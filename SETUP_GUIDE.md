# YouTube RAG Chatbot - Setup Guide

This guide will walk you through setting up the YouTube RAG Chatbot from scratch.

## Prerequisites

Before you begin, ensure you have the following installed:

- **Python 3.9 or higher**: [Download Python](https://www.python.org/downloads/)
- **Node.js 16 or higher**: [Download Node.js](https://nodejs.org/)
- **Git**: [Download Git](https://git-scm.com/downloads)
- (Optional) **Ollama**: For local LLM support [Download Ollama](https://ollama.ai)

## Step 1: Get API Keys

### YouTube Data API v3

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the **YouTube Data API v3**
4. Go to **Credentials** → **Create Credentials** → **API Key**
5. Copy your API key

### Gemini API

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Click **Get API Key**
3. Create a new API key or use an existing one
4. Copy your API key

## Step 2: Backend Setup

### 1. Navigate to backend directory

```bash
cd backend
```

### 2. Create virtual environment

```bash
python -m venv venv
```

### 3. Activate virtual environment

**On macOS/Linux:**
```bash
source venv/bin/activate
```

**On Windows:**
```bash
venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the `backend` directory:

```bash
cp .env.example .env
```

Edit `.env` and add your API keys:

```env
YOUTUBE_API_KEY=your_youtube_api_key_here
GEMINI_API_KEY=your_gemini_api_key_here
```

### 6. Test the backend

```bash
python main.py
```

The API should now be running at `http://localhost:8000`

Visit `http://localhost:8000/docs` to see the API documentation.

## Step 3: Frontend Setup

### 1. Navigate to frontend directory

Open a new terminal and navigate to the frontend directory:

```bash
cd frontend
```

### 2. Install dependencies

```bash
npm install
```

### 3. Start development server

```bash
npm run dev
```

The frontend should now be running at `http://localhost:5173`

## Step 4: Using the Application

### 1. Add a YouTube Video

1. Open `http://localhost:5173` in your browser
2. In the **Video Library** section, paste a YouTube URL
3. Click the **+** button to add the video
4. Wait for the video to be processed (this may take a minute)

### 2. Ask Questions

1. Once the video is indexed, type a question in the chat input
2. Press Enter or click the Send button
3. The AI will respond with an answer and citations with timestamps

### 3. View Citations

- Click on any timestamp link to jump to that exact moment in the YouTube video
- Citations show the exact source of information used in the answer

## Optional: Local LLM with Ollama

If you want to use a local LLM instead of Gemini API:

### 1. Install Ollama

Download and install from [ollama.ai](https://ollama.ai)

### 2. Pull the Gemma model

```bash
ollama pull gemma:4b
```

### 3. Update .env

```env
USE_LOCAL_LLM=true
LOCAL_LLM_MODEL=gemma:4b
OLLAMA_BASE_URL=http://localhost:11434
```

### 4. Restart the backend

```bash
python main.py
```

## Troubleshooting

### Backend Issues

**Error: "No module named 'X'"**
- Make sure you activated the virtual environment
- Run `pip install -r requirements.txt` again

**Error: "YouTube API key not configured"**
- Check that your `.env` file exists in the `backend` directory
- Verify that `YOUTUBE_API_KEY` is set correctly

**Error: "Transcripts are disabled for video"**
- Some videos don't have captions available
- Try a different video that has captions enabled

### Frontend Issues

**Error: "Cannot connect to backend"**
- Make sure the backend is running on port 8000
- Check that there are no firewall issues

**Blank page or errors in console**
- Run `npm install` again
- Clear browser cache and reload

### Performance Issues

**Slow response times**
- Consider using a local LLM with Ollama for faster responses
- Reduce `TOP_K_RESULTS` in `.env` to retrieve fewer chunks
- Use a faster embedding model

## Advanced Configuration

### Vector Database Options

The default vector database is FAISS (local). You can also use:

**Chroma:**
```env
VECTOR_DB=chroma
```

**Pinecone (requires API key):**
```env
VECTOR_DB=pinecone
PINECONE_API_KEY=your_pinecone_api_key
PINECONE_ENVIRONMENT=your_environment
PINECONE_INDEX_NAME=youtube-rag
```

### RAG Parameters

Adjust these in `.env` for better results:

```env
CHUNK_SIZE=1000          # Size of text chunks
CHUNK_OVERLAP=200        # Overlap between chunks
TOP_K_RESULTS=5          # Number of chunks to retrieve
TEMPERATURE=0.3          # LLM temperature (0-1)
```

## Production Deployment

For production deployment:

1. **Backend**: Deploy to a cloud service (AWS, GCP, Azure, Railway, etc.)
2. **Frontend**: Build and deploy to Vercel, Netlify, or similar
3. **Environment Variables**: Set all required environment variables in your hosting platform
4. **CORS**: Update CORS settings in `main.py` to only allow your frontend domain
5. **Vector Database**: Consider using Pinecone or Chroma Cloud for production

## Support

If you encounter any issues:

1. Check the logs in the terminal
2. Verify all API keys are correct
3. Ensure all dependencies are installed
4. Try with a different YouTube video

## Next Steps

- Add multiple videos to build a knowledge base
- Experiment with different questions
- Try different LLM models
- Customize the UI to your liking

Happy chatting! 🎉
