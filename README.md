# ResolveIQ AI

[![tests](https://github.com/syedquadrihussain/resolveiq-ai/actions/workflows/tests.yml/badge.svg)](https://github.com/syedquadrihussain/resolveiq-ai/actions/workflows/tests.yml)

Intelligent IT incident resolution assistant.

**Status: in development.** All logs, tickets and actions are **simulated**. No real systems are touched.

## Highlights

- **Grounded answers:** every answer line carries a source tag, and the assistant says it could not find the answer when the documents do not cover the question (RAG with LangChain, Chroma and sentence-transformers).
- **Evaluation first:** 42 test questions check citations, invented commands and refusals. Measuring found a real problem (2 search results were too few: 40 of 42, then 42 of 42 with 4), and a hybrid keyword-plus-vector search was tested and rejected because it scored lower. See [Search experiment](#search-experiment).
- **Tool use and routing:** a LangGraph workflow with MCP tools (simulated logs and tickets) and an LLM triage step with a keyword fallback (12 of 18 before, 17 of 18 after). A tool-choosing supervisor was built and measured, it did not beat the fixed pipeline, so it is documented as an experiment. See [Supervisor experiment](#supervisor-experiment).
- **Human in the loop:** risky actions wait for a reviewer. The waiting state is stored in PostgreSQL and survives restarts, and nobody can approve their own request.
- **Safety and engineering:** JWT roles, audit log, rate limits, and a security review that found and fixed two open routes. 26 tests run in GitHub Actions CI, and everything runs with Docker Compose.
- **Honest limits:** all actions are simulated, the test questions are my own, and the app has only run locally. See [Security](#security) and [Deploying](#deploying-not-yet-deployed).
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
## Supervisor experiment

I built an LLM supervisor (app/supervisor.py) that chooses between three helpers: search the documents, read the logs, and list the open tickets. It stops after 4 helper calls, falls back to a fixed order when the LLM answers badly, and the tickets helper can only read (creating tickets stays behind the human approval flow). The 20 test questions were written and committed before the supervisor existed (app/supervisor_cases.py), and `python -m app.compare_supervisor` compares it with the fixed pipeline.

On those 20 questions the supervisor called the right helpers 17 to 18 times against 15 for the fixed pipeline, but four of the pipeline's five misses are questions that need tickets, which it cannot do. Answer quality was 17 of 20 against 18 of 20. The supervisor made one routing mistake of its own, looking at tickets for "did someone deploy something recently?", and it makes 2 to 4 extra LLM calls per question.

Because it did not beat the fixed pipeline, the web app still uses the fixed pipeline, and the supervisor stays as a tested, measured module. Caveats: the 20 questions are my own, the database held only one open ticket, and results change slightly between runs.
## Not built yet

Reranking and cloud deployment. A supervisor was built and measured but the web app does not use it (see Supervisor experiment). Hybrid search was tested and did not help on the current data (see Search experiment).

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

## Security

- Login is required for every route except `/health`, `/health/db` and `/auth/login`. This includes `/ask` and `/incidents`, which were open at first and were found and fixed in a review.
- Rate limits, kept in memory so they reset on restart: 20 AI questions per hour per user on `/ask` and `/investigate`, 30 new incidents per hour per user, and 10 login attempts per 5 minutes per IP address.
- The allowed web addresses (CORS) come from the `ALLOWED_ORIGINS` setting.
- Passwords are hashed, login tokens expire after 60 minutes, and secrets are read from `.env`, which is never committed.
- Known gaps: the rate limiter does not work across several servers and sees only the proxy's address behind a proxy, the login token is kept only in browser memory, there is no sign-up or password reset page, the interactive API docs at `/docs` are public, and the app has not been load tested.

## Deploying (not yet deployed)

I have only run this on my own computer. A live link was not built. The list below is what a deployment needs, and I have not tested it on a host.

- **Size:** the backend uses about 620 to 780 MB of memory once the model is loaded, so plan for a host with 2 GB. A 512 MB host will not work. PostgreSQL needs persistent storage.
- **Settings** in `.env` on the server: `GROQ_API_KEY`, `POSTGRES_PASSWORD`, a long random `SECRET_KEY`, and `ALLOWED_ORIGINS` set to the exact address of the frontend, for example `https://demo.example.com`.
- **Frontend address:** the frontend is built with the backend address inside it. Set `VITE_API_URL` to the public backend address before `docker compose up -d --build`.
- **HTTPS is needed**, because login tokens travel with every request. Put a reverse proxy that handles certificates (for example Caddy) in front of the backend and the frontend. In `docker-compose.yml` the ports are bound to `127.0.0.1` on purpose.
- **Accounts:** create users with `docker compose exec backend python -m app.create_user <name> <role>`. For a public demo, create a single analyst account. The rate limits protect the Groq key.
- **Hosts (looked at in December 2026, terms change often):** an Oracle Cloud Always Free VM fits best (the free allowance is 2 cores and 12 GB after a cut in mid-2026, and a card is needed to sign up). The free tiers of other hosts I checked sleep, expire the database, or have too little memory.
## Tests

`python -m pytest` in a Python 3.13 virtual environment with the packages installed.
