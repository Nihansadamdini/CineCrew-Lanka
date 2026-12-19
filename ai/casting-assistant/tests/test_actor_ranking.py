from retrieval.profileRAG import retrieve_actor_info
from tools.actor_filter import filter_actors
from tools.actor_ranking import rank_actors


# 1. Define casting requirements
requirements = {
    "gender": "Male",
    "min_age": 25,
    "max_age": 35,
    "skills": ["martial arts"],
    "languages": ["Sinhala"],
    "availability": "Available"
}


# 2. Retrieve relevant actors
query = "Find a male actor aged 25 to 35 with martial arts skills"

retrieved_actors = retrieve_actor_info(query)


# 3. Filter eligible actors
eligible_actors = filter_actors(
    retrieved_actors,
    requirements
)


# 4. Rank eligible actors
ranked_actors = rank_actors(
    eligible_actors,
    requirements
)


# 5. Display ranked actors
print("\n========== RANKED ACTORS ==========\n")

for actor in ranked_actors:

    print("Name:", actor["name"])
    print("Score:", actor["score"])
    print("Experience:", actor["experience"])
    print("Skills:", actor["skills"])
    print("------------------------------------")