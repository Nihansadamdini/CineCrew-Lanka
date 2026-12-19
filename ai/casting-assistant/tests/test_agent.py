from casting_pipeline import run_casting_from_description
from casting_pipeline import validate_requirements


casting_description = """
I need a male actor between 25 and 35 years old.
He must know martial arts and action acting.
He should speak Sinhala and English.
He must be available for filming.
"""


results = run_casting_from_description(casting_description)


print("\n========== FINAL CASTING RESULTS ==========\n")

for actor in results:

    print(f"Name: {actor['name']}")
    print(f"Age: {actor['age']}")
    print(f"Score: {actor['score']}")
    print(f"Experience: {actor['experience']}")
    print("-" * 40)

print("\n========== VALIDATION TEST ==========\n")

invalid_requirements = {
    "gender": "male",
    "min_age": 40,
    "max_age": 25,
    "skills": ["martial arts"],
    "languages": ["Sinhala"],
    "availability": "available"
}

try:
    validate_requirements(invalid_requirements)
    print("Requirements are valid.")

except ValueError as error:
    print(f"Validation Error: {error}")

print("\n========== MISSING FIELD TEST ==========\n")

incomplete_requirements = {
    "gender": "male",
    "min_age": 25,
    "max_age": 35
}

try:
    validate_requirements(incomplete_requirements)

except ValueError as error:
    print(f"Validation Error: {error}")