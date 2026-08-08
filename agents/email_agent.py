from config.settings import get_llm
from config.prompts import EMAIL_AGENT_SYSTEM_PROMPT
from models.schemas import EmailRequest, InvestmentReport
from langchain_core.prompts import ChatPromptTemplate
import logging

def run_email_agent(
    company_name: str,
    recipient_email: str,
    report: InvestmentReport,
    attachment_path: str = None
) -> EmailRequest:
    """
    Formulates a professional email subject and body transmitting an investment report.
    Validates recipient and constructs an EmailRequest structured model.
    """
    if not recipient_email or "@" not in recipient_email:
        # We need a recipient email address to send the report
        raise ValueError("Invalid or missing recipient email address.")
        
    report_summary_content = (
        f"Company Overview: {report.company_overview[:300]}...\n"
        f"Investment Considerations: {report.investment_summary[:300]}...\n"
        f"Opportunities: {', '.join(report.growth_opportunities[:3])}\n"
        f"Risks: {', '.join(report.potential_risks[:3])}"
    )
    
    try:
        model = get_llm()
        structured_model = model.with_structured_output(EmailRequest)
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", EMAIL_AGENT_SYSTEM_PROMPT),
            ("user", (
                "Company: {company_name}\n"
                "Recipient: {recipient}\n"
                "Report Summary:\n{summary}\n\n"
                "Prepare the email subject and professional body structure."
            ))
        ])
        
        chain = prompt | structured_model
        email_req = chain.invoke({
            "company_name": company_name,
            "recipient": recipient_email,
            "summary": report_summary_content
        })
        
        # Populate attachment path if provided
        email_req.attachment_path = attachment_path
        email_req.recipient_email = recipient_email
        email_req.company_name = company_name
        
        return email_req
        
    except Exception as e:
        logging.error(f"Email agent failed: {str(e)}")
        # Graceful fallback
        return EmailRequest(
            recipient_email=recipient_email,
            subject=f"AlphaVest Investment Research Report — {company_name}",
            body=(
                f"Dear Client,\n\n"
                f"Please find attached today's investment research report for {company_name}.\n\n"
                f"Summary:\n"
                f"{report.company_overview[:400]}\n\n"
                f"Regards,\n"
                f"AlphaVest Capital\n\n"
                f"Disclaimer: AI-generated financial research is for informational purposes only."
            ),
            company_name=company_name,
            attachment_path=attachment_path
        )
