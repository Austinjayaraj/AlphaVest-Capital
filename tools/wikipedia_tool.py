import wikipedia
import logging
from typing import Dict, Any

def search_wikipedia(query: str) -> str:
    """
    Searches Wikipedia for the given query and returns a summary of the most relevant page.
    """
    try:
        # Search for pages matching the query
        search_results = wikipedia.search(query)
        if not search_results:
            return "No Wikipedia article found for the query."
        
        # Get the summary of the first search result
        best_match = search_results[0]
        summary = wikipedia.summary(best_match, sentences=5)
        return f"Wikipedia Summary for '{best_match}':\n\n{summary}"
        
    except wikipedia.exceptions.DisambiguationError as e:
        # If ambiguous, try the first option
        try:
            if e.options:
                first_option = e.options[0]
                summary = wikipedia.summary(first_option, sentences=5)
                return f"Wikipedia Summary for '{first_option}':\n\n{summary}"
        except Exception:
            pass
        return f"Multiple Wikipedia entries found for query '{query}': {', '.join(e.options[:5])}"
        
    except wikipedia.exceptions.PageError:
        return f"No page found on Wikipedia for the query '{query}'."
        
    except Exception as e:
        logging.error(f"Wikipedia search failed: {str(e)}")
        return f"Wikipedia search failed: {str(e)}"
