import streamlit as st
from typing import List

def render_investment_disclaimer():
    """Renders the persistent investment disclaimer warning."""
    st.info(
        "⚠️ **Disclaimer:** AI-generated financial research is for informational and educational "
        "purposes only and does not constitute financial advice. Financial information may change "
        "and should be independently verified before making investment decisions.",
        icon="ℹ️"
    )

def render_agent_execution_status(logs: List[str]):
    """Renders the agent execution trace logs with expanding spinner or success list."""
    with st.expander("🕵️ Agent Execution Trace Log", expanded=False):
        for log in logs:
            if "❌" in log:
                st.error(log)
            elif "⚡" in log:
                st.write(log)
            else:
                st.success(log)

def render_metric_card(label: str, value: str, delta: str = None, help_text: str = None):
    """Renders a styled metric card for financial details."""
    st.metric(label=label, value=value, delta=delta, help=help_text)

def apply_premium_3d_theme():
    """
    Injects custom global CSS stylesheet to transform the Streamlit page
    into a premium 3D neumorphic glassmorphism dashboard.
    """
    st.markdown("""
        <style>
        /* Global Background Radial Gradient */
        .stApp {
            background: radial-gradient(circle at 50% 0%, #151e33 0%, #0a0c10 80%) !important;
            color: #e2e8f0 !important;
            font-family: 'Inter', -apple-system, sans-serif !important;
        }

        /* Target Streamlit's Standard Container Wrapper and turn into 3D Glass Card */
        [data-testid="stVerticalBlockBorderWrapper"] {
            background: rgba(22, 28, 45, 0.55) !important;
            backdrop-filter: blur(16px) saturate(180%) !important;
            -webkit-backdrop-filter: blur(16px) saturate(180%) !important;
            border: 1px solid rgba(255, 255, 255, 0.08) !important;
            border-radius: 16px !important;
            padding: 20px !important;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.4), 
                        inset 0 1px 1px rgba(255, 255, 255, 0.1),
                        0 1px 0 rgba(255, 255, 255, 0.05) !important;
            transition: transform 0.4s cubic-bezier(0.165, 0.84, 0.44, 1), 
                        box-shadow 0.4s cubic-bezier(0.165, 0.84, 0.44, 1),
                        border-color 0.3s ease !important;
            margin-bottom: 24px !important;
        }

        /* Hover raises the container up with deeper 3D drop shadow */
        [data-testid="stVerticalBlockBorderWrapper"]:hover {
            transform: translateY(-6px) scale(1.005) !important;
            box-shadow: 0 20px 40px rgba(0, 0, 0, 0.6), 
                        inset 0 1px 2px rgba(255, 255, 255, 0.15) !important;
            border-color: rgba(0, 242, 254, 0.3) !important;
        }

        /* Neumorphic Sidebar Overrides */
        [data-testid="stSidebar"] {
            background-color: #07090e !important;
            border-right: 1px solid rgba(255, 255, 255, 0.06) !important;
            box-shadow: 4px 0 20px rgba(0, 0, 0, 0.5) !important;
        }

        /* Streamlit Tabs Custom Design */
        .stTabs [data-baseweb="tab-list"] {
            gap: 12px !important;
            background-color: rgba(15, 20, 35, 0.6) !important;
            padding: 8px !important;
            border-radius: 12px !important;
            border: 1px solid rgba(255, 255, 255, 0.05) !important;
            margin-bottom: 20px !important;
        }
        
        .stTabs [data-baseweb="tab"] {
            border-radius: 8px !important;
            padding: 8px 16px !important;
            color: #94a3b8 !important;
            background-color: transparent !important;
            transition: all 0.3s ease !important;
            border: none !important;
        }
        
        .stTabs [aria-selected="true"] {
            color: #00f2fe !important;
            background-color: rgba(0, 242, 254, 0.15) !important;
            font-weight: 700 !important;
        }

        /* Custom metric card details */
        [data-testid="stMetric"] {
            background: rgba(255, 255, 255, 0.02) !important;
            border: 1px solid rgba(255, 255, 255, 0.05) !important;
            border-radius: 12px !important;
            padding: 16px !important;
            box-shadow: inset 0 1px 1px rgba(255, 255, 255, 0.05) !important;
        }
        
        [data-testid="stMetricValue"] {
            color: #00f2fe !important;
            font-size: 1.8rem !important;
            font-weight: 800 !important;
        }

        /* Buttons: Neon blue/teal gradient with active shadows */
        .stButton>button {
            background: linear-gradient(135deg, #00f2fe 0%, #4facfe 100%) !important;
            color: #07090e !important;
            font-weight: 700 !important;
            border: none !important;
            border-radius: 10px !important;
            box-shadow: 0 4px 15px rgba(0, 242, 254, 0.3) !important;
            transition: all 0.25s cubic-bezier(0.25, 0.8, 0.25, 1) !important;
            padding: 10px 24px !important;
        }

        .stButton>button:hover {
            transform: translateY(-2px) !important;
            box-shadow: 0 8px 24px rgba(0, 242, 254, 0.5) !important;
            color: #07090e !important;
        }

        .stButton>button:active {
            transform: translateY(1px) !important;
            box-shadow: 0 2px 8px rgba(0, 242, 254, 0.2) !important;
        }

        /* Chat bubble overlays styling */
        .stChatMessage {
            background: rgba(20, 26, 43, 0.4) !important;
            border: 1px solid rgba(255, 255, 255, 0.06) !important;
            border-radius: 14px !important;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2) !important;
            margin-bottom: 12px !important;
        }
        
        /* Chat Input */
        [data-testid="stChatInput"] {
            background-color: rgba(15, 20, 33, 0.8) !important;
            border: 1px solid rgba(255, 255, 255, 0.1) !important;
            border-radius: 12px !important;
            box-shadow: inset 0 2px 4px rgba(0,0,0,0.4) !important;
        }
        
        /* Title text styling */
        h1, h2, h3 {
            background: linear-gradient(135deg, #ffffff 30%, #a5b4fc 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-weight: 800 !important;
        }
        
        /* Headers in sidebars */
        .css-10trblm {
            color: #00f2fe !important;
        }
        </style>
    """, unsafe_allow_html=True)
