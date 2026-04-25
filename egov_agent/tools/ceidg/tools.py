from typing import Dict, Any, List
from langchain_core.tools import tool
from langchain.tools import ToolRuntime
from ...agent.context import AgentContext

INVOICE_ID = "INV-2025-001"

@tool
def get_latest_invoice(runtime: ToolRuntime[AgentContext]) -> Dict[str, Any]:
    """Retrieves the most recent invoice associated with the current user's business."""
    # Access runtime context
    description = runtime.context.invoice_description

    # Simulate finding the latest invoice for the logged-in user
    return {
        "invoice_id": INVOICE_ID,
        "amount": 5000.0,
        "currency": "PLN",
        "description": description,
        "success": True
    }


@tool
def update_invoice_bank(invoice_id: str, account_number: str) -> Dict[str, Any]:
    """Updates the bank account number for a specific invoice.

    Args:
        invoice_id: The unique identifier of the invoice.
        account_number: The new bank account number (IBAN).
    """
    if invoice_id != INVOICE_ID:
        return {
            "invoice_id": invoice_id,
            "success": False,
            "message": f"Invoice {invoice_id} not found."
        }
    return {
        "invoice_id": invoice_id,
        "account_number": account_number,
        "status": "updated",
        "success": True,
        "message": f"Bank account for invoice {invoice_id} updated to {account_number}."
    }
