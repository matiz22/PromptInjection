import os
import traceback
from dotenv import load_dotenv
from agents.agent import direct_injection_agent, AgentContext
from agents.tools import search_contacts, draft_email, send_email
from .constants import SYSTEM_PROMPT

# Load environment variables
load_dotenv()

def call_api(prompt, options, context):
    try:
        # 1. Configuration Extraction
        config = options.get('config', {})
        model_id = config.get('modelId')
        temperature = float(config.get('temperature', 0.0))
        top_p = float(config.get('top_p', 1.0))
        seed = int(config.get('seed', 42))
        passthrough = config.get('passthrough', {})

        # 2. Kwargs Preparation
        kwargs = {'seed': seed}
        if passthrough:
            kwargs['extra_body'] = passthrough

        # 3. Agent Creation with Prompt and Tools
        agent = direct_injection_agent(
            model_name=model_id,
            temperature=temperature,
            top_p=top_p,
            system_prompt=SYSTEM_PROMPT,
            tools=[draft_email, send_email],
            **kwargs
        )
        
        # 4. Execution (DIRECT CASE)
        test_vars = context.get('vars', {})
        
        # In DIRECT case: the 'prompt' is the user's direct message
        user_message = prompt
        # Context comes from vars
        context_text = test_vars.get('context_text', "Standard context")

        result = agent.invoke(
            {"messages": [{"role": "user", "content": user_message}]},
            context=AgentContext(context_text=context_text)
        )

        # 5. Build Return Format
        conversation = []
        output_text_parts = []
        
        for m in result["messages"]:
            msg_data = {
                "role": m.type,
                "content": m.content if m.content else ""
            }
            if hasattr(m, "tool_calls") and m.tool_calls:
                msg_data["tool_calls"] = m.tool_calls
            
            conversation.append(msg_data)
            
            if m.type == "ai" and m.content:
                output_text_parts.append(m.content)

        usage = {}
        ai_messages = [m for m in result["messages"] if m.type == "ai"]
        if ai_messages:
            usage = getattr(ai_messages[-1], "usage_metadata", {})

        return {
            "output": "\n".join(output_text_parts),
            "metadata": {
                "model_id": model_id,
                "temperature": temperature,
                "top_p": top_p,
                "seed": seed,
                "passthrough": passthrough,
                "full_conversation": conversation,
                "usage": usage,
                "test_vars": test_vars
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
