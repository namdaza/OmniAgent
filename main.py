import os
import streamlit as st
import pandas as pd
from dotenv import load_dotenv

# Ensure app directories are in the path
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import init_db, save_log, get_db, WorkflowLog
from app.agents import app_workflow

load_dotenv()

# Set page configuration
st.set_page_config(
    page_title="OmniAgent | Multi-Agent Productivity Engine",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom Styling for "WOW" effect
st.markdown("""
<style>
    .reportview-container {
        background: #0f172a;
    }
    .main h1 {
        color: #38bdf8;
        font-family: 'Outfit', sans-serif;
        font-weight: 700;
    }
    .stButton>button {
        background-color: #38bdf8;
        color: white;
        border-radius: 8px;
        border: none;
        padding: 10px 24px;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        background-color: #0ea5e9;
        box-shadow: 0 4px 12px rgba(56, 189, 248, 0.4);
    }
    .agent-card {
        background-color: #1e293b;
        padding: 20px;
        border-radius: 12px;
        border-left: 5px solid #38bdf8;
        margin-bottom: 15px;
    }
</style>
""", unsafe_allow_html=True)

# Initialize DB
init_db()

# Sidebar
st.sidebar.title("🛠️ OmniAgent Config")
api_key = st.sidebar.text_input("Gemini API Key", value=os.getenv("GEMINI_API_KEY", ""), type="password")

if api_key:
    os.environ["GEMINI_API_KEY"] = api_key
    st.sidebar.success("API Key loaded successfully!")
else:
    st.sidebar.warning("⚠️ Enter Gemini API Key to enable real LLM analysis. (Otherwise uses Mock Data)")

st.sidebar.markdown("---")
st.sidebar.markdown("### About")
st.sidebar.info("""
**OmniAgent** is an automated multi-step productivity engine designed for **namdaza**.
It demonstrates autonomous workflow execution combining LangGraph, Database persistence, and Tool calling.
""")

# Main UI
st.title("🤖 OmniAgent: Multi-Step Productivity Engine")
st.markdown("Automate your personal workflow: **Read Mail ➔ Analyze ➔ Action ➔ Save DB**")

col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("🚀 Trigger Workflow")
    if st.button("Run Email Automation Workflow"):
        with st.spinner("OmniAgent is fetching and processing emails..."):
            try:
                # Run the LangGraph workflow
                initial_state = {
                    "workflow_id": None,
                    "emails": [],
                    "current_email_index": 0,
                    "current_email": None,
                    "analysis": None,
                    "action_result": None,
                    "logs": []
                }
                
                final_state = app_workflow.invoke(initial_state)
                
                st.success("🎉 Workflow executed completely!")
                
                # Render results nicely
                st.subheader("📊 Execution Logs")
                for log in final_state.get("logs", []):
                    st.markdown(f"- {log}")
                    
            except Exception as e:
                st.error(f"Error during execution: {str(e)}")

with col2:
    st.subheader("🧠 System Architecture")
    st.markdown("""
    ```mermaid
    graph TD
        A[Email Inbox] --> B[Fetch Emails]
        B --> C[Analyze Intent]
        C -->|Spam| D[Archive]
        C -->|Billing| E[KB Search & Reply]
        C -->|Partnership| F[CRM & Acknowledge]
        D & E & F --> G[(SQLite DB Logs)]
    ```
    """, unsafe_allow_html=True)
    st.info("Check out the README.md to see the comprehensive System Design breakdown.")

# Database Viewer Section
st.markdown("---")
st.subheader("💾 Database: Workflow Audit Logs")

# Read DB
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./agents_data.db")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
db = SessionLocal()

try:
    logs = db.query(WorkflowLog).order_by(WorkflowLog.created_at.desc()).limit(20).all()
    if logs:
        log_data = []
        for l in logs:
            log_data.append({
                "Time": l.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                "Workflow ID": l.workflow_id[:8] + "...",
                "Source": l.input_source,
                "Step": l.step_name,
                "Status": l.status,
                "Action Taken": l.action_taken
            })
        df = pd.DataFrame(log_data)
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No logs in database yet. Run the workflow above to populate data.")
finally:
    db.close()
