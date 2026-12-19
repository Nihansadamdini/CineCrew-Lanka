
import os

from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma


# 1. Create embedding model
embeddings = OllamaEmbeddings(
    model="nomic-embed-text:latest"
)


# 2. Define database location
database_path = "./chroma_data"


# 3. Create or load ChromaDB
if not os.path.exists(f"{database_path}/chroma.sqlite3"):

    loader = TextLoader("./data/profileData.txt")
    documents = loader.load()

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )

    chunks = text_splitter.split_documents(documents)

    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=database_path
    )

else:

    vectorstore = Chroma(
        persist_directory=database_path,
        embedding_function=embeddings
    )


# 4. Create retriever
retriever = vectorstore.as_retriever(
    search_kwargs={"k": 2}
)


# 5. Reusable retrieval function
def retrieve_actor_info(query: str):
    return retriever.invoke(query)
