# ResolveIQ AI

[![tests](https://github.com/syedquadrihussain/resolveiq-ai/actions/workflows/tests.yml/badge.svg)](https://github.com/syedquadrihussain/resolveiq-ai/actions/workflows/tests.yml)

Intelligent IT incident resolution assistant.

**Status: in development.** All logs, tickets and actions are **simulated**. No real systems are touched.

## What it does

An engineer describes an IT problem. The system searches IT documents (RAG), checks simulated logs through MCP tools, and suggests fix steps that name their source file. Risky actions need approval from a second person. Every important action is written to an audit log with the real username.

## Architecture

```mermaid
flowchart LR
    U[User in browser] --> F[React frontend]
    F --> B[FastAPI backend]
    B --> P[(PostgreSQL)]
    B --> W[LangGraph workflow]
    W --> K[RAG: Chroma search over IT documents]
    W --> M[MCP tools: logs and tickets, simulated]
    W --> L[Groq LLM]
    B --> A[Approval flow: a human decides]
    A --> P
```

## Built so far

- React + TypeScript frontend: login, ask, investigate, incidents, approvals
- FastAPI backend with PostgreSQL
- RAG with LangChain, Chroma and sentence-transformers; answers from Groq with source tags
- MCP tools for logs and tickets (simulated); they run inside the backend process
- LangGraph workflows: investigation (triage, knowledge, investigation, resolution) and human approval (pause and resume)
- Login (JWT), roles (analyst, reviewer), no self-approval, audit log that includes refused attempts
- Evaluation set of 5 questions that checks sources and invented commands (5 of 5 in my runs)
- 16 automated tests (pytest)
- Docker Compose runs the database, backend and frontend

## Not built yet

Supervisor agent, hybrid search, reranking, cloud deployment, CI.

## Known limits

- Pending approvals are kept in the backend memory and are lost on restart.
- Triage uses simple keyword rules, not an AI classifier.
- The evaluation is small and checks form (sources, invented words), not meaning.
- The login token lasts 60 minutes and is kept only in the browser memory.
- Requests without a valid token are not written to the audit log.

## Run it

You need Docker Desktop and a free Groq API key.

1. Copy `.env.example` to `.env` and fill in the three values.
2. Start everything: `docker compose up -d --build`
3. Create users:
   - `docker compose exec backend python -m app.create_user asha analyst`
   - `docker compose exec backend python -m app.create_user ravi reviewer`
4. Open http://localhost:5173/ and log in with lowercase usernames.
5. Run the evaluation: `docker compose exec backend python -m app.evaluate`

The first start can take a few minutes, because the search model is downloaded.

## Tests

`python -m pytest` in a Python 3.13 virtual environment with the packages installed.
