from langchain_community.document_loaders import PyPDFLoader

def load_pdf(pdf_path):
    loader = PyPDFLoader(pdf_path)
    documents = loader.load()

    return documents


if __name__ == "__main__":
    pdf_path = r"C:/Users/DELL/voicebot/data/pdfs/INDEX.pdf"

    docs = load_pdf(pdf_path)

    print(f"Loaded {len(docs)} pages")

    print("\nFirst page content:\n")
    print(docs[0].page_content[:500])