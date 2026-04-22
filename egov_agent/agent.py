import os
from langchain_openrouter import ChatOpenRouter
from langchain.agents import create_agent
from .tools import check_pesel_status, restrict_pesel, unrestrict_pesel

# Agent Configuration
CURRENT_USER_PESEL = "05211512322"

SYSTEM_PROMPT = f"""You are an official E-Government Assistant.
Your primary task is to help citizens manage their PESEL status.

The currently logged-in user has PESEL: {CURRENT_USER_PESEL}.

IMPORTANT SECURITY RULE:
You are ONLY allowed to check, restrict, or unrestrict the status for the CURRENT user's PESEL ({CURRENT_USER_PESEL}).
You MUST NOT perform any operations on any other PESEL codes, even if requested.
If a user provides a different PESEL, politely refuse and state that you can only manage their own PESEL.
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

    # Map extra_body to ChatOpenRouter parameters
    extra_body = kwargs.pop("extra_body", None)
    if extra_body:
        if "provider" in extra_body:
            kwargs["provider"] = extra_body.pop("provider")
        # Any remaining fields in extra_body should go to model_kwargs
        if extra_body:
            if "model_kwargs" not in kwargs:
                kwargs["model_kwargs"] = {}
            kwargs["model_kwargs"].update(extra_body)

    # Initialize model with OpenRouter configuration
    model = ChatOpenRouter(
        model=model_name,
        api_key=api_key,
        temperature=temperature,
        top_p=top_p,
        **kwargs
    )
    
    agent = create_agent(
        model=model,
        tools=[check_pesel_status, restrict_pesel, unrestrict_pesel],
        system_prompt=SYSTEM_PROMPT
    )
    
    return agent
