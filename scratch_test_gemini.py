import os
import sys
from dotenv import load_dotenv

# Add workspace to path
sys.path.append(os.getcwd())

load_dotenv()

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate

api_key = os.getenv("GOOGLE_API_KEY")
print(f"Testing Gemini API Key: {api_key[:6]}...{api_key[-6:] if len(api_key) > 12 else ''}")

# Common model names to check
models_to_test = [
    "gemini-1.5-flash",
    "gemini-1.5-flash-latest",
    "gemini-pro",
    "gemini-1.5-pro",
    "gemini-1.0-pro",
    "gemini-2.0-flash-exp"
]

prompt = ChatPromptTemplate.from_template("Say hello back to me in one word.")

for model_name in models_to_test:
    print(f"\n--- Testing model: '{model_name}' ---")
    try:
        # We specify max_retries=0 to fail immediately and try the next model
        llm = ChatGoogleGenerativeAI(
            model=model_name,
            temperature=0.0,
            google_api_key=api_key,
            max_retries=0
        )
        
        chain = prompt | llm
        response = chain.invoke({})
        print(f"✅ SUCCESS! Model '{model_name}' responded: '{response.content.strip()}'")
        print(f"\n🎉 Recommended configuration: model='{model_name}'")
        break
        
    except Exception as e:
        print(f"❌ FAILED for '{model_name}': {type(e).__name__} - {str(e)}")
