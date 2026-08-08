from config.settings import get_llm
from config.prompts import REPORT_AGENT_SYSTEM_PROMPT
from models.schemas import CompanyResearch, InvestmentReport, InvestorProfile
from langchain_core.prompts import ChatPromptTemplate
import json

def run_report_agent(
    company_profile: CompanyResearch,
    pdf_context: str = "",
    investor_profile: InvestorProfile = None
) -> InvestmentReport:
    """
    Compiles detailed company research and additional PDF contexts into a
    structured, professional Investment Report matching the InvestmentReport schema.
    """
    if not investor_profile:
        investor_profile = InvestorProfile()
        
    # Format inputs for LLM
    profile_data = {
        "company_name": company_profile.company_name,
        "ticker": company_profile.ticker,
        "industry": company_profile.industry,
        "business_overview": company_profile.business_overview,
        "products": company_profile.products,
        "revenue_sources": company_profile.revenue_sources,
        "competitors": company_profile.competitors,
        "recent_announcements": company_profile.recent_announcements,
        "latest_news": company_profile.latest_news,
        "growth_opportunities": company_profile.growth_opportunities,
        "risks": company_profile.risks
    }
    
    investor_context = (
        f"Investor Profile Context:\n"
        f"- Target Client Name: {investor_profile.name}\n"
        f"- Risk tolerance: {investor_profile.risk_profile}\n"
        f"- Investment style: {investor_profile.investment_style}\n"
        f"- Investment horizon: {investor_profile.investment_horizon}\n"
        f"- Custom preferences: {investor_profile.custom_preferences}"
    )
    
    try:
        model = get_llm()
        structured_model = model.with_structured_output(InvestmentReport)
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", REPORT_AGENT_SYSTEM_PROMPT),
            ("user", (
                "Company Profile Information:\n{profile}\n\n"
                "Additional PDF Analysis Context:\n{pdf_context}\n\n"
                "{investor_profile}\n\n"
                "Synthesize this information and generate a complete, structured Investment Research Report."
            ))
        ])
        
        chain = prompt | structured_model
        report = chain.invoke({
            "profile": json.dumps(profile_data, indent=2),
            "pdf_context": pdf_context if pdf_context else "None provided.",
            "investor_profile": investor_context
        })
        return report
        
    except Exception as e:
        # Graceful fallback
        return InvestmentReport(
            company_name=company_profile.company_name,
            company_overview=company_profile.business_overview,
            industry=company_profile.industry,
            business_model=",".join(company_profile.revenue_sources),
            latest_news=company_profile.latest_news[:3],
            strengths=company_profile.growth_opportunities[:2],
            weaknesses=company_profile.risks[:2],
            financial_highlights=["Data synthesis error: report fell back to raw overview."],
            growth_opportunities=company_profile.growth_opportunities,
            potential_risks=company_profile.risks,
            investment_summary=f"Investment report draft compilation failed: {str(e)}"
        )
