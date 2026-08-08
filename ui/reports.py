import streamlit as st
import os
from memory.long_term_memory import LongTermMemoryManager
from config.settings import REPORT_DIR
from tools.gmail_tool import send_gmail_report

def render_reports_tab():
    """Renders the historical generated reports manager in the UI."""
    st.header("🗄️ Generated Reports Archive")
    st.caption("Browse, download, email, or manage previously generated investment reports.")
    
    ltm = LongTermMemoryManager()
    reports = ltm.get_reports_metadata()
    
    if not reports:
        st.info("No investment reports generated yet. Use the chat to say something like: 'Generate today's investment report for Nvidia'")
        return
        
    for rep in reports:
        rep_id = rep["id"]
        company = rep["company"]
        filename = rep["filename"]
        created_at = rep["created_at"]
        formatted_date = time_str = os.path.basename(filename).split("_")[-1].replace(".md", "") # backup date parse
        import datetime
        formatted_date = datetime.datetime.fromtimestamp(created_at).strftime('%Y-%m-%d %H:%M')
        
        file_path = REPORT_DIR / filename
        
        with st.expander(f"📋 {company} Research Report — Generated {formatted_date} (ID: {rep_id})"):
            st.write(f"**Report ID:** `{rep_id}`")
            st.write(f"**File Location:** `{file_path}`")
            
            if not os.path.exists(file_path):
                st.error("The report file no longer exists on disk.")
                if st.button("Remove record from database", key=f"del_db_{rep_id}"):
                    ltm.delete_report_metadata(rep_id)
                    st.rerun()
                continue
                
            # Reading report markdown content
            with open(file_path, "r") as f:
                content = f.read()
                
            st.markdown("---")
            st.markdown(content[:600] + "...\n*(Content truncated for preview)*")
            st.markdown("---")
            
            # Action Buttons Row
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.download_button(
                    label="📥 Download Markdown",
                    data=content,
                    file_name=filename,
                    mime="text/markdown",
                    key=f"dl_{rep_id}"
                )
                
            with col2:
                # Toggle email form for this report
                email_key = f"email_show_{rep_id}"
                if email_key not in st.session_state:
                    st.session_state[email_key] = False
                    
                if st.button("✉️ Email Report", key=f"email_btn_{rep_id}"):
                    st.session_state[email_key] = not st.session_state[email_key]
                    
            with col3:
                if st.button("🗑️ Delete Report", key=f"del_{rep_id}"):
                    # Remove from disk
                    try:
                        os.remove(file_path)
                    except Exception:
                        pass
                    # Remove from SQLite
                    ltm.delete_report_metadata(rep_id)
                    st.success("Report deleted successfully!")
                    st.rerun()
                    
            # Render Email Form if toggled
            if st.session_state[email_key]:
                with st.container(border=True):
                    st.markdown("### Prepare Email Draft")
                    recip = st.text_input("Recipient Email", placeholder="client@example.com", key=f"recip_in_{rep_id}")
                    subj = st.text_input("Subject", value=f"AlphaVest Investment Research Report — {company}", key=f"subj_in_{rep_id}")
                    body = st.text_area(
                        "Body Message",
                        value=(
                            f"Dear Client,\n\n"
                            f"Please find attached the financial research report compiled for {company}.\n\n"
                            f"Regards,\n"
                            f"AlphaVest Capital"
                        ),
                        key=f"body_in_{rep_id}"
                    )
                    
                    if st.button("Send Email", key=f"send_now_{rep_id}"):
                        if not recip or "@" not in recip:
                            st.error("Please enter a valid email address.")
                        else:
                            with st.spinner("Sending email..."):
                                try:
                                    success = send_gmail_report(
                                        recipient=recip,
                                        subject=subj,
                                        body_text=body,
                                        attachment_path=str(file_path)
                                    )
                                    if success:
                                        st.success(f"Report emailed successfully to {recip}!")
                                        st.session_state[email_key] = False
                                    else:
                                        st.error("Failed to send report. Please verify connection configurations.")
                                except Exception as e:
                                    st.error(f"Gmail Error: {str(e)}")
