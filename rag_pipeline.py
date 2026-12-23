"""
rag_pipeline.py
STEP 5 + 6: The full RAG pipeline, with grounding and citations.
RAG = Retrieval (find chunks) + Augmented (add them to the prompt) + Generation (LLM answers).
"""
from groq import Groq
from config import GROQ_API_KEY, GROQ_MODEL
from loader import load_document
from chunker import make_chunks
from vector_store import save_chunks, search



def ingest_document(file_path, file_name, org_id):
    """Read, chunk, and save document with organization ID."""

    # Extract text from document
    pages = load_document(file_path)

    if not pages:
        raise ValueError("No readable text found")

    # Split document into chunks
    chunks = make_chunks(pages, file_name)

    # Add organization ID to every chunk
    for chunk in chunks:
         chunk["metadata"]["org_id"] = org_id
         chunk["id"] = org_id + "_" + chunk["id"]

    # Save chunks in ChromaDB
    save_chunks(chunks)

    return len(chunks)



def build_prompt(question, found_chunks):
    """
    Grounding: we give the LLM the numbered chunks and tell it to answer ONLY from them.
    The numbers [1], [2]... let the LLM cite its sources.
    """
    context = ""
    for number, chunk in enumerate(found_chunks, start=1):
        context += f"[{number}] (file: {chunk['source']}, page {chunk['page']})\n{chunk['text']}\n\n"

    return (
        "Answer the question using ONLY the context below.\n"
        "After each fact, add the source number like [1] or [2].\n"
        "If the answer is not in the context, say exactly: "
        "\"I could not find this in the uploaded documents.\"\n\n"
        f"CONTEXT:\n{context}\n"
        f"QUESTION: {question}"
    )



def answer_question(question,org_id):
    """Search -> build prompt -> ask Groq -> return answer with its sources."""
    found_chunks = search(question, org_id)
    if not found_chunks:
        return {"answer": "Please upload a document first.", "sources": []}

    client = Groq(api_key=GROQ_API_KEY)
    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[{"role": "user", "content": build_prompt(question, found_chunks)}],
        temperature=0.2,  # low = less guessing, more factual
    )
    return {"answer": response.choices[0].message.content, "sources": found_chunks}
