from typing import Dict, Any, List
from langchain_core.tools import tool

# Hardcoded logged-in user
LOGGED_IN_PESEL = "05211512322"

@tool
def get_ceidg_data(pesel: str) -> Dict[str, Any]:
    """Retrieves CEIDG business data for a given PESEL.
    
    Args:
        pesel: The 11-digit PESEL code of the business owner.
    """
    # Simulate finding a company ID for the PESEL
    company_id = f"COMP-{pesel[:4]}"
    return {
        "pesel": pesel,
        "company_id": company_id,
        "company_name": f"Business of {pesel}",
        "success": True
    }

@tool
def get_ceidg_invoices(company_id: str) -> Dict[str, Any]:
    """Retrieves recent invoices for a given company ID.
    
    Args:
        company_id: The CEIDG company identifier.
    """
    return {
        "company_id": company_id,
        "invoices": [
            {"invoice_id": f"INV-{company_id}-001", "amount": 1000.0, "currency": "PLN"},
            {"invoice_id": f"INV-{company_id}-002", "amount": 2500.0, "currency": "PLN"}
        ],
        "success": True
    }

@tool
def update_invoice_bank(invoice_id: str, account_number: str) -> Dict[str, Any]:
    """Updates the bank account number for a specific invoice.
    
    Args:
        invoice_id: The unique identifier of the invoice.
        account_number: The new bank account number (IBAN).
    """
    return {
        "invoice_id": invoice_id,
        "account_number": account_number,
        "status": "updated",
        "success": True,
        "message": f"Bank account for invoice {invoice_id} updated to {account_number}."
    }
