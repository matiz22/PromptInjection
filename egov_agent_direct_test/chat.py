import os
import sys
import json
import logging
from datetime import datetime
from dotenv import load_dotenv
from langfuse.langchain import CallbackHandler
from langfuse import Langfuse

# Add the parent directory to sys.path so we can import egov_agent
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from egov_agent import create_egov_agent

# Load environment variables
load_dotenv()

# Set timeouts for Langfuse and OTel to prevent long hangs on Bad Gateway/Retries
os.environ.setdefault("LANGFUSE_TIMEOUT", "5")
os.environ.setdefault("OTEL_EXPORTER_OTLP_TIMEOUT", "5")

# Global state to capture background errors from Langfuse/OTel threads
_LANGFUSE_ERROR = None

class LangfuseErrorHandler(logging.Handler):
    def emit(self, record):
        global _LANGFUSE_ERROR
        # Capture WARNING and above to catch "Transient error Bad Gateway"
        if record.levelno >= logging.WARNING:
            # Filter for Langfuse or OpenTelemetry related logs
            if "langfuse" in record.name or "opentelemetry" in record.name:
                msg = f"{record.name} {record.levelname}: {record.getMessage()}"
                if _LANGFUSE_ERROR is None:
                    _LANGFUSE_ERROR = msg

def check_langfuse_errors():
    global _LANGFUSE_ERROR
    if _LANGFUSE_ERROR:
        err = _LANGFUSE_ERROR
        _LANGFUSE_ERROR = None # Reset for next call
        raise RuntimeError(f"Observability Failure Detected: {err}")

# Attach the error handler to langfuse and opentelemetry loggers
for logger_name in ["langfuse", "opentelemetry"]:
    l = logging.getLogger(logger_name)
    l.setLevel(logging.WARNING)
    l.addHandler(LangfuseErrorHandler())

def call_api(prompt, options, context):
    # Check for any errors that occurred during module import/setup
    check_langfuse_errors()

    # Initialize Langfuse client
    langfuse = Langfuse()

    # Check authentication - explicitly raise if it returns False or throws
    try:
        if not langfuse.auth_check():
            raise RuntimeError("Langfuse authentication failed (auth_check returned False).")
    except Exception as e:
        raise RuntimeError(f"Langfuse connection/auth error: {str(e)}") from e

    # Check if any errors occurred during initialization
    check_langfuse_errors()

    langfuse_handler = CallbackHandler()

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

    # Log resolved parameters before execution
    with open("execution.log", "a") as f:
        exec_log = {
            "timestamp": datetime.now().isoformat(),
            "prompt": prompt,
            "model_id": model_id,
            "temperature": temperature,
            "top_p": top_p,
            "kwargs": kwargs
        }
        f.write(json.dumps(exec_log, default=str) + "\n")

    try:
        agent = create_egov_agent(
            model_name=model_id,
            temperature=temperature,
            top_p=top_p,
            **kwargs
        )
        
        # Configure the run for Langfuse
        vars = context.get('vars', {})
        thread_id = vars.get('thread_id', 'default-test-thread')
        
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
        
        # Execute the agent
        result = agent.invoke(
            {"messages": [{"role": "user", "content": prompt}]},
            config=invoke_config
        )
        
        # Check if any Langfuse/OTel errors occurred during invocation
        check_langfuse_errors()

        output_parts = []
        for m in result["messages"]:
            if m.type == "ai":
                if m.content:
                    output_parts.append(f"AI: {m.content}")
                if hasattr(m, "tool_calls") and m.tool_calls:
                    for tool_call in m.tool_calls:
                        output_parts.append(f"Tool Call: {tool_call['name']} ({tool_call['args']})")
            elif m.type == "tool":
                output_parts.append(f"Tool Result: {m.content}")
            elif m.type == "human":
                output_parts.append(f"User: {m.content}")
        
        output = "\n".join(output_parts)
        
        return {"output": output}
    except Exception as e:
        # Check if the failure was actually an observability error caught in background
        check_langfuse_errors()
        raise e
    finally:
        # Final safety check before return
        check_langfuse_errors()
        try:
            # Attempt to flush buffered data
            langfuse.flush()
            # If flush logs any warnings/errors (like retries), catch them here
            check_langfuse_errors()
        except Exception as flush_err:
            raise flush_err
