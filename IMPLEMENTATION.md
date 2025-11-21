# RAG Chatbot Implementation

## What I have Built

A straightforward RAG chatbot that actually works. Here's what's under the hood:

- **Qdrant** - stores document chunks as vectors
- **Gemini** - generates responses (pretty good at it too)
- **Gemini Embeddings** - converts text to embeddings (free API)
- **FastAPI** - handles the web stuff and WebSockets
- **Flit** - because setuptools is... complicated

### How Dependencies Work

We use FastAPI's dependency injection - sounds fancy but it's just a clean way to share services:

```python
# Keep one instance of expensive stuff
_embedding_service = None
_vector_store = None
_llm_service = None

# FastAPI calls this when needed
def get_embedding_service() -> EmbeddingService:
    global _embedding_service
    if _embedding_service is None:
        config = get_config()
        _embedding_service = EmbeddingService(config.embedding.model)
    return _embedding_service

# Just add it to your endpoint
@router.post("/upload")
async def upload_document(
    embedding_service: EmbeddingService = Depends(get_embedding_service),
    vector_store: VectorStore = Depends(get_vector_store)
):
    # boom, services are ready to use
```

**Why this approach:**

- Services load only when first needed
- One instance shared across requests (saves memory)
- Easy to swap out for different implementations
- Code stays clean and readable

## API Endpoints

### Document Management

#### POST /documents/upload

Upload PDF documents for RAG context.

**Request:**

```bash
curl -X POST "http://localhost:8000/documents/upload" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@document.pdf"
```

**Response:**

```json
{
  "message": "Document uploaded successfully",
  "filename": "document.pdf",
  "chunks_processed": 25
}
```

#### GET /documents/list

List all uploaded documents.

**Response:**

```json
[
  {
    "doc_id": "document.pdf",
    "filename": "document.pdf",
    "chunks_count": 25,
    "uploaded_at": "2024-01-01T12:00:00"
  }
]
```

#### GET /documents/status

Check vector database status.

**Response:**

```json
{
  "collection_name": "documents",
  "points_count": 150,
  "status": "healthy"
}
```

### Chat Interface

#### GET /chat/history

Get user's chat history.

**Parameters:**

- `user_id` (query): User identifier (default: "default_user")

**Response:**

```json
[
  {
    "chat_id": "uuid-here",
    "created_at": "2024-01-01T12:00:00",
    "updated_at": "2024-01-01T12:30:00",
    "message_count": 6
  }
]
```

#### WebSocket /chat/ws

Real-time chat interface.

**Parameters:**

- `chat_id` (query, optional): Existing chat ID
- `user_id` (query): User identifier (default: "default_user")

**Message Format:**

```json
// Send
{"message": "What is the main topic of the document?"}

// Receive
{
  "role": "assistant",
  "content": "Based on the uploaded documents...",
  "timestamp": "2024-01-01T12:00:00"
}
```

### Health Checks

#### GET /

Root endpoint status.

#### GET /health

Overall service health.

#### GET /chat/health

Chat service health.

## Configuration

### Environment Variables

```bash
export GEMINI_API_KEY="your-gemini-api-key"
export QDRANT_HOST="localhost"  # optional
export QDRANT_PORT="6333"       # optional
```

### config.yaml

```yaml
gemini:
  api_key: ${GEMINI_API_KEY}
  model: gemini-1.5-flash

qdrant:
  host: ${QDRANT_HOST:localhost}
  port: ${QDRANT_PORT:6333}
  collection_name: documents
  vector_size: 768

embedding:
  model: all-MiniLM-L6-v2
  chunk_size: 500
  chunk_overlap: 50

fastapi:
  host: 0.0.0.0
  port: 8000
  workers: 1
```

## Cloud Deployment

### Docker Setup

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY . .

RUN pip install flit
RUN flit install

EXPOSE 8000
CMD ["chatbot"]
```

### Kubernetes Deployment

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: rag-chatbot
spec:
  replicas: 3
  selector:
    matchLabels:
      app: rag-chatbot
  template:
    metadata:
      labels:
        app: rag-chatbot
    spec:
      containers:
        - name: chatbot
          image: rag-chatbot:latest
          ports:
            - containerPort: 8000
          env:
            - name: GEMINI_API_KEY
              valueFrom:
                secretKeyRef:
                  name: api-keys
                  key: gemini-key
            - name: QDRANT_HOST
              value: "qdrant-service"
```

### Cloud Benefits

- **Stateless**: In-memory storage can be replaced with Redis/DB
- **Scalable**: Multiple replicas with load balancer
- **Configurable**: Environment-based configuration
- **Health Checks**: Built-in endpoints for monitoring
- **Container Ready**: Simple Docker deployment

## Package Management with Flit

### Installation

```bash
pip install flit
flit install
```

### Development

```bash
flit install --symlink  # Development mode
```

### Building

```bash
flit build  # Creates wheel/sdist
```

### Publishing

```bash
flit publish  # To PyPI
```

## Usage Example

1. **Start Qdrant:**

```bash
docker run -p 6333:6333 qdrant/qdrant
```

2. **Set API Key:**

```bash
export GEMINI_API_KEY="your-key"
```

3. **Run Server:**

```bash
chatbot
```

4. **Upload Document:**

```bash
curl -X POST "http://localhost:8000/documents/upload" \
  -F "file=@document.pdf"
```

5. **Chat via WebSocket:**

```javascript
const ws = new WebSocket("ws://localhost:8000/chat/ws?user_id=user1");
ws.send(JSON.stringify({ message: "What's in the document?" }));
```

## How Services Are Organized

### Main Services (dependencies.py)

