"""
chunker.py
STEP 2: Chunking and metadata.
A big document is cut into small pieces (chunks). Each chunk also carries
metadata (file name + page number) so we can show the source later.
"""
from config import CHUNK_SIZE, CHUNK_OVERLAP


def split_text(text, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    """Cut one long text into overlapping chunks. We cut at a space, never in the middle of a word."""
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        if end < len(text):
            last_space = text.rfind(" ", start, end)
            if last_space > start + chunk_size // 2:
                end = last_space
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end >= len(text):
            break
        start = end - overlap  # go back a little so chunks overlap
    return chunks


def make_chunks(pages, file_name):
    """
    Turn all pages into chunks with metadata.
    Returns a list like: {"id": "...", "text": "...", "metadata": {"source": ..., "page": ...}}
    """
    all_chunks = []
    for page in pages:
        for number, piece in enumerate(split_text(page["text"])):
            all_chunks.append({
                "id": f"{file_name}-p{page['page']}-c{number}",
                "text": piece,
                "metadata": {"source": file_name, "page": page["page"]},
            })
    return all_chunks
