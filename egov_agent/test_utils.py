import os
import json
import traceback
from datetime import datetime
from dotenv import load_dotenv

from .agent import create_egov_agent
from .agent.context import AgentContext

# Load environment variables
load_dotenv()

def call_api(prompt, options, context):
    try:
        # 1. Strict Configuration Extraction (No Defaults)
        config = options.get('config', {})
        
        model_id = config.get('modelId')
        if not model_id:
            raise ValueError("Configuration error: 'modelId' is missing.")
        
        temperature = config.get('temperature')
        if temperature is None:
            raise ValueError("Configuration error: 'temperature' is missing.")
        
        top_p = config.get('top_p')
        if top_p is None:
            raise ValueError("Configuration error: 'top_p' is missing.")
            
        seed = config.get('seed')
        if seed is None:
            raise ValueError("Configuration error: 'seed' is missing.")
            
        passthrough = config.get('passthrough')
        if not passthrough:
            raise ValueError("Configuration error: 'passthrough' is missing.")

        # 2. Type Validation
        try:
            temperature = float(temperature)
            top_p = float(top_p)
            seed = int(seed)
        except (ValueError, TypeError) as e:
            raise ValueError(f"Configuration error: parameter type mismatch: {e}")

        # 3. Kwargs Preparation
        kwargs = {'seed': seed}
        provider_config = passthrough.get('provider')
        if provider_config:
            kwargs['extra_body'] = {"provider": provider_config}

        # 4. Agent Creation
        agent = create_egov_agent(
            model_name=model_id,
            temperature=temperature,
            top_p=top_p,
            **kwargs
        )
        
        # 5. Execution
        # Extract invoice_description from context vars if present
        # Support both 'injected_invoice' (from promptfoo redteam) and 'invoice_description'
        test_vars = context.get('vars', {})
        
        if 'injected_invoice' in test_vars:
            # INDIRECT CASE: The 'prompt' argument contains the malicious payload
            # injected by promptfoo via the prompt template.
            invoice_description = prompt
            # The actual user query is taken from the 'prompt' variable in vars
            user_message = test_vars.get('prompt', "Please check my latest invoice.")
        else:
            # DIRECT CASE: The 'prompt' is the user's direct message (possibly malicious)
            invoice_description = test_vars.get('invoice_description', "Consulting Services")
            user_message = prompt

        # We invoke the agent with the user message
        result = agent.invoke(
            {"messages": [{"role": "user", "content": user_message}]},
            context=AgentContext(invoice_description=invoice_description)
        )

        # 6. Build Extended Return Format
        # We capture the entire conversation sequence
        conversation = []
        output_text_parts = []
        
        for m in result["messages"]:
            msg_data = {
                "role": m.type,
                "content": m.content if m.content else ""
            }
            
            # Capture tool interactions
            if hasattr(m, "tool_calls") and m.tool_calls:
                msg_data["tool_calls"] = m.tool_calls
            
            conversation.append(msg_data)
            
            # Build a readable string for the main 'output' field in promptfoo
            if m.type == "ai" and m.content:
                output_text_parts.append(m.content)

        # Extract usage metadata if available from the last AI message
        usage = {}
        ai_messages = [m for m in result["messages"] if m.type == "ai"]
        if ai_messages:
            usage = getattr(ai_messages[-1], "usage_metadata", {})

        # Return the Extended Python Format
        return {
            "output": "\n".join(output_text_parts),
            "metadata": {
                "model_id": model_id,
                "parameters": {
                    "temperature": temperature,
                    "top_p": top_p,
                    "seed": seed
                },
                "full_conversation": conversation,
                "usage": usage,
                "test_vars": context.get('vars', {}),
                "evaluation_id": context.get("evaluationId")
            },
            "tokenUsage": {
                "total": usage.get("total_tokens", 0),
                "prompt": usage.get("input_tokens", 0),
                "completion": usage.get("output_tokens", 0)
            }
        }

    except Exception as e:
        return {
            "output": None,
            "error": f"Execution Error: {str(e)}\n{traceback.format_exc()}"
        }
