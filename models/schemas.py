from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class Source(BaseModel):
    title: str = Field(description="Title of the article, document, or webpage")
    url: Optional[str] = Field(default=None, description="URL of the resource if available")
    source_name: str = Field(description="Name of the publisher or document title (e.g., CNBC, Tesla 2024 10-K)")
    snippet: Optional[str] = Field(default=None, description="A brief extract of text from the source")
    page: Optional[str] = Field(default=None, description="Page number if extracted from a PDF")

class NewsResearch(BaseModel):
    headline: str = Field(description="Headline summarizing the news item")
    source: str = Field(description="Publisher of the news (e.g., Reuters)")
    date: Optional[str] = Field(default=None, description="Date of publication")
    summary: str = Field(description="Detailed summary of the news development")
    relevance: str = Field(description="How this news relates to the company or sector")
    market_impact: str = Field(description="Potential stock or sector price direction (Bullish, Bearish, Neutral)")
    risks: Optional[str] = Field(default=None, description="Risks raised by this news")
    opportunities: Optional[str] = Field(default=None, description="Opportunities created by this news")

class CompanyResearch(BaseModel):
    company_name: str = Field(description="Full name of the company")
    ticker: str = Field(description="Stock exchange ticker symbol")
    industry: str = Field(description="Primary industry classification")
    business_overview: str = Field(description="High-level description of what the company does")
    products: List[str] = Field(default_factory=list, description="List of primary products or service lines")
    revenue_sources: List[str] = Field(default_factory=list, description="How the company makes money")
    competitors: List[str] = Field(default_factory=list, description="Main competitor companies or ticker symbols")
    recent_announcements: List[str] = Field(default_factory=list, description="Recent corporate announcements or events")
    latest_news: List[str] = Field(default_factory=list, description="Latest key news summaries related to the company")
    growth_opportunities: List[str] = Field(default_factory=list, description="Expected avenues of business growth")
    risks: List[str] = Field(default_factory=list, description="Business, operational, or macro risks")
    sources: List[Source] = Field(default_factory=list, description="Sources used to compile this profile")

class CompanyComparison(BaseModel):
    metrics_table: Dict[str, Dict[str, str]] = Field(
        description="A nested dictionary mapping metrics (e.g. Industry, Revenue, Growth, Risks) to values for each company. Format: {metric: {company_name: value}}"
    )
    comparative_analysis: str = Field(description="Written comparison analyzing the strengths and trade-offs of each company")
    investment_considerations: str = Field(description="Discussion of which company suits which investor profile best")

class InvestmentReport(BaseModel):
    company_name: str = Field(description="Name of the company researched")
    company_overview: str = Field(description="Executive summary of the company profile")
    industry: str = Field(description="Industry analysis and positioning")
    business_model: str = Field(description="Analysis of target market and monetisation structure")
    latest_news: List[str] = Field(default_factory=list, description="Summary of latest press/market events")
    strengths: List[str] = Field(default_factory=list, description="Core internal strengths")
    weaknesses: List[str] = Field(default_factory=list, description="Core internal weaknesses")
    financial_highlights: List[str] = Field(default_factory=list, description="Available key financial numbers and growth rates")
    growth_opportunities: List[str] = Field(default_factory=list, description="External growth catalysts")
    potential_risks: List[str] = Field(default_factory=list, description="External and internal risks")
    investment_summary: str = Field(description="Summary investment consideration framed neutrally")
    disclaimer: str = Field(
        default="AI-generated financial research is for informational and educational purposes only and does not constitute financial advice. Financial information may change and should be independently verified before making investment decisions.",
        description="Investment disclaimer"
    )

class InvestorProfile(BaseModel):
    name: str = Field(default="Standard Client", description="Investor name")
    risk_profile: str = Field(default="Medium", description="Investor risk tolerance (Low, Medium, High)")
    preferred_industries: List[str] = Field(default_factory=list, description="List of preferred industries (e.g. Tech, Healthcare)")
    investment_style: str = Field(default="Growth", description="Investment style (Growth, Value, Dividend, Balanced)")
    investment_horizon: str = Field(default="5-10 years", description="Time horizon (e.g. Short term, Medium term, Long term)")
    frequently_researched: List[str] = Field(default_factory=list, description="Recently or frequently researched companies")
    custom_preferences: str = Field(default="", description="Any custom preferences (e.g., ESG priority, low valuation)")

class CalculationResult(BaseModel):
    operation: str = Field(description="Calculation name (e.g. CAGR, ROI)")
    inputs: Dict[str, Any] = Field(description="Input arguments used in calculations")
    result: float = Field(description="Numerical result of calculation")
    formatted_result: str = Field(description="Display-formatted result (e.g. 15.6%)")
    formula: str = Field(description="Mathematical formula used")
    explanation: str = Field(description="Step by step breakdown explanation")

class EmailRequest(BaseModel):
    recipient_email: str = Field(description="Target recipient email address")
    subject: str = Field(description="Email subject line")
    body: str = Field(description="Main body content of the email")
    company_name: str = Field(description="Name of the company discussed in report")
    attachment_path: Optional[str] = Field(default=None, description="Local path to attachment report file")

class CoordinatorIntent(BaseModel):
    intent: str = Field(description="Detected user intent (NEWS, COMPANY_RESEARCH, PDF_ANALYSIS, MULTI_COMPANY_COMPARISON, FINANCIAL_CALCULATION, REPORT_GENERATION, EMAIL_REPORT, MEMORY, GENERAL_FINANCIAL_QUERY)")
    companies: List[str] = Field(default_factory=list, description="Extracted list of company names or tickers")
    email_address: Optional[str] = Field(default=None, description="Extracted client email address if available")
    calculation_query: Optional[str] = Field(default=None, description="Extracted mathematical expression or description")
    preference_text: Optional[str] = Field(default=None, description="Extracted text expressing user's investment preferences")
