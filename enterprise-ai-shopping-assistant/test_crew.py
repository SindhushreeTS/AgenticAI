from crews.purchase_crew import create_purchase_crew

crew = create_purchase_crew("Samsung S24")

result = crew.kickoff()

print(result)