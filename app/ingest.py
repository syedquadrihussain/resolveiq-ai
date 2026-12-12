from app.rag import get_store, load_chunks


def main():
    store = get_store()
    old_ids = store.get()["ids"]
    if old_ids:
        store.delete(ids=old_ids)
    chunks = load_chunks()
    ids = [f"{chunk.metadata['source']}-{i}" for i, chunk in enumerate(chunks)]
    store.add_documents(chunks, ids=ids)
    print("Documents loaded into the search index:", len(chunks))


if __name__ == "__main__":
    main()