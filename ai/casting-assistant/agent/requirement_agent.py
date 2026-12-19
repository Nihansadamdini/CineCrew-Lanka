import json
from langchain_ollama import ChatOllama

model = ChatOllama(
    model="llama3.2",
    temperature=0
)

system_prompt = """
You are an AI casting requirement analysis assistant.

Extract the following information from the user's casting description:

1. gender
2. min_age
3. max_age
4. skills
5. languages
6. availability

Rules:
- Return ONLY valid JSON.
- Do not include Markdown or explanations.
- Use numbers for min_age and max_age.
- Use arrays for skills and languages.
- Use null when information is not provided.
- Never invent missing information.

Use this exact JSON structure:

{
    "gender": null,
    "min_age": null,
    "max_age": null,
    "skills": [],
    "languages": [],
    "availability": null
}
"""


def analyze_requirements(casting_description):

    try:
        response = model.invoke(
            [
                ("system", system_prompt),
                ("human", casting_description)
            ]
        )

        requirements = json.loads(response.content)

        return requirements

    except Exception as error:
        raise RuntimeError(
            f"AI requirement analysis failed: {error}"
        ) from error
