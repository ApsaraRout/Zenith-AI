from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

# EMBEDDING MODEL

embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# CHROMA DATABASE

vector_db = Chroma(
    persist_directory="./memory",
    embedding_function=embedding_model
)

def add_text_to_db(text):

    vector_db.add_texts([text])

def search_db(query):

    results = vector_db.similarity_search(
        query,
        k=5
    )

    return results