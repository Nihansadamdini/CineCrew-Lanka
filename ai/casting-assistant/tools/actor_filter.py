
def parse_actor_profile(document):
    """
    Convert a LangChain Document into an actor dictionary.
    """

    actor = {}

    for line in document.page_content.splitlines():

        if ":" not in line:
            continue

        key, value = line.split(":", 1)

        actor[key.strip().lower()] = value.strip()

    # Convert age into an integer
    actor["age"] = int(actor["age"])

    # Convert skills into a normalized list
    actor["skills"] = [
        skill.strip().lower()
        for skill in actor["skills"].split(",")
    ]

    # Convert languages into a normalized list
    actor["languages"] = [
        language.strip().lower()
        for language in actor["languages"].split(",")
    ]

    # Normalize experience
    actor["experience"] = actor["experience"].strip()

    # Normalize previous roles
    actor["previous_roles"] = actor.get("previous_roles", "").strip()

    # Normalize gender and availability
    actor["gender"] = actor["gender"].strip().lower()
    actor["availability"] = actor["availability"].strip().lower()

    return actor


def filter_actors(actors, requirements):
    """
    Filter actors using hard casting requirements:
    gender, age and availability.

    Skills and languages are handled by the ranking system.
    """

    eligible_actors = []

    required_gender = requirements["gender"].strip().lower()
    required_availability = requirements["availability"].strip().lower()

    for document in actors:

        actor = parse_actor_profile(document)

        # 1. Gender filtering
        if actor["gender"] != required_gender:
            continue

        # 2. Age filtering
        if actor["age"] < requirements["min_age"]:
            continue

        if actor["age"] > requirements["max_age"]:
            continue

        # 3. Availability filtering
        if required_availability in ["available", "available for filming"]:

            if actor["availability"] != "available":
                continue

        elif required_availability in ["not available", "unavailable"]:

            if actor["availability"] != "not available":
                continue

        # Actor passed all hard requirements
        eligible_actors.append(actor)

    return eligible_actors
