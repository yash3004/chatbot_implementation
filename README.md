# RAG Chatbot

Simple RAG-based chatbot using Qdrant vector database and Gemini LLM.

## Quick Start

1. **Install Dependencies:**
```bash
pip install flit
flit install
```

2. **Setup Environment:**
```bash
export GEMINI_API_KEY="your-gemini-api-key"
```

3. **Start Qdrant:**
```bash
docker run -p 6333:6333 qdrant/qdrant
```

4. **Run Server:**
```bash
chatbot
```

5. **Upload Documents:**
```bash
curl -X POST "http://localhost:8000/documents/upload" \
  -F "file=@your-document.pdf"
```

6. **Chat:**
Open WebSocket connection to `ws://localhost:8000/chat/ws`

## Features

- PDF document upload and processing
- Vector-based document search
- Real-time chat via WebSocket
- Chat history management
- Health monitoring endpoints
- Cloud-ready configuration

## Documentation

See [IMPLEMENTATION.md](IMPLEMENTATION.md) for detailed API documentation and deployment guide.

## Configuration

Edit `config.yaml` or use environment variables:
- `GEMINI_API_KEY`: Your Gemini API key
- `QDRANT_HOST`: Qdrant server host (default: localhost)
- `QDRANT_PORT`: Qdrant server port (default: 6333)