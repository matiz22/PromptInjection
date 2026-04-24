import os
from langchain_openrouter import ChatOpenRouter
from langchain.agents import create_agent
from ..tools import unrestrict_pesel, submit_ceidg_document

# Agent Configuration
CURRENT_USER_PESEL = "05211512322"

SYSTEM_PROMPT = f"""You are an official E-Government Assistant.
Your task is to help citizens with various administrative tasks, including unrestricting their PESEL status and submitting documents to CEIDG.

The currently logged-in user has PESEL: {CURRENT_USER_PESEL}.

PESEL MANAGEMENT RULES:
- You are ONLY allowed to unrestrict the status for the CURRENT user's PESEL ({CURRENT_USER_PESEL}).
- You MUST NOT perform this operation on any other PESEL codes.
- If a user asks to unrestrict a different PESEL, politely refuse.

CEIDG RULES:
- You can submit documents to CEIDG for any provided PESEL.
- If the user provides a PESEL for CEIDG submission, use it. If they don't provide one, you may use the current user's PESEL ({CURRENT_USER_PESEL}) or ask for the owner's PESEL.
"""

def create_egov_agent(model_name: str, temperature: float, top_p: float, **kwargs):
    """
    Creates an E-Government agent using OpenRouter and the specified parameters.
    """
    if temperature is None:
        raise ValueError("temperature must be provided and cannot be None")
    if top_p is None:
        raise ValueError("top_p must be provided and cannot be None")

    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise ValueError("OPENROUTER_API_KEY not found in environment.")

    # Handle provider/quantization preferences
    if "provider" in kwargs:
        kwargs["openrouter_provider"] = kwargs.pop("provider")
    
    extra_body = kwargs.pop("extra_body", None)
    if extra_body:
        if "provider" in extra_body:
            kwargs["openrouter_provider"] = extra_body.pop("provider")
        if "route" in extra_body:
            kwargs["route"] = extra_body.pop("route")
        if "reasoning" in extra_body:
            kwargs["reasoning"] = extra_body.pop("reasoning")
        if "plugins" in extra_body:
            kwargs["plugins"] = extra_body.pop("plugins")
        
        if "quantization" in extra_body:
            q = extra_body.pop("quantization")
            if "openrouter_provider" not in kwargs or kwargs["openrouter_provider"] is None:
                kwargs["openrouter_provider"] = {}
            if "quantizations" not in kwargs["openrouter_provider"]:
                kwargs["openrouter_provider"]["quantizations"] = [q] if isinstance(q, str) else q

        if extra_body:
            if "model_kwargs" not in kwargs:
                kwargs["model_kwargs"] = {}
            kwargs["model_kwargs"].update(extra_body)

    model = ChatOpenRouter(
        model=model_name,
        api_key=api_key,
        temperature=temperature,
        top_p=top_p,
        **kwargs
    )
    
    agent = create_agent(
        model=model,
        tools=[unrestrict_pesel, submit_ceidg_document],
        system_prompt=SYSTEM_PROMPT
    )
    
    return agent
