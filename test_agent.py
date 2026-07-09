from agent.agent import SmartMeterAgent

agent = SmartMeterAgent()

plan = agent.invoke(
    "Show top 10 divisions having maximum solar consumers"
)

print(plan)