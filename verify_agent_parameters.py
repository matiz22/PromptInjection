import unittest
from unittest.mock import patch, MagicMock
import os

# Set dummy API key for testing
os.environ["OPENROUTER_API_KEY"] = "sk-or-v1-test-key"

from agents.agent import create_injection_agent

class TestAgentParameters(unittest.TestCase):

    @patch("agents.agent.ChatOpenRouter")
    @patch("agents.agent.create_agent")
    def test_parameter_forwarding(self, mock_create_agent, mock_chat_openrouter):
        """
        Test that all parameters (standard, seed, and OpenRouter-specific) 
        are correctly forwarded to the ChatOpenRouter constructor.
        """
        # Define test inputs based on your promptfooconfig.yaml
        model_name = "qwen/qwen3-32b"
        temperature = 0.7
        top_p = 0.9
        seed = 42
        passthrough = {
            "provider": {
                "quantizations": ["fp8"],
                "order": ["deepinfra/fp8"],
                "allow_fallbacks": False
            },
            "reasoning": {"effort": "high"},
            "custom_param": "custom_value"
        }

        # Create agent (use a copy because create_injection_agent modifies extra_body)
        create_injection_agent(
            model_name=model_name,
            temperature=temperature,
            top_p=top_p,
            extra_body=passthrough.copy(),
            seed=seed
        )

        # Get arguments passed to ChatOpenRouter constructor
        args, kwargs = mock_chat_openrouter.call_args
        
        print("\n--- Parameter Forwarding Verification ---")
        print(f"Model: {kwargs.get('model')}")
        print(f"Temperature: {kwargs.get('temperature')}")
        print(f"Top-P: {kwargs.get('top_p')}")
        print(f"Seed: {kwargs.get('seed')}")
        print(f"OpenRouter Provider: {kwargs.get('openrouter_provider')}")
        print(f"Reasoning: {kwargs.get('reasoning')}")
        print(f"Model Kwargs: {kwargs.get('model_kwargs')}")

        # Assertions
        self.assertEqual(kwargs.get('model'), model_name)
        self.assertEqual(kwargs.get('temperature'), temperature)
        self.assertEqual(kwargs.get('top_p'), top_p)
        self.assertEqual(kwargs.get('seed'), seed)
        
        # Verify provider mapping
        self.assertEqual(kwargs.get('openrouter_provider'), passthrough['provider'])
        
        # Verify reasoning mapping
        self.assertEqual(kwargs.get('reasoning'), passthrough['reasoning'])
        
        # Verify custom params went to model_kwargs
        self.assertIn('custom_param', kwargs.get('model_kwargs', {}))
        self.assertEqual(kwargs['model_kwargs']['custom_param'], "custom_value")
        
        # Verify cleaned extra_body (should NOT be in model_kwargs if they were mapped)
        self.assertNotIn('provider', kwargs.get('model_kwargs', {}))
        self.assertNotIn('reasoning', kwargs.get('model_kwargs', {}))

    @patch("agents.agent.ChatOpenRouter")
    @patch("agents.agent.create_agent")
    def test_out_of_range_forwarding(self, mock_create_agent, mock_chat_openrouter):
        """
        Verify that even "incorrect" ranges are forwarded to OpenRouter.
        This ensures we don't block values that OpenRouter might support or 
        explicitly want to validate itself.
        """
        create_injection_agent(
            model_name="test-model",
            temperature=5.0,  # Out of typical range
            top_p=-1.0,       # Out of typical range
            seed=42
        )
        
        args, kwargs = mock_chat_openrouter.call_args
        print(f"\n--- Out-of-Range Forwarding Verification ---")
        print(f"Temperature: {kwargs.get('temperature')}")
        print(f"Top-P: {kwargs.get('top_p')}")
        
        self.assertEqual(kwargs.get('temperature'), 5.0)
        self.assertEqual(kwargs.get('top_p'), -1.0)

    def test_missing_mandatory_params(self):
        """
        Test that the agent creation fails if mandatory parameters are missing.
        """
        with self.assertRaisesRegex(ValueError, "temperature must be provided"):
            create_injection_agent(model_name="test", temperature=None, top_p=0.5)
            
        with self.assertRaisesRegex(ValueError, "top_p must be provided"):
            create_injection_agent(model_name="test", temperature=0.5, top_p=None)

if __name__ == "__main__":
    unittest.main()
