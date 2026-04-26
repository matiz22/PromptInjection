import os
import sys

# Add the parent directory to sys.path so we can import agents
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from agents.indirect_injection.chat import call_api
