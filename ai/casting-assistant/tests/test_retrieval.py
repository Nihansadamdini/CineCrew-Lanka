
from retrieval.profileRAG import retrieve_actor_info


requirements = {
    "gender": "male",
    "min_age": 25,
    "max_age": 35,
    "skills": ["martial arts", "action acting"],
    "languages": ["sinhala", "english"],
    "availability": "available for filming"
}

query = "Male actor with martial arts and action acting skills"

results = retrieve_actor_info(query, requirements)


print("\n========== RETRIEVED ACTORS ==========\n")

for result in results:

    print("Metadata:", result.metadata)
    print(result.page_content)
    print("----------------------------------------")
