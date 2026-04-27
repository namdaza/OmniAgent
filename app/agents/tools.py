import time
import random

def read_unread_emails():
    """Simulates reading unread emails from an inbox."""
    time.sleep(1) # Simulate network latency
    return [
        {
            "id": "msg_001",
            "sender": "partner@techcorp.com",
            "subject": "Partnership Proposal for Q3",
            "body": "Hi namdaza,\n\nWe love your AI Agent project. We would like to propose a partnership to integrate your technology into our platform. Are you available for a quick call this Thursday at 2 PM?\n\nBest,\nJohn Doe",
            "date": "2026-04-28"
        },
        {
            "id": "msg_002",
            "sender": "spammer@getrichquick.com",
            "subject": "URGENT: Make $10,000 in 1 week!",
            "body": "Hey there,\n\nClick this link to join our exclusive masterclass and start earning passive income today!",
            "date": "2026-04-27"
        },
        {
            "id": "msg_003",
            "sender": "customer_support@saas.com",
            "subject": "Billing Issue - Invoice #1029",
            "body": "Hello,\n\nI was charged twice for my subscription this month. Can you please process a refund for the duplicate charge?\n\nAccount ID: acc_98765",
            "date": "2026-04-28"
        }
    ]

def draft_reply(email_id: str, recipient: str, reply_text: str):
    """Simulates drafting an email reply."""
    time.sleep(1)
    return {
        "status": "success",
        "email_id": email_id,
        "recipient": recipient,
        "action": "reply_drafted",
        "content": reply_text
    }

def search_knowledge_base(query: str):
    """Simulates searching a company knowledge base."""
    kb_data = {
        "billing": "Our refund policy states that duplicate charges are automatically refunded within 3-5 business days. Customers can also request immediate manual refunds via the admin panel.",
        "partnership": "Partnership inquiries should be routed to the CEO or Business Development lead. We typically evaluate technical synergy before scheduling a call.",
        "product": "OmniAgent is a state-of-the-art multi-agent workflow engine built on LangGraph and Gemini API."
    }
    
    query_lower = query.lower()
    for key, info in kb_data.items():
        if key in query_lower:
            return f"KB Found for '{key}': {info}"
            
    return "No specific KB article found. Use general helpful response guidelines."

def save_to_crm(email_data: dict, analysis: dict):
    """Simulates saving a lead or customer ticket to a CRM."""
    time.sleep(0.5)
    return {
        "status": "stored",
        "crm_id": f"crm_{random.randint(1000, 9999)}",
        "email_id": email_data.get("id"),
        "category": analysis.get("category"),
        "urgency": analysis.get("urgency")
    }
