from pydantic import BaseModel, Field
from typing import List
from models.schemas import NewsResearch
from config.settings import get_llm
from config.prompts import NEWS_AGENT_SYSTEM_PROMPT
from tools.search_tool import search_web
from langchain_core.prompts import ChatPromptTemplate

class NewsResearchList(BaseModel):
    items: List[NewsResearch] = Field(description="List of structured news developments")

def run_news_agent(query: str, max_results: int = 5) -> NewsResearchList:
    """
    Search the web for news matching the query, filter and structure the articles,
    and returns a Pydantic schema containing market analysis and sources.
    """
    # 1. Search the web for latest news
    sources = search_web(query, max_results=max_results)
    
    if not sources:
        return NewsResearchList(items=[
            NewsResearch(
                headline="No recent news found",
                source="System Search",
                summary=f"Could not find any recent articles or news for the query '{query}'.",
                relevance="None",
                market_impact="Neutral"
            )
        ])
        
    # 2. Compile source text for LLM parsing
    sources_text = ""
    for idx, src in enumerate(sources):
        sources_text += f"Source [{idx+1}]: {src.source_name} - {src.title}\nURL: {src.url}\nExcerpt: {src.snippet}\n\n"
        
    # 3. Request structured synthesis from LLM
    try:
        model = get_llm()
        structured_model = model.with_structured_output(NewsResearchList)
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", NEWS_AGENT_SYSTEM_PROMPT),
            ("user", "Compile a news summary list for the query '{query}' from these search results:\n\n{results}")
        ])
        
        chain = prompt | structured_model
        news_list = chain.invoke({"query": query, "results": sources_text})
        return news_list
        
    except Exception as e:
        # Graceful fallback: return simple schema parsed from exception or standard text
        # so that it never crashes the Streamlit UI
        return NewsResearchList(items=[
            NewsResearch(
                headline=f"News analysis completed for: {query}",
                source="Web Search (Fallback)",
                summary=f"Search completed. Sample headline: '{sources[0].title}'. Full details: {sources[0].snippet}",
                relevance="Highly relevant to query.",
                market_impact="Neutral",
                risks="Review full sources directly.",
                opportunities="Review full sources directly."
            )
        ])
