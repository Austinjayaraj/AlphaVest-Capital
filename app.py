import streamlit as st
import uuid
import time
from config.settings import LLM_PROVIDER
from memory.long_term_memory import LongTermMemoryManager
from agents.coordinator import handle_user_request
from ui.sidebar import render_sidebar
from ui.chat import render_coordinator_response
from ui.reports import render_reports_tab
from ui.components import render_investment_disclaimer, apply_premium_3d_theme

# Configure Streamlit Page
st.set_page_config(
    page_title="AlphaVest AI — Financial Research Terminal",
    page_icon="📊",
    layout="wide"
)

# Apply Premium 3D Neumorphic / Glassmorphism Theme
apply_premium_3d_theme()

# Initialize Databases
ltm = LongTermMemoryManager()

# Initialize Session States
if "session_id" not in st.session_state:
    st.session_state.session_id = "default_session"
if "chat_history" not in st.session_state:
    # Load past session chat history from SQLite DB on startup
    history = ltm.get_chat_history(st.session_state.session_id)
    st.session_state.chat_history = []
    for msg in history:
        st.session_state.chat_history.append({
            "role": msg["role"],
            "content": msg["message"],
            "logs": ["✓ Historical message loaded"]
        })

# Active Workspace Canvas state variables
if "active_result" not in st.session_state:
    st.session_state.active_result = None
if "active_logs" not in st.session_state:
    st.session_state.active_logs = []
if "active_workspace_view" not in st.session_state:
    st.session_state.active_workspace_view = "reports"  # Default view is report archive database

# Layout: Render Sidebar
render_sidebar()

# Main Header Row
st.markdown("""
<div style="text-align: center; margin-bottom: 25px;">
    <h1 style="margin: 0; font-size: 2.8rem; background: linear-gradient(135deg, #00f2fe 30%, #4facfe 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">ALPHAVEST QUANT LABS</h1>
    <p style="margin: 5px 0 0 0; color: #94a3b8; font-size: 1.1rem; letter-spacing: 1px;">AI-POWERED FINANCIAL RESEARCH & INVESTMENT TERMINAL</p>
</div>
""", unsafe_allow_html=True)

# Split Layout: Chat Terminal on Left, Structured Workspace Canvas on Right
col_chat, col_workspace = st.columns([5, 7], gap="large")

