
import os
from dotenv import load_dotenv

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI

load_dotenv()


def get_llm_providers():
    providers = []

    google_key = os.getenv("GOOGLE_API_KEY")

    if not google_key:
        raise ValueError("GOOGLE_API_KEY is missing.")

    # Primary: Gemini
    primary = ChatGoogleGenerativeAI(
        model=os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite"),
        google_api_key=google_key,
        temperature=0
    )

    providers.append(primary)

    # Fallback 1: Groq
    groq_key = os.getenv("GROQ_API_KEY")

    if groq_key:
        groq = ChatGroq(
            model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
            api_key=groq_key,
            temperature=0
        )
        providers.append(groq)

    # Fallback 2: OpenRouter
    openrouter_key = os.getenv("OPENROUTER_API_KEY")

    if openrouter_key:
        openrouter = ChatOpenAI(
            model=os.getenv("OPENROUTER_MODEL", "openrouter/free"),
            api_key=openrouter_key,
            base_url=os.getenv(
                "OPENROUTER_BASE_URL",
                "https://openrouter.ai/api/v1"
            ),
            temperature=0
        )
        providers.append(openrouter)

    return providers


# Used by the baseline RAG chain
def get_llm():
    providers = get_llm_providers()

    primary = providers[0]
    fallbacks = providers[1:]

    return primary.with_fallbacks(fallbacks) if fallbacks else primary


# Used by the LangGraph agent
def get_llm_with_tools(tools):
    providers = get_llm_providers()

    # Bind tools to each provider before creating fallback chain
    bound_providers = [
        provider.bind_tools(tools)
        for provider in providers
    ]

    primary = bound_providers[0]
    fallbacks = bound_providers[1:]

    return primary.with_fallbacks(fallbacks) if fallbacks else primary
