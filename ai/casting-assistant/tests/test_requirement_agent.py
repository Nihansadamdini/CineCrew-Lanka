from agent.requirement_agent import analyze_requirements


# Example casting description
casting_description = """
I need a male actor between 25 and 35 years old.
He must know martial arts and action acting.
He should speak Sinhala and English.
"""


# Send the description to Llama 3.2
result = analyze_requirements(casting_description)


# Display the AI response
print("\n========== AI REQUIREMENT ANALYSIS ==========\n")
print(result)