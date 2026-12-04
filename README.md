# Enterprise Knowledge Base RAG API

A containerized Python backend application that allows authenticated users to upload PDF documents, search their content using semantic search, and ask questions using Retrieval-Augmented Generation (RAG).

The application combines FastAPI, PostgreSQL with pgvector, Sentence Transformers, Google Gemini, Redis, and Celery to provide document ingestion, background processing, and question answering.

## Key Features

- **PDF Document Upload:** Upload PDF documents through authenticated API endpoints.
- **Text Extraction:** Extract text and tables from PDF documents using PyMuPDF.
- **Document Chunking:** Split extracted content into smaller chunks for retrieval.
- **Semantic Embeddings:** Generate 384-dimensional embeddings using Sentence Transformers (`all-MiniLM-L6-v2`).
- **Vector Storage:** Store document chunks and embeddings in PostgreSQL using pgvector.
- **Semantic Search:** Retrieve relevant passages using cosine distance.
- **AI-Powered Question Answering:** Generate answers using the Google Gemini API and retrieved document context.
- **Source References:** Return relevant source passages with generated answers.
- **Authentication:** Secure endpoints using JWT authentication.
- **Role-Based Access Control:** Restrict document status updates to authorized administrators.
- **Background Processing:** Process uploaded documents asynchronously using Celery.
- **Caching:** Use Redis to cache query responses and invalidate cached results when document status changes.
- **Duplicate Detection:** Detect duplicate PDF uploads using SHA-256 hashes.
- **Automated Testing:** Regression tests for API behavior, document processing, PDF extraction, chunking, and retrieval.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python 3.12.16 |
| Backend Framework | FastAPI |
| API Validation | Pydantic |
| Database | PostgreSQL 16 |
| Vector Database Extension | pgvector |
| ORM | SQLAlchemy |
| Embeddings | Sentence Transformers |
| Language Model | Google Gemini API |
| PDF Processing | PyMuPDF |
| Background Tasks | Celery |
| Message Broker and Cache | Redis |
| Authentication | JWT, Argon2 password hashing |
| Containerization | Docker, Docker Compose |
| Testing | Pytest |

## Architecture

## Architecture

### 1. Document Ingestion

Authenticated User
       |
       v
   FastAPI API
       |
       v
   PDF Upload
       |
       v
   Celery Worker
       |
       v
   PDF Text and Table Extraction
       |
       v
   Text Chunking
       |
       v
   Sentence Transformers
       |
       v
   PostgreSQL + pgvector
   (Document Chunks and Embeddings)

### 2. Question Answering

      User Question
           |
           v
       FastAPI API
           |
           v
      Redis Cache
           |
       Cache Miss
           |
           v
      Semantic Search
           |
           v
   PostgreSQL + pgvector
           |
           v
    Retrieved Context
           |
           v
      Google Gemini
           |
           v
    Answer + Sources

## RAG Workflow

1. An authenticated user uploads a PDF document.
2. The API validates the PDF and checks for duplicate uploads.
3. The document is queued for asynchronous processing.
4. A Celery worker extracts text and tables from the PDF.
5. Extracted text is split into chunks.
6. Sentence Transformers generates embeddings for the chunks.
7. Document chunks and embeddings are stored in PostgreSQL with pgvector.
8. A user submits a question through the query endpoint.
9. Redis is checked for a cached response.
10. If no cached response exists, semantic search retrieves relevant passages.
11. Retrieved context is sent to Google Gemini.
12. The API returns the generated answer and relevant source passages.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/auth/register` | Register a user |
| POST | `/auth/login` | Authenticate and obtain a JWT |
| GET | `/auth/me` | Get current authenticated user |
| GET | `/` | Root endpoint |
| GET | `/health` | Health check |
| POST | `/documents/upload` | Upload a PDF |
| GET | `/documents` | List documents |
| GET | `/documents/{document_id}` | Retrieve document details |
| PATCH | `/documents/{document_id}` | Update document status (admin only) |
| POST | `/query` | Ask a question about indexed documents |

Interactive API documentation is available at `http://localhost:8000/docs`.

## Getting Started

### Prerequisites

- Git
- Docker Desktop
- Google Gemini API key

### 1. Clone the repository

```bash
git clone https://github.com/Sejal282/enterprise-knowledge-base-rag.git
cd enterprise-knowledge-base-rag
```

### 2. Configure environment variables

Create your local environment file:

```bash
cp .env.example .env
```

Update `.env` with your actual Gemini API key, JWT secret and PostgreSQL credentials.

Do not commit `.env` or expose your credentials.

### 3. Build and start the services

```bash
docker compose up --build -d
```

Docker Compose starts:

- PostgreSQL with pgvector
- Redis
- FastAPI application
- Celery background worker

The PostgreSQL initialization script enables the pgvector extension.

### 4. Check the services

```bash
docker compose ps
```

### 5. Open the API documentation

Visit:

`http://localhost:8000/docs`

Register a user, log in, upload a PDF and try the question-answering endpoint.

### 6. Stop the services

```bash
docker compose down
```

To also delete persistent database, Redis and uploaded-document volumes:

```bash
docker compose down -v
```

**Warning:** The second command deletes persistent application data.

## Running Tests

The project uses Pytest for automated testing.

### 1. Create and activate a Python 3.12 virtual environment

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python --version
```

Expected Python version: `Python 3.12.x`

### 2. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 3. Run the test suite

```bash
unset DATABASE_URL
python -m pytest -q
```

Latest recorded test result: **48 passed**.

## Security and Reliability

- JWT-based authentication.
- Password hashing using Argon2.
- Role-based access control for administrative operations.
- Environment-based configuration for sensitive credentials.
- SHA-256 duplicate PDF detection.
- Celery background processing with task retries.
- Redis query caching and cache invalidation.
- Docker containers run the application as a dedicated non-root user.

## Limitations

- PDF documents are currently supported.
- Scanned PDFs without extractable text may require OCR.
- Answer quality depends on document extraction, retrieval relevance and Gemini API availability.
- A valid Gemini API key is required for AI-generated answers.

## Author

GitHub: https://github.com/Sejal282
