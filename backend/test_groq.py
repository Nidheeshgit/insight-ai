from services.llm_service import client, MODEL

response = client.chat.completions.create(
    model=MODEL,
    messages=[
        {
            "role": "user",
            "content": "Explain what a CSV file is in two sentences."
        }
    ]
)

print(response.choices[0].message.content)