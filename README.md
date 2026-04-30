# Meridian Electronics Support Chatbot

## Overview
A production-ready customer support chatbot built for Meridian Electronics. This chatbot assists customers with product inquiries, order placement, order status, and authentication by communicating with the company's internal systems via an MCP (Model Context Protocol) server.

## Architecture
- **Frontend:** Next.js app providing the chat UI.
- **Backend:** FastAPI service that handles LLM coordination and MCP communication.
- **LLM Integration:** Utilizes an LLM provider fallback chain (OpenAI -> OpenRouter -> Cerebras -> Groq) to ensure high availability and reliability.
- **Guardrails:** Input and Output guardrails ensure safe user interaction and prevent prompt injections or data leaks.

## How to Run

1. Clone the repository.
2. Fill out your `.env` variables in `backend/.env` (copy from `backend/.env.example`).
3. Run with Docker Compose:
   ```bash
   docker-compose up --build
   ```
4. Access the frontend at `http://localhost:3000`

## Documentation
Check the `docs/` folder for Architecture Decision Records (ADRs) detailing the design choices behind the chatbot.
