import pandas as pd

from agents.analyst import DataAnalystAgent

df = pd.DataFrame({
    "Region": ["South", "North", "West", "South", "West"],
    "Revenue": [50000, 20000, 60000, 15000, 30000],
    "Customers": [100, 50, 120, 40, 80]
})

agent = DataAnalystAgent(df)

answer = agent.ask(
    "Generate a bar chart of revenue by region."
)

print(answer)

if agent.last_chart_json:
    print("Chart JSON generated successfully!")
else:
    print("Chart was not generated.")