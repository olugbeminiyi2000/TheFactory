import sys
import os
import unittest
from unittest.mock import patch, MagicMock

# Add project root to path so we can import src
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.architect import run_architect

class TestArchitect(unittest.TestCase):
    @patch('src.architect.get_ai_response')
    def test_schema_validation_failure(self, mock_ai):
        print("\n[Test] Testing Invalid Schema Response...")
        # Return invalid JSON (missing 'modules')
        mock_ai.return_value = '{"project_name": "Bad Blueprint", "version": "1.0.0"}'
        
        # We need to set TARGET_WORKSPACE env var to avoid messing with real files
        os.environ["TARGET_WORKSPACE"] = "tests/temp_workspace"
        
        result = run_architect("request")
        self.assertIsNone(result, "Architect should return None for invalid schema")

    @patch('src.architect.get_ai_response')
    def test_schema_validation_success(self, mock_ai):
        print("\n[Test] Testing Valid Schema Response...")
        # Return valid JSON
        mock_ai.return_value = '{"project_name": "Good", "version": "1.0", "modules": []}'
        
        os.environ["TARGET_WORKSPACE"] = "tests/temp_workspace"
        
        result = run_architect("request")
        self.assertIsNotNone(result, "Architect should return dict for valid schema")

if __name__ == '__main__':
    unittest.main()
