
from retrieval.profileRAG import retrieve_actor_info
from tools.actor_filter import filter_actors


# Casting requirements
requirements = {
    "gender": "male",
    "min_age": 25,
    "max_age": 35,
    "skills": ["martial arts", "action acting"],
    "languages": ["sinhala", "english"],
    "availability": "available for filming"
}


# Generate search query
query = (
    f"Find a {requirements['gender']} actor "
    f"aged {requirements['min_age']} to {requirements['max_age']} "
    f"with skills in {', '.join(requirements['skills'])}"
)


# Step 1: Retrieve actors using metadata filters
retrieved_actors = retrieve_actor_info(query, requirements)


print("\n========== RETRIEVED ACTORS ==========\n")

for actor in retrieved_actors:
    print(actor.page_content)
    print("----------------------------------------")


# Step 2: Filter eligible actors
eligible_actors = filter_actors(
    retrieved_actors,
    requirements
)


print("\n========== ELIGIBLE ACTORS ==========\n")

for actor in eligible_actors:

    print("Name:", actor["name"])
    print("Age:", actor["age"])
    print("Gender:", actor["gender"])
    print("Skills:", actor["skills"])
    print("Languages:", actor["languages"])
    print("Availability:", actor["availability"])

    print("----------------------------------------")
