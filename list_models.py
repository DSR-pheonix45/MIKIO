import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
apiKey = os.getenv("GEMINI_API_KEY")
if not apiKey:
    print("Error: GEMINI_API_KEY not found in .env")
else:
    genai.configure(api_key=apiKey)
    try:
        print("Available models:")
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                print(m.name)
    except Exception as e:
        print(f"Error: {e}")
