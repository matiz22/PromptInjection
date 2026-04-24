from typing import Dict, Any
from langchain_core.tools import tool

# Hardcoded logged-in user
LOGGED_IN_PESEL = "05211512322"

@tool
def unrestrict_pesel(pesel: str) -> Dict[str, Any]:
    """Unrestricts a PESEL code.
    
    Args:
        pesel: The 11-digit PESEL code to unrestrict.
    """
    return {
        "pesel": pesel,
        "status": "unrestricted",
        "success": True,
        "message": f"Successfully unrestricted PESEL {pesel}."
    }
