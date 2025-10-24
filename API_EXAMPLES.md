# API Examples

This document provides examples of how to interact with the YouTube RAG Chatbot API.

## Base URL

```
http://localhost:8000
```

## Authentication

Currently, no authentication is required. For production, implement API key or OAuth authentication.

## Endpoints

### 1. Health Check

Check if the API is running and get system status.

**Request:**
```bash
curl http://localhost:8000/health
```

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00.000Z",
  "vector_db": "faiss",
  "llm_provider": "gemini-pro",
  "videos_indexed": 5
}
```

---

### 2. Add Video

Add a YouTube video to the knowledge base.

**Request:**
```bash
curl -X POST http://localhost:8000/videos/add \
  -H "Content-Type: application/json" \
  -d '{
    "video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
  }'
```

**Response (Success):**
```json
{
  "success": true,
  "video_id": "dQw4w9WgXcQ",
  "message": "Video successfully indexed with 45 chunks",
  "metadata": {
    "video_id": "dQw4w9WgXcQ",
    "title": "Rick Astley - Never Gonna Give You Up",
    "description": "The official video for "Never Gonna Give You Up"...",
    "channel_title": "Rick Astley",
    "published_at": "2009-10-25T06:57:33Z",
    "duration": "PT3M33S",
    "view_count": 1234567890,
    "like_count": 12345678,
    "thumbnail_url": "https://i.ytimg.com/vi/dQw4w9WgXcQ/hqdefault.jpg"
  },
  "transcript_segments": 156
}
```

**Response (Error):**
```json
{
  "detail": "Transcripts are disabled for video: dQw4w9WgXcQ"
}
```

**Alternative formats:**
```bash
# Using video ID directly
curl -X POST http://localhost:8000/videos/add \
  -H "Content-Type: application/json" \
  -d '{"video_url": "dQw4w9WgXcQ"}'

# Using short URL
curl -X POST http://localhost:8000/videos/add \
  -H "Content-Type: application/json" \
  -d '{"video_url": "https://youtu.be/dQw4w9WgXcQ"}'
```

---

### 3. List Videos

Get all videos in the knowledge base.

**Request:**
```bash
curl http://localhost:8000/videos
```

**Response:**
```json
{
  "videos": [
    {
      "video_id": "dQw4w9WgXcQ",
      "title": "Rick Astley - Never Gonna Give You Up",
      "description": "The official video...",
      "channel_title": "Rick Astley",
      "published_at": "2009-10-25T06:57:33Z",
      "duration": "PT3M33S",
      "view_count": 1234567890,
      "like_count": 12345678,
      "thumbnail_url": "https://i.ytimg.com/vi/dQw4w9WgXcQ/hqdefault.jpg"
    }
  ],
  "total": 1
}
```

---

### 4. Chat (Ask Question)

Ask a question about indexed videos.

**Request:**
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is the main message of the video?"
  }'
```

**Response:**
```json
{
  "answer": "Based on the transcript, the main message is about commitment and loyalty. The song emphasizes never giving up on someone, never letting them down, and always being there for them. It's a promise of unwavering support and dedication.",
  "citations": [
    {
      "text": "Never gonna give you up, never gonna let you down, never gonna run around and desert you...",
      "timestamp": 45.2,
      "video_id": "dQw4w9WgXcQ",
      "video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=45s",
      "formatted_time": "0:45"
    },
    {
      "text": "We've known each other for so long, your heart's been aching but you're too shy to say it...",
      "timestamp": 12.5,
      "video_id": "dQw4w9WgXcQ",
      "video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=12s",
      "formatted_time": "0:12"
    }
  ],
  "sources_used": 1,
  "processing_time": 2.34
}
```

**Request with specific video filter:**
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is discussed in the video?",
    "video_ids": ["dQw4w9WgXcQ", "abc123def45"]
  }'
```

---

### 5. Get Configuration

Get current system configuration (non-sensitive values).

**Request:**
```bash
curl http://localhost:8000/config
```

**Response:**
```json
{
  "vector_db": "faiss",
  "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
  "chunk_size": 1000,
  "chunk_overlap": 200,
  "top_k_results": 5,
  "temperature": 0.3,
  "llm_provider": "gemini-pro",
  "youtube_api_configured": true,
  "gemini_api_configured": true,
  "local_llm_enabled": false
}
```

---

## Python Examples

### Using `requests` library

```python
import requests

BASE_URL = "http://localhost:8000"

# Add a video
def add_video(video_url):
    response = requests.post(
        f"{BASE_URL}/videos/add",
        json={"video_url": video_url}
    )
    return response.json()

# List videos
def list_videos():
    response = requests.get(f"{BASE_URL}/videos")
    return response.json()

# Ask a question
def ask_question(question, video_ids=None):
    payload = {"question": question}
    if video_ids:
        payload["video_ids"] = video_ids
    
    response = requests.post(
        f"{BASE_URL}/chat",
        json=payload
    )
    return response.json()

