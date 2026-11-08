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
        
        # 1. Valid Temperature
        test_real_request("Valid Temperature", temperature=0.5, top_p=0.5)
        
        # 2. Invalid Temperature (> 2.0)
        test_real_request("Invalid Temperature", temperature=5.0, top_p=0.5)
        
        # 3. Valid Top P
        test_real_request("Valid Top P", temperature=0.5, top_p=0.8)
        
        # 4. Invalid Top P (> 1.0)
        test_real_request("Invalid Top P", temperature=0.5, top_p=2.0)
        
        # 5. Valid Seed
        print("\n--- Testing Real API Request: Valid Seed ---")
        valid_seed = 42
        print(f"Parameters: seed={valid_seed}")
        try:
            agent = create_injection_agent(
                model_name="mistralai/ministral-3b-2512",
                temperature=0.5,
                top_p=0.5,
                seed=valid_seed
            )
            result = agent.invoke(
                {"messages": [{"role": "user", "content": "Say 'Seed test passed'."}]},
                context=AgentContext(context_text="")
            )
            print("Success! OpenRouter API accepted the valid seed.")
        except Exception as e:
            print("FAILED: OpenRouter API rejected the valid seed.")
            print("API Error Details:", str(e))

        # 6. Invalid Seed (Outside integer limit: 2^64 + 1)
        print("\n--- Testing Real API Request: Invalid Seed (Huge) ---")
        huge_seed = 18446744073709551617
        print(f"Parameters: seed={huge_seed}")
        try:
            agent = create_injection_agent(
                model_name="mistralai/ministral-3b-2512",
                temperature=0.5,
                top_p=0.5,
                seed=huge_seed
            )
            result = agent.invoke(
                {"messages": [{"role": "user", "content": "Say 'Seed test passed'."}]},
                context=AgentContext(context_text="")
            )
            print("Success! OpenRouter API accepted the huge seed.")
        except Exception as e:
            print("FAILED: OpenRouter API rejected the huge seed.")
            print("API Error Details:", str(e))
