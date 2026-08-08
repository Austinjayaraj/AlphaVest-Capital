import os
from pathlib import Path
from dotenv import load_dotenv

# Try to load local .env if present (for local development)
try:
    load_dotenv()
except Exception:
    pass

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

def get_setting(key: str, default: str = None) -> str:
    """
    Unified configuration resolver.
    Looks up configuration values in:
    1. Streamlit Secrets (st.secrets)
    2. OS Environment Variables (os.environ / os.getenv)
    3. Default value
    """
    # 1. Try Streamlit secrets first
    try:
        import streamlit as st
        if hasattr(st, "secrets") and st.secrets is not None:
            if key in st.secrets:
                return st.secrets[key]
            # Case insensitive fallback
            key_lower = key.lower()
            if key_lower in st.secrets:
                return st.secrets[key_lower]
    except Exception:
        pass

    # 2. Try OS environment variables
    val = os.getenv(key)
    if val is not None:
        return val

    return default

# Module-level variable exports resolved at import time
LLM_PROVIDER = get_setting("LLM_PROVIDER", "openai").lower()
OPENAI_API_KEY = get_setting("OPENAI_API_KEY")
ANTHROPIC_API_KEY = get_setting("ANTHROPIC_API_KEY")
GOOGLE_API_KEY = get_setting("GOOGLE_API_KEY")
GROQ_API_KEY = get_setting("GROQ_API_KEY")
TAVILY_API_KEY = get_setting("TAVILY_API_KEY")

# Gmail settings
GMAIL_CLIENT_ID = get_setting("GMAIL_CLIENT_ID")
GMAIL_CLIENT_SECRET = get_setting("GMAIL_CLIENT_SECRET")
GOOGLE_DRIVE_FOLDER_ID = get_setting("GOOGLE_DRIVE_FOLDER_ID")

def get_llm(provider: str = None, temperature: float = 0.0):
    """
    Returns the appropriate LangChain ChatModel based on selected provider.
    Falls back to other providers if the selected one lacks an API key.
    Resolves API keys dynamically to ensure Streamlit Secrets are retrieved.
    """
    if provider is None:
        provider = get_setting("LLM_PROVIDER", "openai")

    provider = provider.lower()

    openai_key = get_setting("OPENAI_API_KEY")
    anthropic_key = get_setting("ANTHROPIC_API_KEY")
    google_key = get_setting("GOOGLE_API_KEY")
    groq_key = get_setting("GROQ_API_KEY")

    if provider == "openai" and openai_key:
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            model="gpt-4o-mini",
            temperature=temperature,
            api_key=openai_key
        )
    elif provider == "anthropic" and anthropic_key:
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic(
            model="claude-3-5-sonnet-20240620",
            temperature=temperature,
            api_key=anthropic_key
        )
    elif provider == "google" and google_key:
        from langchain_google_genai import ChatGoogleGenerativeAI
        return ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",
            temperature=temperature,
            google_api_key=google_key
        )
    elif provider == "groq" and groq_key:
        from langchain_groq import ChatGroq
        return ChatGroq(
            model="llama-3.3-70b-versatile",
            temperature=temperature,
            groq_api_key=groq_key
        )

    # Graceful fallback logic to other active keys
    available_keys = {
        "openai": openai_key,
        "anthropic": anthropic_key,
        "google": google_key,
        "groq": groq_key
    }

    for key_provider, api_key in available_keys.items():
        if api_key:
            return get_llm(provider=key_provider, temperature=temperature)

    # If absolutely no API keys are available, return a descriptive error
    raise ValueError(
        "No LLM API keys found. Please configure OPENAI_API_KEY, ANTHROPIC_API_KEY, GOOGLE_API_KEY, or GROQ_API_KEY in your secrets config."
    )

def check_system_status():
    """
    Returns a dictionary of connected service statuses without exposing raw key values.
    """
    status = {
        "OpenAI API": "Configured" if get_setting("OPENAI_API_KEY") else "Missing Key",
        "Anthropic API": "Configured" if get_setting("ANTHROPIC_API_KEY") else "Missing Key",
        "Gemini API": "Configured" if get_setting("GOOGLE_API_KEY") else "Missing Key",
        "Groq API": "Configured" if get_setting("GROQ_API_KEY") else "Missing Key",
        "Tavily Search": "Configured" if get_setting("TAVILY_API_KEY") else "Missing Key (Falling back to DuckDuckGo/Wikipedia)",
        "Gmail Client": "Configured" if (get_setting("GMAIL_CLIENT_ID") and get_setting("GMAIL_CLIENT_SECRET")) else "Missing Credentials",
        "Google Drive": "Configured" if get_setting("GOOGLE_DRIVE_FOLDER_ID") else "Missing Folder ID",
        "SQLite Database": "Ready",
        "ChromaDB": "Ready"
    }
    return status

def report_secrets_status() -> str:
    """
    Generates a safe diagnostics report of configured keys (Requirement 13).
    Guarantees no values are ever exposed.
    """
    keys = ["GROQ_API_KEY", "OPENAI_API_KEY", "ANTHROPIC_API_KEY", "GOOGLE_API_KEY", "TAVILY_API_KEY"]
    report_lines = []
    for k in keys:
        status = "configured" if get_setting(k) else "not configured"
        report_lines.append(f"{k}: {status}")
    return "\n".join(report_lines)