with col_chat:
    # Left Header
    st.subheader("💬 AI Research Terminal")
    render_investment_disclaimer()
    
    # Empty state instructions
    if not st.session_state.chat_history:
        st.markdown("""
        ### Suggestion Commands:
        Select a query to quick-run:
        """)
        
        # Grid suggestions
        row1_col1, row1_col2 = st.columns(2)
        with row1_col1:
            if st.button("🏢 Research Tesla Profile", use_container_width=True):
                st.session_state.prefilled_query = "Research Tesla"
            if st.button("📊 Compare MSFT and Google", use_container_width=True):
                st.session_state.prefilled_query = "Compare Microsoft and Google"
        with row1_col2:
            if st.button("📈 Calculate CAGR (100 to 180 over 3 yrs)", use_container_width=True):
                st.session_state.prefilled_query = "Calculate CAGR from 100 to 180 over 3 years"
            if st.button("✉️ Generate report for Amazon & email client", use_container_width=True):
                st.session_state.prefilled_query = "Generate today's investment report for Amazon and email it to my client"

    # Message Display Loop (Chat Terminal)
    # Renders simple text summaries or dialogue, keeping the chat container neat and readable
    chat_container = st.container(height=500)
    with chat_container:
        for msg in st.session_state.chat_history:
            with st.chat_message(msg["role"]):
                content = msg["content"]
                if isinstance(content, dict):
                    # If helper summary text is in dict
                    summary = content.get("summary", "Action completed. Details loaded in workspace.")
                    st.markdown(summary)
                else:
                    st.markdown(content)
                    
    # Pre-filled query capture
    query = ""
    if "prefilled_query" in st.session_state and st.session_state.prefilled_query:
        query = st.session_state.prefilled_query
        st.session_state.prefilled_query = None
        
    # Standard Chat Input Box
    chat_input_val = st.chat_input("Ask AlphaVest AI anything...")
    if chat_input_val:
        query = chat_input_val
        
    if query:
        # 1. Render User Message immediately
        st.session_state.chat_history.append({"role": "user", "content": query})
        ltm.add_chat_message(st.session_state.session_id, "user", query)
        
        # 2. Call agent coordinator and display progress tracer
        with st.chat_message("assistant"):
            status_container = st.status("Initializing AI agents...", expanded=True)
            try:
                result, logs = handle_user_request(
                    query=query,
                    session_id=st.session_state.session_id,
                    investor_profile=ltm.get_investor_profile()
                )
                
                status_container.update(label="Analysis complete!", state="complete", expanded=False)
                
                # Save structured outputs to session state for Workspace Canvas rendering
                st.session_state.active_result = result
                st.session_state.active_logs = logs
                st.session_state.active_workspace_view = "result"
                
                # Format short summary text for chat log bubble
                summary_text = ""
                res_type = result.get("type")
                if res_type == "general":
                    summary_text = result["answer"]
                elif res_type == "calculation":
                    summary_text = f"📊 **Calculation complete:** Computed `{result['calculation'].operation}` -> **{result['calculation'].formatted_result}**"
                elif res_type == "report":
                    summary_text = f"📋 **Report generated:** Generated investment report for **{result['company']}**. Saved to database."
                elif res_type == "email_draft":
                    summary_text = f"✉️ **Email draft prepared:** Ready to send {result['company']} report to `{result['email_request'].recipient_email}`."
                elif res_type == "pdf_qa":
                    summary_text = f"📚 **PDF context answered:** {result['qa_result'].answer[:200]}..."
                elif res_type == "comparison":
                    summary_text = f"⚖️ **Comparison matrix compiled** for: {', '.join(result['companies'])}."
                elif res_type == "news":
                    summary_text = f"📰 **News compiled** for query: '{result['query']}'."
                elif res_type == "memory_updated":
                    summary_text = "🤖 **Investor profile updated** and stored in SQLite database."
                else:
                    summary_text = "Action processed."
                
                # Save message to session history list and database
                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": summary_text,
                    "logs": logs
                })
                ltm.add_chat_message(st.session_state.session_id, "assistant", summary_text)
                st.rerun()
                
            except Exception as ex:
                status_container.update(label="Execution error!", state="error", expanded=True)
                st.error(f"Error compiling assistant request: {str(ex)}")
                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": f"Execution failed: {str(ex)}",
                    "logs": ["❌ Coordinator failed"]
                })
                ltm.add_chat_message(st.session_state.session_id, "assistant", f"Error: {str(ex)}")
                st.rerun()

with col_workspace:
    # Right Header with selector buttons
    st.subheader("🖥️ Quantitative Workspace")
    
    # Workspace Navigator Menu
    col_nav1, col_nav2 = st.columns(2)
    with col_nav1:
        active_btn_label = "🖥️ Active Canvas"
        if st.session_state.active_result:
            active_btn_label += f" ({st.session_state.active_result.get('type', 'General').upper()})"
            
        # Highlight when selected
        if st.session_state.active_workspace_view == "result":
            st.button(active_btn_label, use_container_width=True, type="secondary", help="Displays detailed metrics of active query")
        else:
            if st.button(active_btn_label, use_container_width=True, key="canvas_nav_btn"):
                st.session_state.active_workspace_view = "result"
                st.rerun()
                
    with col_nav2:
        if st.session_state.active_workspace_view == "reports":
            st.button("🗄️ Stored Reports Database", use_container_width=True, type="secondary")
        else:
            if st.button("🗄️ Stored Reports Database", use_container_width=True, key="reports_nav_btn"):
                st.session_state.active_workspace_view = "reports"
                st.rerun()
                
    st.divider()
    
    # Render Selected Panel View
    if st.session_state.active_workspace_view == "result":
        if st.session_state.active_result is None:
            # Friendly greeting placeholder when no queries are active
            st.info("No active query result loaded. Type a query in the terminal (left) to load company profiles, calculations, or report previews here!")
            
            # Simple Quick Stats in Workspace
            with st.container(border=True):
                st.markdown("### 📊 Database Statistics")
                stats_col1, stats_col2 = st.columns(2)
                with stats_col1:
                    st.metric("Indexed Knowledge Base Files", len(ltm.get_reports_metadata()))
                with stats_col2:
                    st.metric("Total Generated Reports", len(ltm.get_reports_metadata()))
        else:
            # Render structured response
            render_coordinator_response(st.session_state.active_result, st.session_state.active_logs)
            
    else: # reports
        render_reports_tab()
