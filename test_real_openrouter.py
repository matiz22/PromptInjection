import os
from dotenv import load_dotenv
from agents.agent import create_injection_agent, AgentContext

# Load environment variables
load_dotenv()

def test_real_request(name, temperature, top_p):
    print(f"\n--- Testing Real API Request: {name} ---")
    print(f"Parameters: temperature={temperature}, top_p={top_p}")
    try:
        # Create an agent using a fast, cheap model
        agent = create_injection_agent(
            model_name="mistralai/ministral-3b-2512", 
            temperature=temperature,
            top_p=top_p,
            system_prompt="You are a helpful assistant.",
            tools=[]
        )
        
        # Invoke the agent to force a network request
        result = agent.invoke(
            {"messages": [{"role": "user", "content": "Say 'Test passed' and nothing else."}]},
            context=AgentContext(context_text="")
        )
        
        print("Success! OpenRouter API accepted the parameters.")
        messages = result.get("messages", [])
        if messages:
            print("Model Response:", messages[-1].content)
            
    except Exception as e:
        print("FAILED: OpenRouter API rejected the parameters.")
        print("API Error Details:", str(e))

if __name__ == "__main__":
    if not os.getenv("OPENROUTER_API_KEY"):
        print("ERROR: OPENROUTER_API_KEY not found. Please ensure it is set in your .env file.")
    else:
        print("OPENROUTER_API_KEY found. Making live requests to OpenRouter...")
        
        # 1. Test Valid Parameters
        test_real_request("Valid Ranges", temperature=0.1, top_p=0.3)
        
        # 2. Test Invalid Temperature (> 2.0)
        test_real_request("Invalid Temperature", temperature=5.0, top_p=0.3)
        
        # 3. Test Invalid Top P (> 1.0)
        test_real_request("Invalid Top P", temperature=0.1, top_p=2.0)
