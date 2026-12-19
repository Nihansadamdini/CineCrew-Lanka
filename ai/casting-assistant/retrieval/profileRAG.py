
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


# 3. Extract metadata from each actor profile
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


# 4. Create or load ChromaDB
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
        persist_directory=database_path
    )

else:

    vectorstore = Chroma(
        persist_directory=database_path,
        embedding_function=embeddings
    )


print("Total actor documents:", vectorstore._collection.count())


# 5. Reusable retrieval function with metadata filtering
def retrieve_actor_info(query: str, requirements: dict):

    conditions = []

    # Gender filter
    gender = requirements.get("gender")

    if gender:
        conditions.append({
            "gender": gender.lower()
        })

    # Minimum age filter
    min_age = requirements.get("min_age")

    if min_age is not None:
        conditions.append({
            "age": {"$gte": min_age}
        })

    # Maximum age filter
    max_age = requirements.get("max_age")

    if max_age is not None:
        conditions.append({
            "age": {"$lte": max_age}
        })

    # Availability filter
    availability = requirements.get("availability")

    if availability:

        availability = availability.lower()

        # Normalize requirement agent output
        if availability == "available for filming":
            availability = "available"

        elif availability == "unavailable":
            availability = "not available"

        conditions.append({
            "availability": availability
        })

    # Combine metadata conditions
    if len(conditions) == 1:
        search_filter = conditions[0]

    elif len(conditions) > 1:
        search_filter = {
            "$and": conditions
        }

    else:
        search_filter = None

    # Create retriever with metadata filters
    filtered_retriever = vectorstore.as_retriever(
        search_kwargs={
            "k": 5,
            "filter": search_filter
        }
    )

    return filtered_retriever.invoke(query)
