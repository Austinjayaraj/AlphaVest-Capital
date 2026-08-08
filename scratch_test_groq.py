import os
import sys
from dotenv import load_dotenv

# Add workspace to path
sys.path.append(os.getcwd())

load_dotenv()

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate

api_key = os.getenv("GROQ_API_KEY")
print(f"Testing Groq API Key: {api_key[:6]}...{api_key[-6:] if len(api_key) > 12 else ''}")

# Active Groq models to test
models_to_test = [
    "llama-3.3-70b-versatile",
    "llama-3.1-8b-instant",
    "mixtral-8x7b-32768"
]

prompt = ChatPromptTemplate.from_template("Say hello back to me in one word.")

for model_name in models_to_test:
    print(f"\n--- Testing model: '{model_name}' ---")
    try:
        llm = ChatGroq(
            model=model_name,
            temperature=0.0,
            groq_api_key=api_key
        )
        chain = prompt | llm
        response = chain.invoke({})
        print(f"✅ SUCCESS! Response: '{response.content.strip()}'")
        print(f"🎉 Recommended configuration model name: '{model_name}'")
        break
    except Exception as e:
        print(f"❌ FAILED for '{model_name}': {type(e).__name__} - {str(e)}")
