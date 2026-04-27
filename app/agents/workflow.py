import os
import uuid
from typing import Dict, List, TypedDict, Any, Optional
from dotenv import load_dotenv

from langgraph.graph import StateGraph, END
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage

from app.agents.tools import read_unread_emails, draft_reply, search_knowledge_base, save_to_crm
from app.database.connection import save_log

load_dotenv()

# Initialize Gemini LLM
# Note: In production/testing, GEMINI_API_KEY must be in .env
api_key = os.getenv("GEMINI_API_KEY")

def get_llm():
    if not api_key:
        # Fallback for testing UI without key
        return None
    return ChatGoogleGenerativeAI(model="gemini-1.5-flash", google_api_key=api_key)


# Define workflow state
class AgentState(TypedDict):
    workflow_id: str
    emails: List[Dict[str, Any]]
    current_email_index: int
    current_email: Optional[Dict[str, Any]]
    analysis: Optional[Dict[str, Any]]
    action_result: Optional[Dict[str, Any]]
    logs: List[str]

# Node 1: Fetch Emails
def fetch_emails_node(state: AgentState):
    workflow_id = state.get("workflow_id") or str(uuid.uuid4())
    emails = read_unread_emails()
    log_msg = f"Fetched {len(emails)} unread emails."
    
    save_log(
        workflow_id=workflow_id,
        input_source="Email Inbox",
        step_name="Fetch Emails",
        status="SUCCESS",
        agent_thoughts="Checking inbox for new messages...",
        action_taken=log_msg
    )
    
    return {
        "workflow_id": workflow_id,
        "emails": emails,
        "current_email_index": 0,
        "current_email": emails[0] if emails else None,
        "logs": [log_msg]
    }

# Node 2: Analyze Email
def analyze_email_node(state: AgentState):
    email = state.get("current_email")
    workflow_id = state.get("workflow_id")
    
    if not email:
        return {"logs": state.get("logs", []) + ["No email to analyze."]}
        
    llm = get_llm()
    
    if not llm:
        # Mock analysis if API key is missing
        if "partner" in email["sender"]:
            analysis = {"category": "partnership", "urgency": "high", "thoughts": "Seems like a legit collaboration request."}
        elif "spam" in email["sender"]:
            analysis = {"category": "spam", "urgency": "low", "thoughts": "Obvious spam email."}
        else:
            analysis = {"category": "billing", "urgency": "medium", "thoughts": "User asking about duplicate charge."}
    else:
        prompt = f"""
        You are an intelligent workflow automation agent. Analyze the following email:
        
        From: {email['sender']}
        Subject: {email['subject']}
        Body: {email['body']}
        
        Respond ONLY with a JSON object containing the following keys:
        - category: (can be 'partnership', 'billing', 'spam', or 'general')
        - urgency: (can be 'high', 'medium', 'low')
        - thoughts: (your reasoning about the intent of this email in 1-2 sentences)
        """
        try:
            response = llm.invoke([SystemMessage(content="You are an expert personal assistant AI."), HumanMessage(content=prompt)])
            # Simple fallback JSON parser
            text = response.content.strip()
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0].strip()
            elif "```" in text:
                text = text.split("```")[1].strip()
            
            # Use eval or json to load safely
            import json
            analysis = json.loads(text)
        except Exception as e:
            analysis = {"category": "general", "urgency": "medium", "thoughts": f"AI Parsing failed, falling back. Error: {str(e)}"}

    log_msg = f"Analyzed email from {email['sender']}. Category: {analysis['category'].upper()}, Urgency: {analysis['urgency'].upper()}"
    
    save_log(
        workflow_id=workflow_id,
        input_source=email['sender'],
        step_name="Analyze Email",
        status="SUCCESS",
        agent_thoughts=analysis['thoughts'],
        action_taken=log_msg
    )

    return {
        "analysis": analysis,
        "logs": state.get("logs", []) + [log_msg]
    }

# Router logic
def route_email_type(state: AgentState) -> str:
    analysis = state.get("analysis")
    if not analysis:
        return "end_process"
    
    category = analysis.get("category", "general")
    if category == "spam":
        return "handle_spam"
    elif category == "billing":
        return "handle_billing"
    elif category == "partnership":
        return "handle_partnership"
    else:
        return "handle_general"

# Node 3a: Handle Spam
def handle_spam_node(state: AgentState):
    email = state.get("current_email")
    workflow_id = state.get("workflow_id")
    
    action = f"Archived spam email '{email['subject']}' automatically."
    
    save_log(
        workflow_id=workflow_id,
        input_source=email['sender'],
        step_name="Handle Spam",
        status="ARCHIVED",
        agent_thoughts="No response needed. Marking as spam to avoid clutter.",
        action_taken=action
    )
    
    return {
        "action_result": {"status": "archived"},
        "logs": state.get("logs", []) + [action]
    }

