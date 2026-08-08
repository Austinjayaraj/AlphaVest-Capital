import os
import time
import uuid
from typing import Dict, Any, Optional
from agents.research_agent import run_research_agent
from agents.pdf_agent import run_pdf_agent
from agents.report_agent import run_report_agent
from agents.email_agent import run_email_agent
from memory.long_term_memory import LongTermMemoryManager
from models.schemas import InvestmentReport, InvestorProfile, EmailRequest
from config.settings import REPORT_DIR

def save_report_to_disk(report: InvestmentReport, company: str, report_type: str = "Standard") -> str:
    """
    Saves the structured investment report to local disk as a Markdown document.
    Returns the absolute path to the saved file.
    """
    report_id = str(uuid.uuid4())[:8]
    filename = f"alphavest_report_{company.lower().replace(' ', '_')}_{report_id}.md"
    file_path = REPORT_DIR / filename
    
    # Structure the report markdown string
    markdown_content = f"""# AlphaVest Capital — Investment Research Report

**Company:** {report.company_name}
**Date:** {time.strftime('%Y-%m-%d')}
**Analyst:** AlphaVest AI Coordinator
**Report ID:** {report_id}

---

## 1. Executive Summary
{report.company_overview}

## 2. Industry & Market Position
{report.industry}

## 3. Business Model & Revenue Sources
{report.business_model}

## 4. Latest News Highlights
"""
    for news in report.latest_news:
        markdown_content += f"- {news}\n"
        
    markdown_content += "\n## 5. Financial Highlights\n"
    for highlight in report.financial_highlights:
        markdown_content += f"- {highlight}\n"
        
    markdown_content += "\n## 6. Strengths & Growth Opportunities\n"
    for opt in report.growth_opportunities:
        markdown_content += f"- {opt}\n"
        
    markdown_content += "\n## 7. Weaknesses & Potential Risks\n"
    for risk in report.potential_risks:
        markdown_content += f"- {risk}\n"
        
    markdown_content += f"""
## 8. Investment Summary & Considerations
{report.investment_summary}

---
### Sources
Compiled using Wikipedia details, live news search, and internal documents.

> [!WARNING]
> **Disclaimer:** {report.disclaimer}
"""
    
    # Write to file
    with open(file_path, "w") as f:
        f.write(markdown_content)
        
    # Store metadata in SQLite database
    ltm = LongTermMemoryManager()
    ltm.add_report_metadata(
        report_id=report_id,
        company=company,
        filename=filename,
        report_type=report_type,
        user_name=ltm.get_investor_profile().name
    )
    
    return str(file_path)

def run_sequential_report_workflow(
    company_name: str,
    recipient_email: Optional[str] = None,
    investor_profile: Optional[InvestorProfile] = None
) -> Dict[str, Any]:
    """
    Executes the sequential workflow:
    1. Research company (Wikipedia + Search)
    2. Check vector DB for uploaded PDFs on this company
    3. Merge information
    4. Compile Investment Report
    5. Save report to disk (data/generated_reports/)
    6. Formulate client email payload if email is requested
    """
    if not investor_profile:
        ltm = LongTermMemoryManager()
        investor_profile = ltm.get_investor_profile()
        
    # Step 1: Research Single Company
    company_profile = run_research_agent(company_name, investor_profile)
    
    # Step 2: Query PDF store for specific context if any exists for this company
    pdf_qa = run_pdf_agent(
        query=f"What are the specific risk factors and financial results for {company_name}?",
        company=company_name
    )
    
    pdf_context = ""
    if pdf_qa.information_found:
        pdf_context = f"Internal Document Audit Findings:\n{pdf_qa.answer}"
        
    # Step 3 & 4: Merge & Generate Report
    report = run_report_agent(company_profile, pdf_context, investor_profile)
    
    # Step 5: Save report locally
    file_path = save_report_to_disk(report, company_profile.company_name)
    
    results = {
        "company_profile": company_profile,
        "pdf_qa": pdf_qa if pdf_qa.information_found else None,
        "report": report,
        "file_path": file_path,
        "email_request": None
    }
    
    # Step 6: Formulate email payload
    if recipient_email:
        email_req = run_email_agent(
            company_name=company_profile.company_name,
            recipient_email=recipient_email,
            report=report,
            attachment_path=file_path
        )
        results["email_request"] = email_req
        
    return results
