
from tools.actor_ranking import rank_actors


requirements = {
    "skills": ["martial arts", "action acting"],
    "languages": ["sinhala", "english"]
}


actors = [
    {
        "name": "Kasun Perera",
        "skills": ["martial arts", "action acting", "dancing"],
        "languages": ["sinhala", "english"],
        "experience": "5 years",
        "previous_roles": "Action short films, television advertisements"
    },
    {
        "name": "Ravi Senanayake",
        "skills": ["drama", "martial arts", "horseback riding"],
        "languages": ["sinhala", "tamil", "english"],
        "experience": "7 years",
        "previous_roles": "Historical dramas, action short films"
    }
]


ranked_actors = rank_actors(actors, requirements)


print("\n========== ACTOR RANKING RESULTS ==========\n")

for actor in ranked_actors:

    print("Name:", actor["name"])
    print("Score:", actor["score"])
    print("Score breakdown:", actor["score_breakdown"])
    print("----------------------------------------")