```python
# All the heavy lifting services live here
from .services import EmbeddingService, VectorStore, LLMService

def get_embedding_service() -> EmbeddingService:
    # Sets up Gemini embedding API once

def get_vector_store() -> VectorStore:
    # Connects to Qdrant, creates collection if needed

def get_llm_service() -> LLMService:
    # Sets up Gemini with your API key
```

### Storage Services

```python
# chat/dependencies.py - chat history stuff
def get_chat_db() -> ChatDB:
    # Simple in-memory storage (works fine for demos)

# doc_uploader/dependencies.py - document tracking
def get_doc_db() -> DocumentDB:
    # Keeps track of what PDFs you've uploaded
```

### Real Usage Example

```python
@router.websocket("/ws")
async def chat_websocket(
    websocket: WebSocket,
    chat_db: ChatDB = Depends(get_chat_db),
    embedding_service: EmbeddingService = Depends(get_embedding_service),
    vector_store: VectorStore = Depends(get_vector_store),
    llm_service: LLMService = Depends(get_llm_service)
):
    # FastAPI handles all the dependency magic
    # Your services are ready to go
```

## System Diagrams

### Architecture Flow

```
User → FastAPI → [Chat/Upload] → Services → [Qdrant/Gemini]
                     ↓
                 Dependencies
                     ↓
              [ChatDB/DocDB]
```

### Request Flow

```
1. PDF Upload:
   Client → /documents/upload → DocumentProcessor → EmbeddingService → VectorStore

2. Chat Message:
   WebSocket → ChatDB → EmbeddingService → VectorStore → LLMService → Response
```

### Component Dependencies

```
server.py
├── chat/app.py
│   ├── chat_db.py (ChatDB)
│   └── dependencies.py (get_chat_db)
├── doc_uploader/app.py
│   ├── doc_db.py (DocumentDB)
│   └── dependencies.py (get_doc_db)
└── dependencies.py
    ├── services.py (EmbeddingService, VectorStore, LLMService)
    └── config.py (Config)
```

## API Specification

### OpenAPI Schema

```yaml
openapi: 3.0.0
info:
  title: RAG Chatbot API
  version: 1.0.0

paths:
  /documents/upload:
    post:
      summary: Upload PDF document
      requestBody:
        content:
          multipart/form-data:
            schema:
              type: object
              properties:
                file:
                  type: string
                  format: binary
      responses:
        200:
          description: Upload successful
          content:
            application/json:
              schema:
                type: object
                properties:
                  message: { type: string }
                  filename: { type: string }
                  chunks_processed: { type: integer }

  /chat/ws:
    get:
      summary: WebSocket chat endpoint
      parameters:
        - name: user_id
          in: query
          schema: { type: string, default: "default_user" }
        - name: chat_id
          in: query
          schema: { type: string }
```

### WebSocket Protocol

```json
// Client sends:
{"message": "What's in the document?"}

// Server responds:
{
  "role": "assistant",
  "content": "Based on the document...",
  "timestamp": "2024-01-01T12:00:00"
}
```

## Data Schema

### Chat Message Schema

```python
class ChatMessage:
    role: str          # "user" | "assistant"
    content: str       # Message text
    timestamp: str     # ISO format
    metadata: dict     # Optional extra data
```

### Document Schema

```python
class Document:
    doc_id: str        # Filename-based ID
    filename: str      # Original filename
    chunks_count: int  # Number of text chunks
    uploaded_at: str   # ISO timestamp
    metadata: dict     # File info
```

### Vector Point Schema

```python
class VectorPoint:
    id: str           # UUID
    vector: List[float]  # 768-dim embedding
    payload: {
        "text": str,      # Chunk text
        "filename": str,  # Source file
        "chunk_id": int   # Chunk number
    }
```

### Configuration Schema

```yaml
gemini:
  api_key: string # Required
  model: string # Default: gemini-1.5-flash

qdrant:
  host: string # Default: localhost
  port: integer # Default: 6333
  collection_name: string # Default: documents
  vector_size: integer # Default: 768

embedding:
  model: string # Default: models/embedding-001
  chunk_size: integer # Default: 500
  chunk_overlap: integer # Default: 50
```

## Design Rationale

### Why These Choices?

**FastAPI over Flask:**

- Built-in WebSocket support
- Automatic API docs
- Type hints everywhere
- Dependency injection system

**Qdrant over Pinecone:**

- Self-hosted (no API limits)
- Docker-friendly
- Good performance for small datasets
- Free to use

**Gemini Embeddings over OpenAI:**

- Free tier available
- Good quality embeddings
- Same API as LLM (simpler setup)
- Consistent with rest of stack

**In-Memory Storage:**

- Simple for demos
- Fast access
- Easy to replace later
- No database setup needed

**Global Singletons:**

- Expensive models loaded once
- Shared across requests
- Memory efficient
- Simple to understand

### Trade-offs Made

**Simplicity vs Features:**

- Chose basic auth (user_id param) over JWT
- In-memory storage vs persistent DB
- Direct service calls vs event queues

**Performance vs Complexity:**

- Synchronous processing vs async queues
- Single embedding model vs multiple
- Simple chunking vs smart splitting

**Development vs Production:**

- Global variables vs proper DI container
- Basic error handling vs comprehensive logging
- File-based config vs service discovery

## What Makes This Good

- **Actually Simple**: No framework bloat, just what you need
- **Pretty Fast**: Direct service calls, no middleware maze
- **Scales OK**: Stateless design, can run multiple instances
- **Easy Config**: YAML file + environment variables
- **Cloud Ready**: Health checks, proper error handling
- **Dependency Injection**: Clean code that doesn't hurt your brain
