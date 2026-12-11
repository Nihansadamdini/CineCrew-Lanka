def calculate_actor_score(actor, requirements):
    """
    Calculate how well an actor matches the casting requirements.
    """

    score = 0

    # 1. Skill matching
    required_skills = [
        skill.lower()
        for skill in requirements["skills"]
    ]

    matching_skills = [
        skill
        for skill in required_skills
        if skill in actor["skills"]
    ]

    score += len(matching_skills) * 10

    # 2. Language matching
    required_languages = [
        language.lower()
        for language in requirements["languages"]
    ]

    matching_languages = [
        language
        for language in required_languages
        if language in actor["languages"]
    ]

    score += len(matching_languages) * 5

    # 3. Experience
    experience = int(actor["experience"].split()[0])

    score += experience * 2

    return score

def rank_actors(actors, requirements):
    """
    Rank eligible actors from highest score to lowest score.
    """

    ranked_actors = []

    for actor in actors:

        score = calculate_actor_score(actor, requirements)

        actor["score"] = score

        ranked_actors.append(actor)

    # Sort actors by score (highest first)
    ranked_actors.sort(
        key=lambda actor: actor["score"],
        reverse=True
    )

    return ranked_actors