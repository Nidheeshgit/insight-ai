import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

# Load .env from backend directory
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

api_key = os.getenv("GROQ_API_KEY", "")

if not api_key:
    # Check parent directory fallback
    parent_env = Path(__file__).resolve().parent.parent.parent / ".env"
    load_dotenv(dotenv_path=parent_env)
    api_key = os.getenv("GROQ_API_KEY", "")

if not api_key:
    raise ValueError(f"GROQ_API_KEY is missing from {env_path}")

client = Groq(api_key=api_key)

MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")


def ask_llm(question, tools=None):
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are an AI data analyst. "
                    "Analyze user questions using available tools. "
                    "Never invent dataset values. "
                    "Explain calculations using actual tool results."
                ),
            },
            {"role": "user", "content": question},
        ],
        tools=tools or [],
    )
    return response