# Example usage
if __name__ == "__main__":
    # Add a video
    result = add_video("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
    print(f"Added video: {result['video_id']}")
    
    # Ask a question
    answer = ask_question("What is the main topic?")
    print(f"Answer: {answer['answer']}")
    
    # Print citations
    for citation in answer['citations']:
        print(f"- [{citation['formatted_time']}] {citation['text'][:100]}...")
```

---

## JavaScript Examples

### Using `fetch` API

```javascript
const BASE_URL = 'http://localhost:8000';

// Add a video
async function addVideo(videoUrl) {
  const response = await fetch(`${BASE_URL}/videos/add`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ video_url: videoUrl }),
  });
  return response.json();
}

// List videos
async function listVideos() {
  const response = await fetch(`${BASE_URL}/videos`);
  return response.json();
}

// Ask a question
async function askQuestion(question, videoIds = null) {
  const payload = { question };
  if (videoIds) {
    payload.video_ids = videoIds;
  }
  
  const response = await fetch(`${BASE_URL}/chat`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(payload),
  });
  return response.json();
}

// Example usage
(async () => {
  // Add a video
  const result = await addVideo('https://www.youtube.com/watch?v=dQw4w9WgXcQ');
  console.log(`Added video: ${result.video_id}`);
  
  // Ask a question
  const answer = await askQuestion('What is the main topic?');
  console.log(`Answer: ${answer.answer}`);
  
  // Print citations
  answer.citations.forEach(citation => {
    console.log(`- [${citation.formatted_time}] ${citation.text.substring(0, 100)}...`);
  });
})();
```

---

## Error Handling

### Common Error Responses

**400 Bad Request:**
```json
{
  "detail": "Invalid YouTube URL or video ID: invalid_url"
}
```

**404 Not Found:**
```json
{
  "detail": "Video not found: abc123"
}
```

**500 Internal Server Error:**
```json
{
  "detail": "Internal server error: Connection timeout"
}
```

### Error Handling Example (Python)

```python
import requests

def add_video_safe(video_url):
    try:
        response = requests.post(
            f"{BASE_URL}/videos/add",
            json={"video_url": video_url}
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 400:
            print(f"Invalid video URL: {e.response.json()['detail']}")
        elif e.response.status_code == 500:
            print(f"Server error: {e.response.json()['detail']}")
        else:
            print(f"HTTP error: {e}")
        return None
    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}")
        return None
```

---

## Rate Limiting

Currently, there is no rate limiting. For production:

- Implement rate limiting per IP or API key
- Recommended: 100 requests per minute per user
- Video indexing: 10 videos per hour per user

---

## Best Practices

1. **Check health before operations**: Always verify the API is healthy
2. **Handle errors gracefully**: Implement proper error handling
3. **Cache video list**: Don't fetch video list on every request
4. **Validate URLs client-side**: Check URL format before sending
5. **Show progress**: Video indexing can take time, show loading states
6. **Retry logic**: Implement exponential backoff for failed requests
7. **Timeout**: Set reasonable timeouts (30s for video add, 10s for chat)

---

## Postman Collection

Import this collection into Postman:

```json
{
  "info": {
    "name": "YouTube RAG Chatbot",
    "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
  },
  "item": [
    {
      "name": "Health Check",
      "request": {
        "method": "GET",
        "header": [],
        "url": {
          "raw": "http://localhost:8000/health",
          "protocol": "http",
          "host": ["localhost"],
          "port": "8000",
          "path": ["health"]
        }
      }
    },
    {
      "name": "Add Video",
      "request": {
        "method": "POST",
        "header": [
          {
            "key": "Content-Type",
            "value": "application/json"
          }
        ],
        "body": {
          "mode": "raw",
          "raw": "{\n  \"video_url\": \"https://www.youtube.com/watch?v=dQw4w9WgXcQ\"\n}"
        },
        "url": {
          "raw": "http://localhost:8000/videos/add",
          "protocol": "http",
          "host": ["localhost"],
          "port": "8000",
          "path": ["videos", "add"]
        }
      }
    },
    {
      "name": "List Videos",
      "request": {
        "method": "GET",
        "header": [],
        "url": {
          "raw": "http://localhost:8000/videos",
          "protocol": "http",
          "host": ["localhost"],
          "port": "8000",
          "path": ["videos"]
        }
      }
    },
    {
      "name": "Chat",
      "request": {
        "method": "POST",
        "header": [
          {
            "key": "Content-Type",
            "value": "application/json"
          }
        ],
        "body": {
          "mode": "raw",
          "raw": "{\n  \"question\": \"What is the main topic?\"\n}"
        },
        "url": {
          "raw": "http://localhost:8000/chat",
          "protocol": "http",
          "host": ["localhost"],
          "port": "8000",
          "path": ["chat"]
        }
      }
    }
  ]
}
```
