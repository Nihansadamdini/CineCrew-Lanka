
import re


def calculate_actor_score(actor, requirements):
    """
    Calculate an actor's match score out of 100.

    Skills:              40 points
    Languages:           20 points
    Experience:          25 points
    Previous roles:      15 points
    """

    score_breakdown = {}

    # --------------------------------------------------
    # 1. SKILL MATCHING - 40 POINTS
    # --------------------------------------------------

    required_skills = [
        skill.strip().lower()
        for skill in requirements["skills"]
    ]

    actor_skills = [
        skill.strip().lower()
        for skill in actor["skills"]
    ]

    matching_skills = [
        skill
        for skill in required_skills
        if skill in actor_skills
    ]

    if required_skills:
        skill_score = (
            len(matching_skills) / len(required_skills)
        ) * 40
    else:
        skill_score = 0

    score_breakdown["skills"] = round(skill_score, 2)

    # --------------------------------------------------
    # 2. LANGUAGE MATCHING - 20 POINTS
    # --------------------------------------------------

    required_languages = [
        language.strip().lower()
        for language in requirements["languages"]
    ]

    actor_languages = [
        language.strip().lower()
        for language in actor["languages"]
    ]

    matching_languages = [
        language
        for language in required_languages
        if language in actor_languages
    ]

    if required_languages:
        language_score = (
            len(matching_languages) / len(required_languages)
        ) * 20
    else:
        language_score = 0

    score_breakdown["languages"] = round(language_score, 2)

    # --------------------------------------------------
    # 3. EXPERIENCE - 25 POINTS
    # --------------------------------------------------

    experience_text = actor["experience"]

    experience_match = re.search(r"\d+", experience_text)

    experience_years = (
        int(experience_match.group())
        if experience_match
        else 0
    )

    # Maximum experience score is reached at 10 years.
    experience_score = min(experience_years / 10, 1) * 25

    score_breakdown["experience"] = round(experience_score, 2)

    # --------------------------------------------------
    # 4. PREVIOUS ROLE RELEVANCE - 15 POINTS
    # --------------------------------------------------

    previous_roles = actor.get("previous_roles", "").lower()

    # Compare the required skills with previous acting roles.
    matching_role_skills = []

    for skill in required_skills:

        skill_words = skill.split()

        # A role is relevant if it contains the full skill
        # or at least one meaningful word from that skill.
        if skill in previous_roles or any(
            word in previous_roles
            for word in skill_words
        ):
            matching_role_skills.append(skill)

    if required_skills:
        role_score = (
            len(matching_role_skills) / len(required_skills)
        ) * 15
    else:
        role_score = 0

    score_breakdown["previous_roles"] = round(role_score, 2)

    # --------------------------------------------------
    # 5. FINAL SCORE
    # --------------------------------------------------

    total_score = sum(score_breakdown.values())

    return round(total_score, 2), score_breakdown


def rank_actors(actors, requirements):
    """
    Rank eligible actors from highest score to lowest score.
    """

    ranked_actors = []

    for actor in actors:

        score, score_breakdown = calculate_actor_score(
            actor,
            requirements
        )

        # Store the score and individual scoring details
        actor["score"] = score
        actor["score_breakdown"] = score_breakdown

        ranked_actors.append(actor)

    # Sort actors by highest score first
    ranked_actors.sort(
        key=lambda actor: actor["score"],
        reverse=True
    )

    return ranked_actors
