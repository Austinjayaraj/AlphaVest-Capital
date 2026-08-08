import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file
load_dotenv()

# Base directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Data directories
DATA_DIR = BASE_DIR / "data"
UPLOAD_DIR = DATA_DIR / "uploads"
REPORT_DIR = DATA_DIR / "generated_reports"
CHROMA_DIR = DATA_DIR / "chroma"
DB_PATH = DATA_DIR / "alphavest.db"

# Create directories if they do not exist
for directory in [DATA_DIR, UPLOAD_DIR, REPORT_DIR, CHROMA_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# Environment settings
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai").lower()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

# Gmail settings
GMAIL_CLIENT_ID = os.getenv("GMAIL_CLIENT_ID")
GMAIL_CLIENT_SECRET = os.getenv("GMAIL_CLIENT_SECRET")
GOOGLE_DRIVE_FOLDER_ID = os.getenv("GOOGLE_DRIVE_FOLDER_ID")

def get_llm(provider: str = None, temperature: float = 0.0):
    """
    Returns the appropriate LangChain ChatModel based on selected provider.
    Falls back to other providers if the selected one lacks an API key.
    """
    if provider is None:
        provider = LLM_PROVIDER

    provider = provider.lower()

    if provider == "openai" and OPENAI_API_KEY:
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            model="gpt-4o-mini",
            temperature=temperature,
            api_key=OPENAI_API_KEY
        )
    elif provider == "anthropic" and ANTHROPIC_API_KEY:
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic(
            model="claude-3-5-sonnet-20240620",
            temperature=temperature,
            api_key=ANTHROPIC_API_KEY
        )
    elif provider == "google" and GOOGLE_API_KEY:
        from langchain_google_genai import ChatGoogleGenerativeAI
        return ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",
            temperature=temperature,
            google_api_key=GOOGLE_API_KEY
        )
    elif provider == "groq" and GROQ_API_KEY:
        from langchain_groq import ChatGroq
        return ChatGroq(
            model="llama-3.3-70b-versatile",
            temperature=temperature,
            groq_api_key=GROQ_API_KEY
        )
    
    # Graceful fallback logic
    available_keys = {
        "openai": OPENAI_API_KEY,
        "anthropic": ANTHROPIC_API_KEY,
        "google": GOOGLE_API_KEY,
        "groq": GROQ_API_KEY
    }
    
    for key_provider, api_key in available_keys.items():
        if api_key:
            return get_llm(provider=key_provider, temperature=temperature)
            
    # If absolutely no API keys are available, return a mock LLM or raise error
    raise ValueError(
        "No LLM API keys found. Please configure OPENAI_API_KEY, ANTHROPIC_API_KEY, GOOGLE_API_KEY, or GROQ_API_KEY in your .env file."
    )

def check_system_status():
    """
    Returns a dictionary of connected service statuses.
    """
    status = {
        "OpenAI API": "Configured" if OPENAI_API_KEY else "Missing Key",
        "Anthropic API": "Configured" if ANTHROPIC_API_KEY else "Missing Key",
        "Gemini API": "Configured" if GOOGLE_API_KEY else "Missing Key",
        "Groq API": "Configured" if GROQ_API_KEY else "Missing Key",
        "Tavily Search": "Configured" if TAVILY_API_KEY else "Missing Key (Falling back to DuckDuckGo/Wikipedia)",
        "Gmail Client": "Configured" if GMAIL_CLIENT_ID and GMAIL_CLIENT_SECRET else "Missing Credentials",
        "Google Drive": "Configured" if GOOGLE_DRIVE_FOLDER_ID else "Missing Folder ID",
        "SQLite Database": "Ready",
        "ChromaDB": "Ready"
    }
    return status
