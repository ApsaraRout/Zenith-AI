import os
from dotenv import load_dotenv

from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_openai import ChatOpenAI

from langchain_classic.chains import RetrievalQA


load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")


embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)


vector_store = Chroma(
    persist_directory="data/chroma_db",
    embedding_function=embedding_model
)


retriever = vector_store.as_retriever()


llm = ChatOpenAI(
    model="openrouter/free",
    openai_api_key=OPENROUTER_API_KEY,
    openai_api_base="https://openrouter.ai/api/v1",
)


qa_chain = RetrievalQA.from_chain_type(
    llm=llm,
    retriever=retriever,
    chain_type="stuff"
)


print("PDF VoiceBot Ready!")
print("Type 'exit' to quit\n")


while True:

    query = input("You: ")

    if query.lower() == "exit":
        break

    response = qa_chain.invoke({"query": query})
    print("\nBot:", response["result"])
    print("\n")