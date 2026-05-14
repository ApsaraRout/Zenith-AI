from langchain_text_splitters import RecursiveCharacterTextSplitter
from pdf_loader import load_pdf


def split_documents(documents):
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )

    chunks = text_splitter.split_documents(documents)

    return chunks


if __name__ == "__main__":
    pdf_path = r"C:/Users/DELL/voicebot/data/pdfs/INDEX.pdf"

    docs = load_pdf(pdf_path)

    chunks = split_documents(docs)

    print(f"Total chunks created: {len(chunks)}")

    print("\nFirst chunk:\n")

    print(chunks[0].page_content)