
from retrieval.profileRAG import retrieve_actor_info
from tools.actor_filter import filter_actors
from tools.actor_ranking import rank_actors
from agent.requirement_agent import analyze_requirements


def validate_requirements(requirements):

    # 1. Check whether all required fields exist
    required_fields = [
        "gender",
        "min_age",
        "max_age",
        "skills",
        "languages",
        "availability"
    ]

    for field in required_fields:
        if field not in requirements:
            raise ValueError(f"Missing required field: {field}")

    # 2. Check gender
    if requirements["gender"] is None:
        raise ValueError("Gender is required.")

    if not isinstance(requirements["gender"], str):
        raise ValueError("Gender must be text.")

    requirements["gender"] = requirements["gender"].lower().strip()

    if requirements["gender"] not in ["male", "female"]:
        raise ValueError("Gender must be either male or female.")

    # 3. Check minimum age
    if requirements["min_age"] is None:
        raise ValueError("Minimum age is required.")

    # 4. Check maximum age
    if requirements["max_age"] is None:
        raise ValueError("Maximum age is required.")

    # 5. Check age data types
    if type(requirements["min_age"]) != int:
        raise ValueError("Minimum age must be a number.")

    if type(requirements["max_age"]) != int:
        raise ValueError("Maximum age must be a number.")

    # 6. Check age range
    if requirements["min_age"] > requirements["max_age"]:
        raise ValueError(
            "Minimum age cannot be greater than maximum age."
        )

    if requirements["min_age"] < 1 or requirements["max_age"] > 100:
        raise ValueError("Age must be between 1 and 100.")

    # 7. Check skills
    if not isinstance(requirements["skills"], list):
        raise ValueError("Skills must be provided as a list.")

    if not all(isinstance(skill, str) for skill in requirements["skills"]):
        raise ValueError("Every skill must be text.")

    if not requirements["skills"]:
        raise ValueError("At least one skill is required.")

    requirements["skills"] = [
        skill.strip().lower()
        for skill in requirements["skills"]
    ]

    if not all(requirements["skills"]):
        raise ValueError("Skills cannot contain empty values.")

    # 8. Check languages
    if not isinstance(requirements["languages"], list):
        raise ValueError("Languages must be provided as a list.")

    if not all(isinstance(language, str) for language in requirements["languages"]):
        raise ValueError("Every language must be text.")

    if not requirements["languages"]:
        raise ValueError("At least one language is required.")

    requirements["languages"] = [
        language.strip().lower()
        for language in requirements["languages"]
    ]

    if not all(requirements["languages"]):
        raise ValueError("Languages cannot contain empty values.")

    # 9. Check availability
    if requirements["availability"] is None:
        raise ValueError("Availability is required.")

    if not isinstance(requirements["availability"], str):
        raise ValueError("Availability must be text.")

    requirements["availability"] = (
        requirements["availability"].lower().strip()
    )

    if requirements["availability"] not in [
        "available",
        "available for filming",
        "not available",
        "unavailable"
    ]:
        raise ValueError("Invalid availability value.")

    return True


def run_casting_pipeline(requirements):

    # Step 1: Generate a search query
    query = (
        f"Find a {requirements['gender']} actor "
        f"aged {requirements['min_age']} to {requirements['max_age']} "
        f"with skills in {', '.join(requirements['skills'])} "
        f"who speaks {', '.join(requirements['languages'])}"
    )

    # Step 2: Retrieve relevant actors
    retrieved_actors = retrieve_actor_info(query)

    # Step 3: Filter eligible actors
    eligible_actors = filter_actors(
        retrieved_actors,
        requirements
    )

    # Step 4: Rank eligible actors
    ranked_actors = rank_actors(
        eligible_actors,
        requirements
    )

    # Step 5: Return results
    return ranked_actors



def run_casting_from_description(casting_description):

    try:
        # Step 1: Analyze the casting description
        requirements = analyze_requirements(casting_description)

        # Step 2: Validate extracted requirements
        validate_requirements(requirements)

    except ValueError as error:
        print(f"\nCasting request failed: {error}")
        return []

    print("\n========== EXTRACTED REQUIREMENTS ==========\n")
    print(requirements)

    # Step 3: Run the casting pipeline
    ranked_actors = run_casting_pipeline(requirements)

    return ranked_actors

