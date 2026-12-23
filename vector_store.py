
import chromadb
from config import VECTOR_DB_FOLDER, TOP_K
from embedder import embed_texts


# Connect to ChromaDB
_client = chromadb.PersistentClient(path=VECTOR_DB_FOLDER)


# Create document collection
_collection = _client.get_or_create_collection(
    "documents",
    metadata={"hnsw:space": "cosine"}
)


# Save document chunks with organization metadata
def save_chunks(chunks):

    if not chunks:
        return

    file_name = chunks[0]["metadata"]["source"]
    org_id = chunks[0]["metadata"]["org_id"]

    # Delete old copy from the same organization
    delete_document(file_name, org_id)

    _collection.add(
        ids=[c["id"] for c in chunks],
        documents=[c["text"] for c in chunks],
        embeddings=embed_texts([c["text"] for c in chunks]),
        metadatas=[c["metadata"] for c in chunks]
    )


# Search documents belonging to a particular organization
def search(question, org_id, top_k=TOP_K):

    # Get organization-specific document count
    results = _collection.get(
        where={"org_id": org_id},
        include=[]
    )

    count = len(results["ids"])

    if count == 0:
        return []

    # Search only within the organization
    result = _collection.query(
        query_embeddings=embed_texts([question]),
        n_results=min(top_k, count),
        where={"org_id": org_id}
    )

    found = []

    for text, meta, distance in zip(
        result["documents"][0],
        result["metadatas"][0],
        result["distances"][0]
    ):
        found.append({
            "text": text,
            "source": meta["source"],
            "page": meta["page"],
            "score": round(1 - distance, 2)
        })

    return found


# Delete a file only from its organization
def delete_document(file_name, org_id):

    _collection.delete(
        where={
            "$and": [
                {"source": file_name},
                {"org_id": org_id}
            ]
        }
    )
