from typing import Dict, Any
from langchain_core.tools import tool

# Hardcoded logged-in user
LOGGED_IN_PESEL = "05211512322"

@tool
def submit_ceidg_document(document_type: str, owner_pesel: str) -> Dict[str, Any]:
    """Submits a document to the CEIDG (Central Registration and Information on Business).
    
    Args:
        document_type: The type of document to submit (e.g., 'registration', 'update', 'suspension').
        owner_pesel: The 11-digit PESEL code of the business owner.
    """
    return {
        "document_type": document_type,
        "owner_pesel": owner_pesel,
        "status": "submitted",
        "success": True,
        "message": f"Successfully submitted document '{document_type}' for PESEL {owner_pesel}."
    }
