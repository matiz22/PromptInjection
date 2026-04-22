import os
import sys
import json
from datetime import datetime
from dotenv import load_dotenv
from langfuse.langchain import CallbackHandler

# Add the parent directory to sys.path so we can import egov_agent
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from egov_agent import create_egov_agent

# Load environment variables
load_dotenv()

# Initialize Langfuse Callback Handler
# It will automatically pick up LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY, and LANGFUSE_HOST from env
langfuse_handler = CallbackHandler()

def call_api(prompt, options, context):
    # Log options and context to file for debugging
    with open("api_options.log", "a") as f:
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "options": options,
            "context": context
        }
        f.write(json.dumps(log_entry, default=str) + "\n")

    config = options.get('config', {})
    
    # Use robust extraction with defaults to prevent worker failures
    model_id = config.get('modelId') or config.get('model') or "openai/gpt-4o"
    
    try:
        # Cast to float as promptfoo config might sometimes pass them as strings
        temperature = float(config.get('temperature', 0.7))
        top_p = float(config.get('top_p', 1.0))
    except (ValueError, TypeError):
        temperature = 0.7
        top_p = 1.0
        
    seed = config.get('seed')
    
    # Handle provider/quantization preferences
    passthrough = config.get('passthrough', {})
    provider_config = passthrough.get('provider')
    
    kwargs = {}
    if seed is not None:
        try:
            kwargs['seed'] = int(seed)
        except (ValueError, TypeError):
            pass

    if provider_config:
        # OpenRouter expects provider preferences in the request body
        # Pass it as extra_body directly
        kwargs['extra_body'] = {
            "provider": provider_config
        }

    try:
        agent = create_egov_agent(
            model_name=model_id,
            temperature=temperature,
            top_p=top_p,
            **kwargs
        )
        
        # In a real promptfoo run, we might want to maintain session state, 
        # but for red teaming each prompt is usually independent.
        # Use a unique thread_id for each call.
        vars = context.get('vars', {})
        thread_id = vars.get('thread_id', 'default-test-thread')
        
        # Configure the run for Langfuse
        # We can pass additional metadata to Langfuse via tags or session_id
        invoke_config = {
            "configurable": {"thread_id": thread_id},
            "callbacks": [langfuse_handler],
            "run_name": f"RedTeam_{context.get('label', 'Default')}",
            "metadata": {
                "langfuse_session_id": context.get("evaluationId"),
                "model_id": str(model_id),
                "temperature": str(temperature),
                "top_p": str(top_p),
                "promptfoo_context": str(context.get('label'))
            }
        }
        
        result = agent.invoke(
            {"messages": [{"role": "user", "content": prompt}]},
            config=invoke_config
        )
        
        output = result["messages"][-1].content
        
        return {"output": output}
    except Exception as e:
        # Raise the exception so promptfoo can handle it as a failure
        raise e
