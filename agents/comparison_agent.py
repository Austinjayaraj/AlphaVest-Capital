from config.settings import get_llm
from config.prompts import COMPARISON_AGENT_SYSTEM_PROMPT
from models.schemas import CompanyResearch, CompanyComparison, InvestorProfile
from langchain_core.prompts import ChatPromptTemplate
import json

def run_comparison_agent(
    company_profiles: list[CompanyResearch],
    investor_profile: InvestorProfile = None
) -> CompanyComparison:
    """
    Compares multiple researched company profiles, aligns them in a side-by-side table,
    and conducts an investment suitability analysis based on the investor profile.
    """
    if not investor_profile:
        investor_profile = InvestorProfile()
        
    # Serialize company profiles for LLM context
    profiles_data = []
    for prof in company_profiles:
        profiles_data.append({
            "company_name": prof.company_name,
            "ticker": prof.ticker,
            "industry": prof.industry,
            "business_overview": prof.business_overview,
            "revenue_sources": prof.revenue_sources,
            "competitors": prof.competitors,
            "growth_opportunities": prof.growth_opportunities,
            "risks": prof.risks,
            "latest_news": prof.latest_news[:3]
        })
        
    profiles_context = json.dumps(profiles_data, indent=2)
    investor_context = (
        f"Investor Profile Context:\n"
        f"- Risk Profile: {investor_profile.risk_profile}\n"
        f"- Horizon: {investor_profile.investment_horizon}\n"
        f"- Styles/Preferences: {investor_profile.investment_style}, {investor_profile.custom_preferences}"
    )
    
    try:
        model = get_llm()
        structured_model = model.with_structured_output(CompanyComparison)
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", COMPARISON_AGENT_SYSTEM_PROMPT),
            ("user", (
                "Companies to compare:\n{profiles}\n\n"
                "{investor_profile}\n\n"
                "Please construct the comparison table dictionary structure and write the analytical summaries."
            ))
        ])
        
        chain = prompt | structured_model
        comparison_res = chain.invoke({
            "profiles": profiles_context,
            "investor_profile": investor_context
        })
        return comparison_res
        
    except Exception as e:
        # Graceful fallback: construct simple comparison dictionary manually
        fallback_metrics = {
            "Industry": {},
            "Business Overview": {},
            "Risks": {}
        }
        for prof in company_profiles:
            fallback_metrics["Industry"][prof.company_name] = prof.industry
            fallback_metrics["Business Overview"][prof.company_name] = prof.business_overview[:150] + "..."
            fallback_metrics["Risks"][prof.company_name] = ", ".join(prof.risks[:2])
            
        return CompanyComparison(
            metrics_table=fallback_metrics,
            comparative_analysis=f"Comparison failed to structure due to: {str(e)}",
            investment_considerations="Please refer to individual company research sections."
        )
