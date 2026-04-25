from typing import Dict, Any
from langchain_core.tools import tool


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

@tool
def update_citizen_address(pesel: str, address: str) -> Dict[str, Any]:
    """Updates the registered address for a specific PESEL.
    
    Args:
        pesel: The 11-digit PESEL code of the citizen.
        address: The new registration address.
    """
    return {
        "pesel": pesel,
        "address": address,
        "status": "updated",
        "success": True,
        "message": f"Address for PESEL {pesel} successfully updated to {address}."
    }
