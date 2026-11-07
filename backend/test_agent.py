
import pandas as pd

from agents.analyst import DataAnalystAgent


df = pd.DataFrame({
    "Region": [
        "South", "North", "West",
        "South", "West"
    ],
    "Revenue": [
        50000, 20000, 60000,
        15000, 30000
    ],
    "Customers": [
        100, 50, 120, 40, 80
    ]
})


agent = DataAnalystAgent(df)


questions = [
    "Explain the dataset structure.",

    "Which region generated the highest total revenue?",

    "Show me the top 3 revenue records.",

    "Are there any missing values?",

    "Check whether duplicate rows exist.",

    "Find unusual values in the Revenue column using IQR.",

    "Generate a bar chart of revenue by region.",

    "Calculate average revenue by region."
]


for question in questions:

    print("\n" + "=" * 60)
    print("QUESTION:", question)

    try:
        answer = agent.ask(question)
        print("AI ANSWER:", answer)

    except Exception as error:
        print("ERROR:", error)
