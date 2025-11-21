# RAG Chatbot 2.0

A sophisticated chatbot system that answers student questions about school handbook, registration deadlines, and class requirements using Retrieval-Augmented Generation (RAG) with agentic chunking capabilities.

## Project Structure

```
├── backend/                 # Flask API server
│   ├── app/
│   │   ├── config.py       # Configuration settings
│   │   ├── retriever.py    # Retrieval logic
│   │   └── routes.py       # API endpoints
│   ├── requirements.txt    # Python dependencies
│   └── wsgi.py            # WSGI entry point
├── ingestion/              # Data ingestion and chunking pipeline
│   ├── notebooks/          # Jupyter notebooks for data processing
│   │   ├── 01_document_collection.ipynb
│   │   ├── 02_agentic_chunking.ipynb
│   │   └── data/           # Generated FAISS index and metadata
│   ├── data/
│   │   ├── raw data/       # Original source documents
│   │   ├── chunked/        # Processed chunks (CSV, JSONL)
│   │   └── test_questions.* # Test question sets
│   └── requirements.txt    # Python dependencies
└── README.md               # Project documentation
```

## Core Components

### 1. Ingestion & Chunking
- **Location**: `ingestion/`
- **Purpose**: Parse, clean, and chunk documents using agentic chunking
- **Output**: Vector embeddings and metadata

### 2. Embeddings & Indexing
- **Models**: OpenAI text-embedding-3-large or bge-large
- **Storage**: Vector database (FAISS)
- **Schema**: id, embedding, text, title, section, url, anchor, effective_date, content_hash, index_version

### 3. Retrieval System
- **Function**: Retrieve top-k relevant chunks using semantic similarity
- **Features**: Answerability detection, similarity thresholds

### 4. LLM
- **Model**: OpenAI GPT models
- **Purpose**: Generate grounded answers with proper citations based on retrieved context

### 5. Backend API (Flask)
- **Endpoints**:
  - `POST /ask` - Main question answering endpoint
  - `POST /ingest` - Admin endpoint for ingestion
  - `GET /health` - Health check

## Technology Stack

- **Backend**: Flask, Python 3.9+
- **Vector DB**: FAISS
- **LLM**: OpenAI GPT models or other LLM APIs
- **Embeddings**: OpenAI text-embedding-3-large or bge-large

## Getting Started

1. **Backend Setup**:
   ```bash
   cd backend
   pip install -r requirements.txt
   # Use wsgi.py or your preferred WSGI server to run the Flask app
   ```

2. **Ingestion Pipeline**:
   ```bash
   cd ingestion
   pip install -r requirements.txt
   # Run notebooks for data processing and agentic chunking
   ```

## Development Workflow

1. **Data Ingestion**: Use notebooks in `ingestion/notebooks/` to process documents with agentic chunking
2. **API Development**: Work in `backend/app/` for Flask endpoints