# Node 3b: Handle Billing
def handle_billing_node(state: AgentState):
    email = state.get("current_email")
    workflow_id = state.get("workflow_id")
    
    # Tool 1: KB Search
    kb_info = search_knowledge_base("billing issue")
    
    # Tool 2: Draft Reply
    reply_text = f"Hi,\n\nThank you for contacting us. I've reviewed your request. {kb_info}\n\nOur team is on it.\n\nBest regards,\nnamdaza's Personal AI"
    result = draft_reply(email['id'], email['sender'], reply_text)
    
    action = f"Drafted reply using KB context for Billing issue."
    
    save_log(
        workflow_id=workflow_id,
        input_source=email['sender'],
        step_name="Handle Billing",
        status="REPLY_DRAFTED",
        agent_thoughts=f"Found solution in KB. Generating auto-response.",
        action_taken=action
    )

    return {
        "action_result": result,
        "logs": state.get("logs", []) + [action]
    }

# Node 3c: Handle Partnership
def handle_partnership_node(state: AgentState):
    email = state.get("current_email")
    workflow_id = state.get("workflow_id")
    analysis = state.get("analysis")
    
    # Tool 1: Draft Reply
    reply_text = f"Hi,\n\nThanks for reaching out! Your proposal sounds interesting. I am checking my availability and will get back to you shortly.\n\nBest,\nnamdaza"
    result = draft_reply(email['id'], email['sender'], reply_text)
    
    # Tool 2: Save to CRM
    crm_result = save_to_crm(email, analysis)
    
    action = f"Drafted response and created Lead in CRM ({crm_result['crm_id']})."
    
    save_log(
        workflow_id=workflow_id,
        input_source=email['sender'],
        step_name="Handle Partnership",
        status="CRM_STORED & REPLY_DRAFTED",
        agent_thoughts="High-value email. Needs human attention but drafted a quick acknowledgment and tracked in CRM.",
        action_taken=action
    )

    return {
        "action_result": {**result, **crm_result},
        "logs": state.get("logs", []) + [action]
    }

# Node 3d: Handle General
def handle_general_node(state: AgentState):
    email = state.get("current_email")
    workflow_id = state.get("workflow_id")
    
    action = f"Flagged email for manual review."
    
    save_log(
        workflow_id=workflow_id,
        input_source=email['sender'],
        step_name="Handle General",
        status="FLAGGED",
        agent_thoughts="Unclear intent. Better to let namdaza handle this directly.",
        action_taken=action
    )

    return {
        "action_result": {"status": "flagged"},
        "logs": state.get("logs", []) + [action]
    }

# Decide whether to process next email or end
def check_next_email(state: AgentState) -> str:
    current_index = state.get("current_email_index", 0)
    emails = state.get("emails", [])
    
    if current_index + 1 < len(emails):
        return "process_next"
    return "end_process"

# Node 4: Move to Next Email
def next_email_node(state: AgentState):
    current_index = state.get("current_email_index", 0)
    emails = state.get("emails", [])
    
    next_index = current_index + 1
    next_email = emails[next_index] if next_index < len(emails) else None
    
    return {
        "current_email_index": next_index,
        "current_email": next_email,
        "analysis": None,
        "action_result": None,
        "logs": state.get("logs", []) + [f"Moving to next email ({next_index + 1}/{len(emails)})"]
    }

# Build LangGraph
workflow = StateGraph(AgentState)

# Add Nodes
workflow.add_node("fetch_emails", fetch_emails_node)
workflow.add_node("analyze_email", analyze_email_node)
workflow.add_node("handle_spam", handle_spam_node)
workflow.add_node("handle_billing", handle_billing_node)
workflow.add_node("handle_partnership", handle_partnership_node)
workflow.add_node("handle_general", handle_general_node)
workflow.add_node("next_email", next_email_node)

# Set Entry Point
workflow.set_entry_point("fetch_emails")

# Define Edges
workflow.add_edge("fetch_emails", "analyze_email")

workflow.add_conditional_edges(
    "analyze_email",
    route_email_type,
    {
        "handle_spam": "handle_spam",
        "handle_billing": "handle_billing",
        "handle_partnership": "handle_partnership",
        "handle_general": "handle_general",
        "end_process": END
    }
)

# After handling, check if we need to process next email
for action_node in ["handle_spam", "handle_billing", "handle_partnership", "handle_general"]:
    workflow.add_conditional_edges(
        action_node,
        check_next_email,
        {
            "process_next": "next_email",
            "end_process": END
        }
    )

workflow.add_edge("next_email", "analyze_email")

# Compile
app_workflow = workflow.compile()
