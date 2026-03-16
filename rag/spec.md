# RAG Demo Project Specification

## 1. Project Overview
This project demonstrates a **Retrieval-Augmented Generation (RAG)** system built with a microservices architecture. It allows users to query a knowledge base populated from documents, using LLMs to generate context-aware answers.

## 2. Architecture
The system follows a microservices architecture with two main services and a CLI tool:

### 2.1 Services
1.  **Chat Service (Port 8000)**
    -   **Role**: Handles user interaction (QA) and serves the Web UI.
    -   **Tech**: FastAPI, LangChain.
    -   **Frontend**: Single HTML file using React via CDN (No-Build).
    -   **Endpoints**:
        -   `POST /api/chat`: Accepts user query, performs RAG retrieval, and returns answer.
        -   `GET /`: Serves the static `index.html`.
        -   `GET /health`: Health check.
    
2.  **Scheduler Service (Port 8001)**
    -   **Role**: Manages Knowledge Base (KB) operations and background tasks.
    -   **Tech**: FastAPI, APScheduler.
    -   **Functionality**:
        -   Handles document ingestion requests.
        -   Performs background tasks for document parsing, chunking, and embedding.
        -   Manages SQLite metadata and Milvus vector data.
        -   Periodic maintenance (optional).

3.  **CLI Tool**
    -   **Role**: Command-line interface for administrative tasks.
    -   **Usage**: `python cli.py <command> [args]`
    -   **Commands**:
        -   `ingest <file_path>`: Trigger document ingestion (via Scheduler API or direct processing).
        -   `list`: List documents in the KB.
        -   `clear`: Clear the KB.

### 2.2 Data Flow
1.  **Ingestion**: 
    -   User runs CLI `ingest` -> Sends file/path to Scheduler Service.
    -   **Register Document**: Create record in `documents` table (status: `pending`).
    -   Scheduler parses document (PDF/EPUB/MD) -> Chunks text.
    -   **Store Chunks**: Chunks are stored in SQLite `chunks` table (status: `pending`) linked to `doc_id`.
    -   **Vectorization**: Background task reads `pending` chunks -> Generates Embeddings (Local/HF) -> Stores in Milvus.
    -   **Update Status**: Update `chunks` status to `indexed`. When all chunks done, update `documents` status to `indexed`.
2.  **Retrieval & Generation**:
    -   User asks question via Web UI (React CDN) -> Chat Service.
    -   Chat Service embeds query (Local/HF) -> Searches Milvus for relevant chunks.
    -   Chat Service constructs prompt with context -> Calls LLM (DeepSeek API).
    -   Returns response to User.

## 3. Tech Stack
-   **Language**: Python 3.10+
-   **Web Framework**: FastAPI, Uvicorn
-   **Frontend**: React (via CDN), Babel (standalone for JSX), TailwindCSS (via CDN)
-   **RAG Framework**: LangChain (Community, OpenAI, Milvus)
-   **Vector Database**: Milvus Lite (local file-based)
-   **Metadata Database**: SQLite (via SQLAlchemy)
-   **Task Scheduling**: APScheduler
-   **LLM Provider**: 
    -   Primary: DeepSeek (API)
    -   Alternative: OpenAI (`gpt-3.5-turbo`)
-   **Embedding Provider**:
    -   Primary: Local/HuggingFace (`sentence-transformers/all-MiniLM-L6-v2`)
    -   Alternative: OpenAI (`text-embedding-3-small`)
-   **Document Processing**: `unstructured`, `pypandoc`

## 4. Directory Structure
```
rag/
├── services/
│   ├── chat/           # Chat Service (Port 8000)
│   │   ├── main.py     # Entry point
│   │   ├── api.py      # API routes
│   │   └── ui/         # Frontend assets
│   └── scheduler/      # Scheduler Service (Port 8001)
│       ├── main.py     # Entry point
│       └── service.py  # Ingestion logic
├── core/               # Shared libraries
│   ├── config.py       # Configuration loading
│   ├── db.py           # Database connections (SQLite, Milvus)
│   ├── llm.py          # LLM & Embedding setup
│   └── storage.py      # File handling
├── cli.py              # CLI entry point
├── requirements.txt    # Project dependencies
├── .env.example        # Environment variables template
└── spec.md             # This file
```

## 5. Configuration (.env)
The system is configured via environment variables:

| Variable | Description | Default |
| :--- | :--- | :--- |
| `OPENAI_API_KEY` | DeepSeek/OpenAI API Key | Required |
| `MILVUS_URI` | Path to Milvus Lite database file | `./milvus_demo.db` |
| `SQLITE_URL` | Path to SQLite database file | `sqlite:///./metadata.db` |
| `LLM_BASE_URL` | LLM Base URL | `https://api.deepseek.com` |
| `LLM_MODEL` | LLM Model Name | `deepseek-chat` |
| `EMBEDDING_PROVIDER` | Embedding provider (`huggingface`, `openai`) | `huggingface` |
| `EMBEDDING_MODEL` | Embedding Model Name | `sentence-transformers/all-MiniLM-L6-v2` |

## 6. Database Schema (SQLite)

### DDL for Documents Table
```sql
CREATE TABLE documents (
    id VARCHAR(36) PRIMARY KEY, -- UUID
    filename VARCHAR(255) NOT NULL,
    file_path VARCHAR(512) NOT NULL,
    file_hash VARCHAR(64), -- MD5/SHA256 for duplicate detection
    status VARCHAR(20) DEFAULT 'pending', -- pending, processing, indexed, failed
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_documents_status ON documents(status);
CREATE INDEX idx_documents_hash ON documents(file_hash);
```

### DDL for Chunks Table
```sql
CREATE TABLE chunks (
    id VARCHAR(36) PRIMARY KEY, -- UUID
    doc_id VARCHAR(36) NOT NULL, -- Reference to documents.id
    content TEXT NOT NULL, -- Chunk text content
    metadata JSON, -- Original metadata (page number, source, etc.)
    token_count INTEGER, -- Number of tokens in chunk
    embedding_status VARCHAR(20) DEFAULT 'pending', -- pending, indexed, failed
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(doc_id) REFERENCES documents(id) ON DELETE CASCADE
);

CREATE INDEX idx_chunks_status ON chunks(embedding_status);
CREATE INDEX idx_chunks_doc_id ON chunks(doc_id);
```

## 7. API Specification

### Chat Service (8000)
-   **POST /chat**
    -   Request: `{ "query": "string", "history": [] }`
    -   Response: `{ "answer": "string", "sources": [] }`

### Scheduler Service (8001)
-   **POST /ingest**
    -   Request: `{ "file_path": "string" }`
    -   Response: `{ "task_id": "string", "status": "processing" }`
-   **GET /tasks/{task_id}**
    -   Response: `{ "status": "completed|failed|processing" }`

## 8. Development Plan
1.  **Setup**: Initialize project structure and dependencies.
2.  **Core**: Implement shared modules (Config, DB, LLM).
3.  **Database**: Initialize SQLite schema (Chunks table).
4.  **Scheduler**: Implement ingestion logic, SQLite storage, and background vectorization.
5.  **Chat**: Implement RAG pipeline (Local Embedding + DeepSeek LLM) and Web UI.
6.  **CLI**: Implement command-line tools.
7.  **Testing**: Verify ingestion and retrieval flows.
