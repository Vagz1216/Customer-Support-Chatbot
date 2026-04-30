# Architecture Decision Records

## ADR-001 — Why gpt-4o-mini as primary
**Context:** We needed a fast, reliable model for handling tool calls.
**Decision:** We chose `gpt-4o-mini` as the primary LLM provider.
**Rationale:** `gpt-4o-mini` provides the best balance between cost per token and high quality for structured tool use compared to other models in its tier. It supports function calling natively and handles the complex nested JSON schemas required by the MCP server with high accuracy, ensuring the business case works by keeping per-conversation costs low.

## ADR-002 — Why Streamable HTTP MCP transport
**Context:** The agent needs to communicate with the internal services layer exposed as an MCP server.
**Decision:** We use Streamable HTTP for the MCP transport.
**Rationale:** This was server-mandated by the backend team. It avoids the overhead of long-polling and maintains a persistent, efficient connection for tool discovery and execution without the complexities of WebSockets.

## ADR-003 — Why FastAPI over LangChain/LangGraph
**Context:** Building the agentic loop and backend API.
**Decision:** We built the agent loop directly in FastAPI using the standard OpenAI SDK instead of using LangChain or LangGraph.
**Rationale:** Fewer abstractions mean it is easier for the engineering team to perform a security review. The tool execution loop is relatively simple (a basic while/for loop) and owning it directly reduces dependency bloat, improves debuggability, and makes the execution flow highly transparent.

## ADR-004 — Why Next.js API proxy route
**Context:** The frontend needs to communicate with the FastAPI backend.
**Decision:** We route all chat requests through a Next.js API proxy route (`/api/chat/route.ts`).
**Rationale:** This avoids CORS issues entirely, hides the backend URL and structure from the browser, and provides a single deployment surface for the frontend application.

## ADR-005 — Why fail-closed guardrails
**Context:** Implementing input and output guardrails to prevent prompt injection and credential leaks.
**Decision:** Guardrails are designed to fail-closed. If a guardrail exception occurs, the request is blocked.
**Rationale:** A guardrail exception must block, not pass, to defend against worst-case scenarios. Failing open could allow malicious inputs or sensitive data leaks if the validation logic encounters an unexpected state or timeout.
