import os
import requests
from dotenv import load_dotenv

load_dotenv()
groqKey = os.getenv("GROQ_API_KEY")

if not groqKey:
    print("No GROQ_API_KEY in .env")
else:
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {groqKey}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "llama3-8b-8192",
        "messages": [
            {"role": "user", "content": "Hello, this is a test from MIKIO."}
        ]
    }
    try:
        res = requests.post(url, headers=headers, json=payload, timeout=10)
        print(f"Status: {res.status_code}")
        print(f"Response: {res.text}")
    except Exception as e:
        print(f"Error: {e}")
