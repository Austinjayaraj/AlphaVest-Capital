from typing import List
from models.schemas import Source
from config.settings import get_setting

def search_web(query: str, max_results: int = 5) -> List[Source]:
    """
    Searches the web for the given query. Uses Tavily if API key is present,
    otherwise falls back to DuckDuckGo search.
    """
    tavily_key = get_setting("TAVILY_API_KEY")
    sources = []
    
    if tavily_key:
        try:
            from langchain_community.utilities.tavily_search import TavilySearchAPIWrapper
            wrapper = TavilySearchAPIWrapper(tavily_api_key=tavily_key)
            results = wrapper.results(query, max_results=max_results)
            for res in results:
                sources.append(Source(
                    title=res.get("title", "Web Result"),
                    url=res.get("url"),
                    source_name="Tavily Search",
                    snippet=res.get("content", "")
                ))
            return sources
        except Exception as e:
            # Fall back to DuckDuckGo if Tavily fails
            pass
            
    # Fallback to DuckDuckGo search
    try:
        from duckduckgo_search import DDGS
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))
            for res in results:
                sources.append(Source(
                    title=res.get("title", "Web Result"),
                    url=res.get("href"),
                    source_name="DuckDuckGo Search",
                    snippet=res.get("body", "")
                ))
        return sources
    except Exception as e:
        # If both fail, return empty list or mock list in development/sandbox
        # For a professional application, we log the error and return empty list
        import logging
        logging.error(f"Web search failed: {str(e)}")
        return []
