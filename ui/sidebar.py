import streamlit as st
import os
import time
from config.settings import UPLOAD_DIR, check_system_status
from memory.long_term_memory import LongTermMemoryManager
from memory.vector_memory import VectorMemoryManager
from tools.pdf_tools import extract_and_chunk_pdf
from models.schemas import InvestorProfile

def render_sidebar():
    """Renders the comprehensive sidebar configuration options."""
    st.sidebar.title("AlphaVest Capital")
    st.sidebar.caption("AI investment & Financial Research Assistant")
    
    ltm = LongTermMemoryManager()
    vmm = VectorMemoryManager()
    
    # --- Tab 1: Documents Upload & KB building ---
    st.sidebar.header("📄 Documents & Knowledge Base")
    
    # Form details for metadata tagging
    with st.sidebar.form("doc_upload_form", clear_on_submit=True):
        uploaded_file = st.file_uploader("Upload financial report", type=["pdf"])
        company_tag = st.text_input("Company name / Ticker (e.g. NVIDIA)", placeholder="NVIDIA")
        doc_type = st.selectbox(
            "Document Type",
            ["Annual Report", "Quarterly Report", "Investor Presentation", "Financial Statements"]
        )
        reporting_year = st.text_input("Reporting Year", placeholder="2025")
        
        submit_upload = st.form_submit_button("Index Document")
        
        if submit_upload:
            if not uploaded_file:
                st.sidebar.error("Please upload a PDF file first.")
            elif not company_tag.strip():
                st.sidebar.error("Please enter a company name.")
            elif not reporting_year.strip():
                st.sidebar.error("Please specify a reporting year.")
            else:
                # Save file to upload directory
                file_name = uploaded_file.name
                file_path = os.path.join(UPLOAD_DIR, file_name)
                
                # Check if already processed
                indexed_files = vmm.get_processed_files()
                if file_name in indexed_files:
                    st.sidebar.warning(f"'{file_name}' has already been processed and indexed.")
                else:
                    with open(file_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())
                    
                    with st.spinner("Processing PDF: extracting text and chunking..."):
                        try:
                            # Extract chunks and save to Chroma
                            chunked_docs = extract_and_chunk_pdf(
                                file_path=file_path,
                                company=company_tag.strip().upper(),
                                document_type=doc_type,
                                reporting_year=reporting_year.strip()
                            )
                            
                            if chunked_docs:
                                vmm.add_documents(chunked_docs)
                                st.sidebar.success(f"Successfully indexed {len(chunked_docs)} chunks from {file_name}!")
                            else:
                                st.sidebar.error("Could not extract any text from this PDF file.")
                        except Exception as e:
                            st.sidebar.error(f"Error reading PDF file: {str(e)}")
                            
    # Build Knowledge Base Status Section
    stats = vmm.get_collection_stats()
    st.sidebar.subheader("Knowledge Base Status")
    st.sidebar.write(f"- **Documents processed:** {stats['documents_processed']}")
    st.sidebar.write(f"- **Chunks created:** {stats['chunks_created']}")
    st.sidebar.write(f"- **Status:** {'Ready' if stats['chunks_created'] > 0 else 'Empty'}")
    
    if stats["documents_processed"] > 0:
        with st.sidebar.expander("View Indexed Reports"):
            for f in vmm.get_processed_files():
                st.caption(f"📁 {f}")
                
    st.sidebar.divider()
    
    # --- Tab 2: Investor Profile ---
    st.sidebar.header("👤 Investor Profile")
    profile = ltm.get_investor_profile()
    
    profile_name = st.sidebar.text_input("Name", value=profile.name)
    profile_risk = st.sidebar.selectbox("Risk Profile", ["Low", "Medium", "High"], index=["Low", "Medium", "High"].index(profile.risk_profile))
    
    industries_list = ["Technology", "Healthcare", "Energy", "Finance", "Real Estate", "Semiconductor", "Automotive"]
    # Filter preferences list
    selected_industries = []
    for ind in industries_list:
        val = ind in profile.preferred_industries
        if st.sidebar.checkbox(ind, value=val):
            selected_industries.append(ind)
            
    profile_style = st.sidebar.selectbox("Style Preference", ["Growth", "Value", "Dividend", "Balanced"], index=["Growth", "Value", "Dividend", "Balanced"].index(profile.investment_style))
    profile_horizon = st.sidebar.text_input("Investment Horizon", value=profile.investment_horizon)
    custom_prefs = st.sidebar.text_area("Custom Preferences / Notes", value=profile.custom_preferences)
    
    if st.sidebar.button("Save Profile Settings"):
        updated_profile = InvestorProfile(
            name=profile_name,
            risk_profile=profile_risk,
            preferred_industries=selected_industries,
            investment_style=profile_style,
            investment_horizon=profile_horizon,
            frequently_researched=profile.frequently_researched,
            custom_preferences=custom_prefs
        )
        ltm.save_investor_profile(updated_profile)
        st.sidebar.success("Profile saved successfully!")
        st.rerun()
        
    st.sidebar.divider()
    
    # --- Tab 3: System Status ---
    st.sidebar.header("⚙️ Connected Services")
    status = check_system_status()
    for service, stat in status.items():
        if "Configured" in stat or "Ready" in stat:
            st.sidebar.caption(f"🟢 **{service}:** {stat}")
        else:
            st.sidebar.caption(f"🟡 **{service}:** {stat}")
            
    # Clear conversation history
    st.sidebar.divider()
    if st.sidebar.button("🧹 Clear Chat History", use_container_width=True):
        st.session_state.chat_history = []
        ltm.clear_chat_history("default_session")
        st.success("Chat history cleared!")
        st.rerun()
