from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

ROOT = Path(__file__).resolve().parent.parent
KNOWLEDGE_DIR = ROOT / "docs" / "knowledge"
DB_DIR = ROOT / "chroma_db"


def get_store():
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )
    return Chroma(
        collection_name="it_knowledge",
        embedding_function=embeddings,
        persist_directory=str(DB_DIR),
    )


def load_chunks():
    documents = [
        Document(
            page_content=path.read_text(encoding="utf-8-sig"),
            metadata={"source": path.name},
        )
        for path in sorted(KNOWLEDGE_DIR.glob("*.md"))
    ]
    splitter = RecursiveCharacterTextSplitter(chunk_size=300, chunk_overlap=50)
    return splitter.split_documents(documents)


def main():
    store = get_store()
    chunks = load_chunks()
    ids = [f"{chunk.metadata['source']}-{i}" for i, chunk in enumerate(chunks)]
    store.add_documents(chunks, ids=ids)
    print("Chunks saved:", len(chunks))

    for result in store.similarity_search("VPN is not working", k=2):
        print("\nSource:", result.metadata["source"])
        print(result.page_content)


if __name__ == "__main__":
    main()
