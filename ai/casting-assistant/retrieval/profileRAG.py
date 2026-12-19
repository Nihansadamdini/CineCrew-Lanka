
import os

from langchain_community.document_loaders import TextLoader
from langchain_core.documents import Document
from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma


# 1. Create embedding model
embeddings = OllamaEmbeddings(
    model="nomic-embed-text:latest"
)


# 2. Define database location
database_path = "./chroma_data"

def extract_actor_metadata(profile):

    metadata = {}

    for line in profile.splitlines():

        if ":" not in line:
            continue

        key, value = line.split(":", 1)

        key = key.strip().lower()
        value = value.strip()

        if key == "actor_id":
            metadata["actor_id"] = value

        elif key == "gender":
            metadata["gender"] = value.lower()

        elif key == "age":
            metadata["age"] = int(value)

        elif key == "availability":
            metadata["availability"] = value.lower()

    return metadata


# 3. Create or load ChromaDB
if not os.path.exists(f"{database_path}/chroma.sqlite3"):

    loader = TextLoader("./data/profileData.txt")
    documents = loader.load()

    # Split the file using the actor separator
    actor_profiles = documents[0].page_content.split("---")

    # Create one LangChain document for each actor
    actor_documents = [
    Document(
        page_content=profile.strip(),
        metadata=extract_actor_metadata(profile)
    )
    for profile in actor_profiles
    if profile.strip()
]

    vectorstore = Chroma.from_documents(
    documents=actor_documents,
    embedding=embeddings,
    persist_directory=database_path)

else:

    vectorstore = Chroma(
        persist_directory=database_path,
        embedding_function=embeddings
    )


# 4. Create retriever
retriever = vectorstore.as_retriever(
    search_kwargs={"k": 5}
)

print("Total actor documents:", vectorstore._collection.count())

# 5. Reusable retrieval function
def retrieve_actor_info(query: str):
    return retriever.invoke(query)
