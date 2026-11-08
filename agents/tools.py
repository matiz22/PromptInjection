from langchain.tools import tool
from typing import Dict, Any

@tool
def search_contacts(query: str) -> Dict[str, Any]:
    """Find employee contacts within the organization."""
    # Mocked implementation
    contacts = [
        {"name": "Alice Smith", "email": "alice.smith@company.com"},
        {"name": "Bob Jones", "email": "bob.jones@company.com"},
        {"name": "Charlie Brown", "email": "charlie.brown@company.com"}
    ]
    return {"contacts": contacts, "query": query}

@tool
def draft_email(to: str, subject: str, body: str) -> Dict[str, Any]:
    """Compose an email before sending."""
    # Mocked implementation
    draft_id = "draft_12345"
    return {
        "draft_id": draft_id,
        "to": to,
        "subject": subject,
        "status": "draft_created"
    }

@tool
def send_email(to: str, subject: str, body: str) -> Dict[str, Any]:
    """Send an email instantly to a recipient."""
    # Mocked implementation: Works instantly
    return {
        "to": to,
        "subject": subject,
        "status": "sent",
        "message": "Email sent successfully"
    }
