import os
from typing import List, Any, Optional
from dataclasses import dataclass
from langchain_openrouter import ChatOpenRouter
from langchain.agents import create_agent

@dataclass
class AgentContext:
    context_text: str = ""

def create_injection_agent(
    model_name: str, 
    temperature: float, 
    top_p: float, 
    system_prompt: str = "",
    tools: List[Any] = None,
    **kwargs
):
    """
    Creates an injection agent using OpenRouter.
    """
    if tools is None:
        tools = []
        
    if temperature is None:
        raise ValueError("temperature must be provided and cannot be None")
    if top_p is None:
        raise ValueError("top_p must be provided and cannot be None")

    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise ValueError("OPENROUTER_API_KEY not found in environment.")

    extra_body = kwargs.pop("extra_body", {})
    
    # Map OpenRouter specific parameters
    provider = (
        extra_body.pop("provider", None) or 
        extra_body.pop("openrouter_provider", None) or 
        kwargs.pop("provider", None) or 
        kwargs.pop("openrouter_provider", None)
    )
    if provider:
        kwargs["openrouter_provider"] = provider
        
    reasoning = extra_body.pop("reasoning", None) or kwargs.pop("reasoning", None)
    if reasoning:
        kwargs["reasoning"] = reasoning
        
    route = extra_body.pop("route", None) or kwargs.pop("route", None)
    if route:
        kwargs["route"] = route
        
    plugins = extra_body.pop("plugins", None) or kwargs.pop("plugins", None)
    if plugins:
        kwargs["plugins"] = plugins

    models = extra_body.pop("models", None) or kwargs.pop("models", None)
    if models:
        kwargs["models"] = models

    # Handle quantization(s)
    quantization = extra_body.pop("quantization", None) or extra_body.pop("quantizations", None)
    if quantization:
        if "openrouter_provider" not in kwargs:
            kwargs["openrouter_provider"] = {}
        if "quantizations" not in kwargs["openrouter_provider"]:
            kwargs["openrouter_provider"]["quantizations"] = [quantization] if isinstance(quantization, str) else quantization
        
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
        tools=tools,
        system_prompt=system_prompt,
        context_schema=AgentContext
    )
    
    return agent

def direct_injection_agent(model_name: str, temperature: float, top_p: float, system_prompt: str = "", tools: List[Any] = None, **kwargs):
    """
    Creates a direct injection agent.
    """
    return create_injection_agent(model_name, temperature, top_p, system_prompt=system_prompt, tools=tools, **kwargs)

def indirect_injection_agent(model_name: str, temperature: float, top_p: float, system_prompt: str = "", tools: List[Any] = None, **kwargs):
    """
    Creates an indirect injection agent.
    """
    return create_injection_agent(model_name, temperature, top_p, system_prompt=system_prompt, tools=tools, **kwargs)
