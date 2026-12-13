import asyncio
import os
from typing import TypedDict

from groq import Groq
from langgraph.graph import END, START, StateGraph
from mcp import Client

import app.agents as agents
from app.mcp_tools.ticket_server import mcp as ticket_server

HELPERS = ("documents", "logs", "tickets")
MAX_STEPS = 4

SUPERVISOR_RULES = (
    "You are the supervisor of an IT support system. Choose the next helper. "
    "Answer with exactly one word: "
    "documents (search the help documents), "
    "logs (read the application logs of the vpn or payment service), "
    "tickets (list the open tickets), "
    "or finish (enough information has been collected to write the answer). "
    "Use documents for how-to and troubleshooting questions. "
    "Use logs only when a vpn or payment service problem is described. "
    "Use tickets only when the question asks about open or reported tickets. "
    "Never choose a helper that was already used. Answer with the word only."
)

WRITER_RULES = agents.RULES + (
    " Open tickets are background only. Mention a ticket only as written and "
    "end that line with [tickets]. If the question only asks for the open "
    "tickets, list them, each line ending with [tickets]."
)


class SupervisorState(TypedDict, total=False):
    question: str
    service: str
    documents: str
    sources: list[str]
    logs: str
    tickets: str
    resolution: str
    called: list[str]
    next: str


def fallback_next(state):
    called = state.get("called", [])
    if "documents" not in called:
        return "documents"
    if "logs" not in called and agents.keyword_triage(state["question"]) != "unknown":
        return "logs"
    return "finish"


def decide(state):
    called = state.get("called", [])
    try:
        response = Groq(api_key=os.getenv("GROQ_API_KEY")).chat.completions.create(
            model="openai/gpt-oss-20b",
            temperature=0,
            messages=[
                {"role": "system", "content": SUPERVISOR_RULES},
                {
                    "role": "user",
                    "content": f"Question: {state['question']}\nAlready used: {', '.join(called) or 'none'}",
                },
            ],
        )
        answer = (response.choices[0].message.content or "").strip().strip(".").lower()
    except Exception:
        return fallback_next(state)
    if answer == "finish" or (answer in HELPERS and answer not in called):
        return answer
    return fallback_next(state)


def fetch_documents(state):
    return agents.knowledge(state)


def fetch_logs(state):
    service = agents.triage({"question": state["question"]})["service"]
    if service == "unknown":
        return {"service": service, "logs": "No service identified, logs not read"}
    return {"service": service, **agents.investigation({"service": service})}


def fetch_tickets(state):
    async def read():
        async with Client(ticket_server) as client:
            result = await client.call_tool("list_open_tickets", {})
            return result.content[0].text

    try:
        return {"tickets": asyncio.run(read())}
    except Exception:
        return {"tickets": "Tickets are not available right now"}


def write_answer(state):
    prompt = (
        f"Problem: {state['question']}\n"
        f"Documents:\n{state.get('documents') or 'No documents searched'}\n"
        f"Logs (simulated):\n{state.get('logs') or 'No logs checked'}\n"
        f"Open tickets:\n{state.get('tickets') or 'Not checked'}"
    )
    response = Groq(api_key=os.getenv("GROQ_API_KEY")).chat.completions.create(
        model="openai/gpt-oss-20b",
        temperature=0,
        messages=[
            {"role": "system", "content": WRITER_RULES},
            {"role": "user", "content": prompt},
        ],
    )
    return {"resolution": response.choices[0].message.content}


def supervisor_node(state):
    called = state.get("called", [])
    if len(called) >= MAX_STEPS:
        return {"next": "finish"}
    choice = decide(state)
    if choice != "finish" and choice in called:
        choice = "finish"
    return {"next": choice}


def documents_node(state):
    return {**fetch_documents(state), "called": state.get("called", []) + ["documents"]}


def logs_node(state):
    return {**fetch_logs(state), "called": state.get("called", []) + ["logs"]}


def tickets_node(state):
    return {**fetch_tickets(state), "called": state.get("called", []) + ["tickets"]}


def writer_node(state):
    return write_answer(state)


def route(state):
    return state["next"] if state["next"] in HELPERS else "writer"


def build_graph():
    graph = StateGraph(SupervisorState)
    graph.add_node("supervisor", supervisor_node)
    graph.add_node("documents", documents_node)
    graph.add_node("logs", logs_node)
    graph.add_node("tickets", tickets_node)
    graph.add_node("writer", writer_node)
    graph.add_edge(START, "supervisor")
    graph.add_conditional_edges("supervisor", route, ["documents", "logs", "tickets", "writer"])
    for helper in HELPERS:
        graph.add_edge(helper, "supervisor")
    graph.add_edge("writer", END)
    return graph.compile()


supervisor_workflow = build_graph()