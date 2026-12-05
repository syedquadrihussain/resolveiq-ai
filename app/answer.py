import os
from functools import lru_cache

from dotenv import load_dotenv
from groq import Groq

from app.rag import get_store

cached_store = lru_cache(get_store)

load_dotenv()

RULES = (
    "You are an IT support assistant. Answer only from the context. "
    "If the context does not answer the question, say: "
    "I could not find this in the documents. "
    "Mention the source file name only when you answer from it."
)


def answer_question(question):
    results = cached_store().similarity_search(question, k=2)
    context = "\n\n".join(
        f"[{doc.metadata['source']}]\n{doc.page_content}" for doc in results
    )
    client = Groq(api_key=os.getenv("GROQ_API_KEY"))
    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        temperature=0,
        messages=[
            {"role": "system", "content": RULES},
            {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
        ],
    )
    return response.choices[0].message.content


if __name__ == "__main__":
    for question in ["VPN is not working", "How do I fix the office printer?"]:
        print("\nQuestion:", question)
        print(answer_question(question))

