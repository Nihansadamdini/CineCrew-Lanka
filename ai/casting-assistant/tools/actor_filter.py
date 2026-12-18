
def parse_actor_profile(document):
    """
    Convert a LangChain Document into an actor dictionary.
    """

    actor = {}

    for line in document.page_content.splitlines():

        if ":" in line:
            key, value = line.split(":", 1)
            actor[key.strip().lower()] = value.strip()

    # Convert age into an integer
    actor["age"] = int(actor["age"])

    # Convert skills into a list
    actor["skills"] = [
        skill.strip().lower()
        for skill in actor["skills"].split(",")
    ]

    # Convert languages into a list
    actor["languages"] = [
        language.strip().lower()
        for language in actor["languages"].split(",")
    ]

    return actor


def filter_actors(actors, requirements):
    """
    Filter actors according to casting requirements.
    """

    eligible_actors = []

    for document in actors:

        actor = parse_actor_profile(document)

        # 1. Gender filtering
        if actor["gender"].lower() != requirements["gender"].lower():
            continue

        # 2. Age filtering
        if actor["age"] < requirements["min_age"]:
            continue

        if actor["age"] > requirements["max_age"]:
            continue

        # 3. Skills filtering
        required_skills = [
            skill.lower()
            for skill in requirements["skills"]
        ]

        if not all(skill in actor["skills"] for skill in required_skills):
            continue

        # 4. Languages filtering
        required_languages = [
            language.lower()
            for language in requirements["languages"]
        ]

        if not all(language in actor["languages"] for language in required_languages):
            continue

        # 5. Availability filtering
        required_availability = requirements["availability"].lower()

        if required_availability in ["available", "available for filming"]:
            if actor["availability"].lower() != "available":
                continue

        elif required_availability in ["not available", "unavailable"]:
            if actor["availability"].lower() != "not available":
                continue

        # Actor passed all filtering conditions
        eligible_actors.append(actor)

    return eligible_actors
