import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")
print(f"Using API key: {api_key[:6]}...{api_key[-6:] if len(api_key) > 12 else ''}")

genai.configure(api_key=api_key)

print("\nListing available models:")
try:
    models = genai.list_models()
    for m in models:
        print(f"- {m.name} (supports: {m.supported_generation_methods})")
except Exception as e:
    print(f"❌ Error: {str(e)}")
