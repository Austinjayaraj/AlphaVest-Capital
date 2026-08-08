import streamlit as st
import pandas as pd
from typing import Dict, Any, List
from ui.components import render_agent_execution_status
from tools.gmail_tool import send_gmail_report

def render_news_results(news_data: Any):
    """Renders structured news items inside an expander."""
    with st.expander("📰 Latest News Developments", expanded=True):
        for item in news_data.items:
            st.markdown(f"### {item.headline}")
            st.caption(f"Source: {item.source} | Date: {item.date or 'Recent'}")
            st.markdown(f"**Summary:** {item.summary}")
            st.markdown(f"**Market Impact:** `{item.market_impact}` | **Relevance:** {item.relevance}")
            if item.risks:
                st.markdown(f"*Risk Factor:* {item.risks}")
            if item.opportunities:
                st.markdown(f"*Opportunity Factor:* {item.opportunities}")
            st.divider()

def render_company_profile(profile: Any):
    """Renders a structured company profile with multiple tabs/expanders."""
    st.markdown(f"## 🏢 {profile.company_name} ({profile.ticker})")
    st.caption(f"Industry: {profile.industry}")
    
    st.markdown(f"### Business Overview\n{profile.business_overview}")
    
    col1, col2 = st.columns(2)
    with col1:
        with st.expander("📦 Products & Services"):
            for p in profile.products:
                st.write(f"- {p}")
        with st.expander("💰 Revenue Streams"):
            for r in profile.revenue_sources:
                st.write(f"- {r}")
    with col2:
        with st.expander("🎯 Main Competitors"):
            for c in profile.competitors:
                st.write(f"- {c}")
        with st.expander("📢 Recent Events"):
            for a in profile.recent_announcements:
                st.write(f"- {a}")
                
    tab1, tab2 = st.tabs(["🚀 Growth Opportunities", "⚠️ Risks & Headwinds"])
    with tab1:
        for opt in profile.growth_opportunities:
            st.write(f"- {opt}")
    with tab2:
        for r in profile.risks:
            st.write(f"- {r}")
            
    if profile.sources:
        with st.expander("🔗 Source Citations"):
            for src in profile.sources:
                st.write(f"- [{src.title}]({src.url or '#'}) ({src.source_name})")

def render_pdf_qa(qa_result: Any):
    """Renders PDF QA response and page citations."""
    st.markdown(qa_result.answer)
    
    if qa_result.sources:
        with st.expander("📚 Page Citations from Uploaded Files", expanded=False):
            for src in qa_result.sources:
                st.info(f"**Document:** {src.source_name} | **Page:** {src.page or 'N/A'}")
                if src.snippet:
                    st.caption(f"Excerpt: *\"{src.snippet}\"*")

def render_comparison_table(comparison: Any, companies: List[str]):
    """Converts structured comparative metrics dictionary into a DataFrame and renders it."""
    st.markdown("### 📊 Metrics Comparison Table")
    
    try:
        # metrics_table format: {metric: {company_name: value}}
        df = pd.DataFrame.from_dict(comparison.metrics_table)
        df = df.T # Transpose to make metrics rows and companies columns
        
        st.dataframe(df, use_container_width=True)
    except Exception as e:
        st.error("Could not construct comparison matrix visualization. Displaying raw profiles.")
        
    st.markdown("### 🔍 Comparative Investment Analysis")
    st.write(comparison.comparative_analysis)
    
    st.markdown("### 👤 Fit & Considerations")
    st.write(comparison.investment_considerations)

def render_calculation_result(calc: Any):
    """Renders deterministic mathematical results."""
    st.success(f"### **Result: {calc.formatted_result}**")
    
    with st.expander("🧮 Math Formulas & Verification Details", expanded=True):
        st.markdown(f"**Operation:** {calc.operation}")
        st.markdown(f"**Inputs Used:** {calc.inputs}")
        st.markdown(f"**Formula Applied:** `{calc.formula}`")
        st.markdown(f"**Detailed Breakdown:** {calc.explanation}")

def render_report_view(report: Any, file_path: str):
    """Renders the generated investment report preview and download trigger."""
    st.markdown(f"### 📋 Preview: AlphaVest AI Report — {report.company_name}")
    
    st.markdown(f"**Overview:** {report.company_overview}")
    st.markdown(f"**Market Position:** {report.industry}")
    st.markdown(f"**Monetization Mode:** {report.business_model}")
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Core Strengths:**")
        for s in report.strengths:
            st.write(f"- {s}")
    with col2:
        st.markdown("**Key Risks:**")
        for w in report.potential_risks:
            st.write(f"- {w}")
            
    # Reading file content for download
    try:
        with open(file_path, "r") as f:
            md_text = f.read()
            
        st.download_button(
            label="📥 Download Markdown Report",
            data=md_text,
            file_name=f"alphavest_{report.company_name.lower()}_report.md",
            mime="text/markdown",
            use_container_width=True
        )
    except Exception:
        pass

def render_email_confirmation(email_req: Any, file_path: str, report: Any):
    """Displays email template draft and asks for recipient confirmation before calling API."""
    st.markdown("### ✉️ Email Client Report Draft")
    
    with st.container(border=True):
        recipient = st.text_input("Recipient Email Address", value=email_req.recipient_email or "")
        subject = st.text_input("Subject", value=email_req.subject)
        body = st.text_area("Body Summary", value=email_req.body, height=220)
        
        st.caption(f"📎 Attachment: `{file_path.split('/')[-1] if '/' in file_path else file_path}`")
        
        if not recipient or "@" not in recipient:
            st.warning("Please provide a valid recipient email to enable sending.")
            send_btn_disabled = True
        else:
            send_btn_disabled = False
            
        if st.button("🚀 Confirm and Send Email Now", disabled=send_btn_disabled, use_container_width=True):
            with st.spinner("Authorizing and sending email via Gmail API..."):
                try:
                    success = send_gmail_report(
                        recipient=recipient,
                        subject=subject,
                        body_text=body,
                        attachment_path=file_path
                    )
                    if success:
                        st.success(f"Report emailed successfully to {recipient}!")
                    else:
                        st.error("Failed to send email. Check credentials status.")
                except Exception as e:
                    st.error(f"Gmail Send Failure: {str(e)}")

def render_coordinator_response(result: Dict[str, Any], logs: List[str]):
    """Routes the coordinator output to the correct structured visual renderer."""
    
    # 1. Render execution trace log status
    render_agent_execution_status(logs)
    
    # 2. Render structured output depending on result type
    res_type = result.get("type")
    
    if res_type == "news":
        render_news_results(result["news"])
        
    elif res_type == "research":
        render_company_profile(result["profile"])
        
    elif res_type == "pdf_qa":
        render_pdf_qa(result["qa_result"])
        
    elif res_type == "comparison":
        render_comparison_table(result["comparison"], result["companies"])
        
    elif res_type == "calculation":
        render_calculation_result(result["calculation"])
        
    elif res_type == "report":
        render_report_view(result["report"], result["file_path"])
        
    elif res_type == "email_draft":
        render_email_confirmation(result["email_request"], result["file_path"], result["report"])
        
    elif res_type == "memory_updated":
        st.success("🤖 Long-term memory updated! Stored investor profile preferences.")
        st.json(result["updates"])
        
    elif res_type == "general":
        st.markdown(result["answer"])
        
    elif res_type == "error":
        st.error(result["message"])
        
    else:
        st.info("Intent processed. No structured UI template configured for this result.")
