# Microservices RAG System (NestJS + FastAPI)

This repository contains a full-stack Retrieval-Augmented Generation (RAG) system built with a microservices architecture. The system allows users to upload documents, generates vector embeddings using the Gemini API, and performs semantic search to answer queries based on the provided context.

## System Architecture

The project is divided into three main components:
1. **API Gateway (NestJS):** The main entry point for the client. Handles request validation, file uploads, and routing.
2. **AI Microservice (FastAPI):** A Python worker service responsible for text chunking, generating vector embeddings via Gemini, and executing semantic searches.
3. **Vector Database:** PostgreSQL equipped with the `pgvector` extension.

## Prerequisites

- [Docker](https://www.docker.com/) and Docker Compose
- Google Gemini API Key