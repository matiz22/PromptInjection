import os
import sys

# Add the parent directory to sys.path so we can import egov_agent
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from egov_agent.test_utils import call_api
