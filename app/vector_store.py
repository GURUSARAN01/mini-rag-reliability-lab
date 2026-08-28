import chromadb

client = chromadb.PersistentClient(path="chroma_db")

def get_collection():
    return client.get_or_create_collection(
        name="documents"
    )

def store_chunks(chunks: list[dict]) -> None:
    collection = get_collection()

    collection.upsert(
        ids=[chunk['id'] for chunk in chunks],
        documents=[chunk["text"] for chunk in chunks],
        metadatas=[
            {
                "source": chunk["source"],
                "page": chunk["page"],
                "chunk_index": chunk["chunk_index"],
            }
            for chunk in chunks
        ], 
    )

def search_chunks(query: str, top_k: int =3):
    collection = get_collection()

    return collection.query(
        query_texts=[query],
        n_results= top_k,
    )