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
- Evaluation set of 42 questions over 13 knowledge documents, including differently worded questions, that checks sources and invented commands (42 of 42 in my latest run)
- 16 automated tests (pytest)
- Docker Compose runs the database, backend and frontend

## Search experiment

With 13 documents, the first full run scored 40 of 42. Both failures were VPN questions where the right document was not among the top 2 search results. I compared search methods on the 35 questions that have an answer in the documents (is the right document among the top results?):

| Method | Top 2 | Top 4 |
|---|---|---|
| Vector search (current) | 33/35 | 35/35 |
| Keyword search (simple BM25) | 27/35 | 28/35 |
| Hybrid (vector + keyword) | 28/35 | 30/35 |

Changing the search from 2 to 4 results fixed both failures (42 of 42). Hybrid search did not help on this data, because the questions use different words from the documents, so I did not build it.

Caveat: the 42 questions are my own and the set is small, and I chose 4 results after seeing which questions failed, so the score is optimistic. A fresh set of questions would be a better test.
## LLM triage

Triage decides which service a problem is about, so the simulated logs are read for it. It used a keyword check ("vpn" or "payment" in the question) and scored 12 of 18 on my 18 test questions, because questions like "Customers cannot pay and the checkout service is crashing" contain neither word.

Now the keyword check runs first, and only when it finds nothing the LLM is asked to pick vpn, payment-api or unknown. Any other answer or any error falls back to unknown, which is the old behaviour. Triage now scores 17 of 18, and the 42-question evaluation is still 42 of 42.

This is a small LLM router with a fallback, not a full supervisor agent. Caveats: the 18 questions are my own, I wrote the prompt after seeing which ones failed, and one question still misses ("The connection to the office network drops every few minutes" never says VPN).
## Not built yet

A full supervisor agent that chooses between several helpers (only the LLM triage step exists, see LLM triage), reranking, cloud deployment. Hybrid search was tested and did not help on the current data (see Search experiment).

## Known limits

- Triage checks keywords first and asks an LLM only when none match. It knows just two services (vpn and payment-api).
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

On start, the backend container creates the database tables and builds the search index by itself, so there is nothing else to set up.

## Run without Docker

You still need Docker Desktop for the database, and a `.env` file.

1. Start only the database: `docker compose up -d db`
2. Create a Python 3.13 virtual environment, activate it, and run `pip install -r requirements.txt`
3. Create the tables and the search index: `python -m app.init_db` and then `python -m app.ingest`
4. Create users: `python -m app.create_user asha analyst` and `python -m app.create_user ravi reviewer`
5. Start the backend: `uvicorn app.main:app --port 8000`

After you add or change files in `docs/knowledge`, run `python -m app.ingest` again. It clears the old entries first.

## Tests

`python -m pytest` in a Python 3.13 virtual environment with the packages installed.
