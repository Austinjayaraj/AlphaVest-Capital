from config.settings import get_llm
from config.prompts import RESEARCH_AGENT_SYSTEM_PROMPT
from models.schemas import CompanyResearch, InvestorProfile, Source
from tools.search_tool import search_web
from tools.wikipedia_tool import search_wikipedia
from langchain_core.prompts import ChatPromptTemplate
import logging

def run_research_agent(company_name: str, investor_profile: InvestorProfile = None) -> CompanyResearch:
    """
    Combines web search and Wikipedia data to compile an in-depth company profile.
    Considers the investor profile to frame growth opportunities and risks.
    """
    if not investor_profile:
        investor_profile = InvestorProfile() # Defaults
        
    # 1. Wikipedia Search
    wiki_context = search_wikipedia(company_name)
    
    # 2. Web search for general profile + recent news
    web_results = search_web(f"{company_name} company overview business model and competitors", max_results=4)
    news_results = search_web(f"{company_name} stock earnings developments latest news", max_results=4)
    
    all_sources = web_results + news_results
    
    # Compile sources text for context
    sources_text = ""
    for idx, src in enumerate(all_sources):
        sources_text += f"Source [{idx+1}]: {src.source_name} - {src.title}\nURL: {src.url}\nExcerpt: {src.snippet}\n\n"
        
    investor_context = (
        f"Investor Profile Context:\n"
        f"- Risk Tolerance: {investor_profile.risk_profile}\n"
        f"- Preferred Sectors: {', '.join(investor_profile.preferred_industries)}\n"
        f"- Investment Style: {investor_profile.investment_style}\n"
        f"- Time Horizon: {investor_profile.investment_horizon}\n"
        f"- Custom Preferences: {investor_profile.custom_preferences}"
    )
    
    # 3. Call LLM with Pydantic structured output
    try:
        model = get_llm()
        structured_model = model.with_structured_output(CompanyResearch)
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", RESEARCH_AGENT_SYSTEM_PROMPT),
            ("user", (
                "Company to research: {company_name}\n\n"
                "Wikipedia Summary:\n{wiki_summary}\n\n"
                "Web & News Search Results:\n{search_results}\n\n"
                "{investor_profile_context}\n\n"
                "Assemble the complete structured company research profile."
            ))
        ])
        
        chain = prompt | structured_model
        research_profile = chain.invoke({
            "company_name": company_name,
            "wiki_summary": wiki_context,
            "search_results": sources_text,
            "investor_profile_context": investor_context
        })
        
        # Populate sources in the Pydantic schema
        # Filter duplicates in sources and map to schema
        unique_urls = set()
        schema_sources = []
        for src in all_sources:
            if src.url not in unique_urls:
                unique_urls.add(src.url)
                schema_sources.append(src)
        research_profile.sources = schema_sources[:6]
        
        return research_profile
        
    except Exception as e:
        logging.error(f"Research agent failed for {company_name}: {str(e)}")
        # Graceful fallback schema
        return CompanyResearch(
            company_name=company_name,
            ticker="UNKNOWN",
            industry="General Business",
            business_overview=f"Failed to assemble details for {company_name} due to an error: {str(e)}",
            products=["Review search results manually."],
            revenue_sources=["Review search results manually."],
            competitors=["Unknown"],
            recent_announcements=[f"Analysis error: {str(e)}"],
            latest_news=[f"Failed to parse news automatically. Excerpt: {wiki_context[:200]}"],
            growth_opportunities=["Review investor profile manually."],
            risks=["API limits or network connectivity issues."],
            sources=all_sources[:3]
        )
