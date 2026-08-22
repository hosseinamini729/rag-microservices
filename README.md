# Enterprise RAG Microservices System

A production-ready, distributed **Retrieval-Augmented Generation (RAG)** pipeline designed with a decoupled microservice architecture. The system coordinates API Gateway validation, sliding-window text chunking, dynamic semantic embeddings via the Google Gemini API, and high-dimensional vector search utilizing PostgreSQL and `pgvector`.

---

## 🏗 System Architecture

```text
                     +---------------------------------------+
                     |             Client / UI               |
                     +---------------------------------------+
                                         |
                                (HTTP / REST API)
                                         v
                     +---------------------------------------+
                     |       API Gateway (NestJS Core)       |
                     |  - Global Exception Filter            |
                     |  - DTO Validation & Transformation    |
                     |  - Swagger Documentation              |
                     |  - Prisma ORM (Schema Single Source)  |
                     +---------------------------------------+
                               /                   \
           (Prisma Client / DB)                     (Internal HTTP Stream)
                             /                       \
                            v                         v
+------------------------------------+   +-------------------------------------+
|   PostgreSQL + pgvector Database   |   |     AI Microservice (FastAPI Engine) |
|  - documents (Raw metadata)        |<--|  - Overlapping Text Chunker         |
|  - document_chunks (3072D Vectors) |   |  - Google Gemini Embeddings         |
|  - Cascade Deletion & Indexing     |   |  - Vector Cosine Similarity Search  |
+------------------------------------+   +-------------------------------------+
```

### Core Services

1. **API Gateway (NestJS & TypeScript)**

- Central entry point with Swagger UI documentation (`/api`).
- Enforces single-source-of-truth database schema migrations using Prisma ORM.
- Features centralized error normalization through `GlobalExceptionFilter`.
- Manages raw document lifecycles and provides document retrieval endpoints.

2. **AI Microservice (FastAPI & Python)**

- High-performance asynchronous execution engine built on Uvicorn.
- Text segmentation pipeline using an overlapping sliding-window chunker (`chunk_size=1000`, `overlap=150`).
- Direct integration with Google Gemini Embedding APIs (`3072` dimensions).
- Executes nearest-neighbor vector similarity queries using Cosine Distance (`<=>`).

3. **Vector Database (PostgreSQL 16 + pgvector)**

- Relational metadata storage paired with high-dimensional vector types.
- Fully relational foreign-key cascades (`ON DELETE CASCADE`) between documents and chunks.

---

## 🚀 Key Features

- **Relational Integrity:** Documents and vector embeddings maintain synchronized foreign keys; deleting a parent document automatically purges all child vector chunks.
- **Sliding-Window Chunking:** Raw documents are segmented into overlapping passages to prevent semantic context degradation across chunk boundaries.
- **Fail-Safe Ingestion:** Two-way error propagation ensures database consistency without leaving orphan documents or partial embeddings.
- **Containerized Orchestration:** Multi-container setup with automated Prisma migrations on startup.

---

## 📋 Prerequisites

- [Docker](https://www.docker.com/) and Docker Compose
- [Google Gemini API Key](https://aistudio.google.com/)

---

## ⚙️ Environment Configuration

Create a `.env` file in the project root:

```env
# Database Credentials
POSTGRES_USER=rag_user
POSTGRES_PASSWORD=rag_secret_password
POSTGRES_DB=rag_database
DATABASE_PORT=5432

# Gemini AI Service
GEMINI_API_KEY=your_gemini_api_key_here

# Internal Microservice Networking
AI_SERVICE_URL=http://ai-service:8000
DATABASE_URL=postgresql://rag_user:rag_secret_password@postgres:5432/rag_database?schema=public

```

---

## 🛠 Getting Started

### 1. Build and Run via Docker Compose

```bash
docker-compose up -d --build

```

The startup routine automatically:

- Initializes PostgreSQL and enables the `pgvector` extension.
- Deploys Prisma schema migrations (`npx prisma migrate deploy`).
- Bootstraps the NestJS API Gateway and FastAPI AI workers.

### 2. Access the API & Docs

- **Swagger UI (Gateway):** `http://localhost:3000/api`
- **FastAPI OpenAPI UI:** `http://localhost:8000/docs`

---

## 📡 API Endpoints

### 1. Ingest Document

Segments text into overlapping chunks, generates embeddings, and persists metadata.

- **Endpoint:** `POST /ai/ingest`
- **Payload:**

```json
{
  "title": "Microservices Overview",
  "content": "A microservices architecture separates business boundaries..."
}
```

### 2. Semantic Question Answering (RAG)

Computes query embedding, searches nearest chunks in `pgvector`, and synthesizes context-grounded answers.

- **Endpoint:** `POST /ai/ask`
- **Payload:**

```json
{
  "query": "What are the benefits of microservices?",
  "limit": 3
}
```

### 3. List Stored Documents

Retrieves all raw uploaded documents from the relational store.

- **Endpoint:** `GET /ai/documents`

---

## 🧪 Testing

Run Python microservice unit and integration test suites:

```bash
docker-compose exec ai-service pytest
```
