from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

from pdf_loader import load_pdf
from text_splitter import split_documents


def create_vector_store():

    pdf_path = r"C:/Users/DELL/voicebot/data/pdfs/INDEX.pdf"

    docs = load_pdf(pdf_path)

    chunks = split_documents(docs)

    embedding_model = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embedding_model,
        persist_directory="data/chroma_db"
    )

    print("ChromaDB created successfully!")

    print(f"Stored {len(chunks)} chunks")


if __name__ == "__main__":
    create_vector_store()