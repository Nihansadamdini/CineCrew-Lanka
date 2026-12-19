from retrieval.profileRAG import retrieve_actor_info


query = "Female actor with singing and dancing skills"

results = retrieve_actor_info(query)

print("\n========== RETRIEVED ACTORS ==========\n")

for result in results:
    print("Metadata:", result.metadata)
    print(result.page_content)
    print("----------------------------------------")