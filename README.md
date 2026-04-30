# Meridian Electronics Support Chatbot 🤖

![License](https://img.shields.io/badge/License-MIT-blue.svg)
![Python](https://img.shields.io/badge/Python-3.12%2B-green.svg)
![Next.js](https://img.shields.io/badge/Next.js-14-black)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100%2B-teal.svg)

## 📖 Overview

A highly robust, production-ready AI customer support agent for Meridian Electronics. The chatbot assists customers with product inquiries, order history, live inventory checks, and order placement. It leverages the **Model Context Protocol (MCP)** to interact securely and autonomously with Meridian's internal backend systems.

## ✨ Key Features

- **Conversational AI Interface:** A beautiful, responsive chat UI built with Next.js and Tailwind CSS.
- **Secure Authentication:** Integrated with Clerk for seamless user sign-in and session management.
- **Agentic Capabilities:** The AI agent dynamically invokes backend tools via an MCP Server (e.g., `list_products`, `get_order`, `verify_customer_pin`).
- **Multi-LLM Fallback:** Resilient routing between OpenAI, OpenRouter, Cerebras, and Groq to ensure 99.9% uptime.
- **Safety Guardrails:** Strict Input & Output guardrails intercept prompt injection attacks and prevent sensitive data leaks.
- **Test Accounts:** Built-in mock data interceptors for seamless end-to-end testing.

---

## 🏛️ System Architecture

The application is structured as a modern decoupled full-stack monorepo:

```mermaid
graph TD;
    Client[Web Browser / User] -->|HTTP/Chat| Frontend(Next.js UI)
    Frontend -->|Clerk Auth| Clerk(Clerk Auth Provider)
    Frontend -->|REST POST /api/chat| Backend(FastAPI Server)
    
    Backend -->|Input Guardrail| Guard[Safety Module]
    Guard -->|Clean Prompt| Agent[AI Support Agent]
    
    Agent <-->|LLM Requests| LLMs(OpenAI / Groq / Cerebras)
    Agent <-->|Tool Execution| MCP[MCP HTTP Client]
    
    MCP <-->|JSON-RPC via HTTP| MCPServer(Remote MCP Server - Cloud Run)
    MCPServer <-->|Internal Systems| DB(Order & Inventory DBs)
```

### 1. Frontend (Next.js 14)
Handles user state, chat session memory, and optimistic UI updates. All requests are securely proxied through an API route (`/api/chat/route.ts`) to avoid CORS issues and obscure backend logic.

### 2. Backend (FastAPI / Python 3.12)
The brain of the operation. It houses the `SupportAgent` which processes user input, applies guardrails, determines which tools to call, executes them via the `MCPClient`, and returns a formulated response.

### 3. External Services
- **MCP Server:** An external microservice that exposes Meridian's business logic (Products, Orders, Customers).
- **LLM Providers:** The intelligence layer.
- **Clerk:** Handles user identity.

---

## 📂 Directory Structure

```text
meridian-chatbot/
├── backend/                # Python FastAPI application
│   ├── app/
│   │   ├── agents/         # AI logic and prompt definitions
│   │   ├── api/            # REST endpoints (e.g., /chat)
│   │   ├── config/         # Environment configurations
│   │   ├── guardrails/     # Security and prompt injection protection
│   │   ├── schema/         # Pydantic data models
│   │   └── services/       # MCP client and LLM fallback router
│   ├── tests/              # Unit and integration tests
│   ├── Dockerfile          # Backend container configuration
│   └── requirements.txt    # Python dependencies
├── frontend/               # Next.js React application
│   ├── src/
│   │   ├── app/            # App router pages, layouts, and API routes
│   │   └── middleware.ts   # Clerk auth middleware
│   ├── tailwind.config.ts  # UI styling configuration
│   └── package.json        # Node dependencies
├── docs/                   # Architecture Decision Records (ADRs)
└── docker-compose.yml      # Orchestrates local dev environment
```

---

## 🚀 Getting Started

### Prerequisites
- [Node.js](https://nodejs.org/) (v18 or higher)
- [Python](https://www.python.org/) (v3.12 or higher)
- [Docker](https://www.docker.com/) (optional, for containerized execution)

### 1. Environment Configuration

You must set up environment variables for both the backend and frontend.

**Backend (`backend/.env`):**
Copy `backend/.env.example` to `backend/.env` and populate the keys.
```env
OPENAI_API_KEY="sk-..."
GROQ_API_KEY="gsk_..."
MCP_SERVER_URL="https://order-mcp-74afyau24q-uc.a.run.app/mcp"
ENVIRONMENT="development"
```

**Frontend (`frontend/.env.local`):**
Create this file and add your Clerk credentials and Backend URL.
```env
NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY="pk_test_..."
CLERK_SECRET_KEY="sk_test_..."
BACKEND_URL="http://localhost:8000"
```

---

### 2. Local Development (Manual Setup)

**Run the Backend:**
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

**Run the Frontend:**
Open a new terminal.
```bash
cd frontend
npm install
npm run dev
```
The application will be available at [http://localhost:3000](http://localhost:3000).

---

### 3. Local Development (Docker Compose)
If you prefer Docker, you can spin up the entire stack with one command from the root directory:
```bash
docker-compose up --build
```

---

## 🧪 Testing the Application

To ensure the end-to-end integration works (especially if you do not have live production credentials in the MCP server), a mock test user is configured in the `mcp_client.py`.

In the chat interface, tell the bot:
> *"I'd like to check my orders. My email is myskill254@gmail.com and my PIN is 1234"*

The bot will successfully authenticate you as the test user and fetch the mock order data.

---

## 🌍 Deployment Guide

The architecture is designed to be split across two platforms for optimal performance.

### Deploying the Frontend (Vercel)
Vercel is the optimal hosting platform for the Next.js frontend, providing seamless edge deployments and automatic CI/CD.

1. **Import the Repository:**
   - Log into [Vercel](https://vercel.com/) and click **Add New Project**.
   - Import the `Customer-Support-Chatbot` GitHub repository.
2. **Configure Project Settings:**
   - Set the **Root Directory** to `frontend`. This is critical as the Next.js app does not live in the repository root.
   - Ensure the **Framework Preset** is set to `Next.js`.
3. **Set Environment Variables:**
   Add the following variables in the Vercel dashboard before deploying:
   - `NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY`: (From your Clerk dashboard)
   - `CLERK_SECRET_KEY`: (From your Clerk dashboard)
   - `CLERK_JWKS_URL`: `https://hardy-panther-3.clerk.accounts.dev/.well-known/jwks.json`
   - `BACKEND_URL`: `http://localhost:8000` (Update this later to your live backend URL)
4. **Deploy:**
   - Click **Deploy**. Vercel will automatically build the `frontend` directory.
   - Once deployed, remember to update `BACKEND_URL` in your Vercel project settings to point to your live Python backend (e.g., Render URL) and redeploy.

### Deploying the Backend (Render or Railway)
1. Import your repository into [Render](https://render.com/) as a **Web Service**.
2. Set the **Root Directory** to `backend`.
3. Render will automatically detect the `Dockerfile` and build your container.
4. Add your Environment Variables (`OPENAI_API_KEY`, `MCP_SERVER_URL`, etc.).
5. Once deployed, take the public URL (e.g., `https://meridian-backend.onrender.com`) and update your Vercel frontend's `BACKEND_URL` variable.

---

## 📚 Documentation
For a deep dive into why certain architectural choices were made (e.g., FastAPI vs LangChain, Streamable HTTP vs WebSockets), please read the [Architecture Decision Records (ADRs)](./docs/design-decisions.md) in the `docs/` folder.
