from database.chroma_db import add_text_to_db, search_db


def ingest_file(text):   
# Chunking (important for large files)
    chunk_size = 1000
    chunks = []

    for i in range(0, len(text), chunk_size):
        chunks.append(text[i:i + chunk_size])

    for chunk in chunks:
        add_text_to_db(chunk)


def retrieve_context(query):
    results = search_db(query)

    context = ""

    for res in results:
        context += res.page_content + "\n\n"

    return context