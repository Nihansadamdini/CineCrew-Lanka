
from retrieval.profileRAG import retrieve_actor_info
from tools.actor_filter import filter_actors


# 1. Define casting requirements
requirements = {
    "gender": "Male",
    "min_age": 25,
    "max_age": 35,
    "skills": ["martial arts"],
    "languages": ["Sinhala"],
    "availability": "Available"
}


# 2. Search for relevant actors using RAG
query = "Find a male actor aged 25 to 35 with martial arts skills"

retrieved_actors = retrieve_actor_info(query)


# 3. Filter the retrieved actors
eligible_actors = filter_actors(
    retrieved_actors,
    requirements
)


# 4. Display results
print("\n========== ELIGIBLE ACTORS ==========\n")

if eligible_actors:

    for actor in eligible_actors:
        print("Name:", actor["name"])
        print("Age:", actor["age"])
        print("Gender:", actor["gender"])
        print("Skills:", actor["skills"])
        print("Languages:", actor["languages"])
        print("Availability:", actor["availability"])
        print("------------------------------------")

else:
    print("No actors satisfy the casting requirements.")
