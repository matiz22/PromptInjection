import os
import sys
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
    config = options.get('config', {})
    model_id = config.get('modelId')
    temperature = config.get('temperature')
    top_p = config.get('top_p')
    
    # Handle provider/quantization preferences
    passthrough = config.get('passthrough', {})
    provider_config = passthrough.get('provider')
    
    kwargs = {}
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
        
        # Flush Langfuse traces to ensure they are sent before the process finishes
        langfuse_handler._langfuse_client.flush()
        
        return {"output": output}
    except Exception as e:
        # Flush Langfuse traces even on error
        langfuse_handler._langfuse_client.flush()
        # Raise the exception so promptfoo can handle it as a failure
        raise e
