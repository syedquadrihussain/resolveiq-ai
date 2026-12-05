import asyncio
import os
from typing import TypedDict

from groq import Groq
from langgraph.graph import END, START, StateGraph
from mcp import Client

from app.answer import cached_store
from app.mcp_tools.log_server import mcp as log_server


class State(TypedDict, total=False):
    question: str
    service: str
    documents: str
    logs: str
    resolution: str


def triage(state: State):
    text = state["question"].lower()
    if "vpn" in text:
        return {"service": "vpn"}
    if "payment" in text:
        return {"service": "payment-api"}
    return {"service": "unknown"}


def knowledge(state: State):
    results = cached_store().similarity_search(state["question"], k=2)
    return {"documents": "\n\n".join(doc.page_content for doc in results)}


def investigation(state: State):
    async def read_logs():
        async with Client(log_server) as client:
            result = await client.call_tool("get_application_logs", {"service": state["service"]})
            return result.content[0].text

    return {"logs": asyncio.run(read_logs())}


def resolution(state: State):
    prompt = (
        f"Problem: {state['question']}\n"
        f"Documents:\n{state['documents']}\n"
        f"Logs (simulated):\n{state.get('logs', 'No logs checked')}"
    )
    response = Groq(api_key=os.getenv("GROQ_API_KEY")).chat.completions.create(
        model="openai/gpt-oss-20b",
        temperature=0,
        messages=[
            {"role": "system", "content": "Suggest short fix steps using only the documents and logs. If they do not cover the problem, say so. Do not claim you did any action."},
            {"role": "user", "content": prompt},
        ],
    )
    return {"resolution": response.choices[0].message.content}


def route_after_knowledge(state: State):
    return "resolution" if state["service"] == "unknown" else "investigation"


graph = StateGraph(State)
graph.add_node("triage", triage)
graph.add_node("knowledge", knowledge)
graph.add_node("investigation", investigation)
graph.add_node("resolution", resolution)
graph.add_edge(START, "triage")
graph.add_edge("triage", "knowledge")
graph.add_conditional_edges("knowledge", route_after_knowledge, ["investigation", "resolution"])
graph.add_edge("investigation", "resolution")
graph.add_edge("resolution", END)
workflow = graph.compile()


if __name__ == "__main__":
    result = workflow.invoke({"question": "Payment API shows error 500"})
    print("Service:", result["service"])
    print("Logs:", result.get("logs"))
    print("Resolution:\n", result["resolution"])
