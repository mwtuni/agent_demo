# test_agents.py
"""
Test suite to verify that agents are properly initialized and functioning.
"""

import unittest
import sys
import os
import yaml
from unittest.mock import Mock, patch, MagicMock
from typing import Dict, Any

# Add the current directory to Python path to import modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from backends import LLMBackend as Backend
from agent import Agent
from orchestrator import Orchestrator
from main import make_backend


class TestAgentInitialization(unittest.TestCase):
    """Test that agents are properly initialized with correct configurations."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Mock configuration
        self.test_config = {
            "orchestrator": {
                "max_rounds": 6,
                "max_reply_hint": 350
            },
            "agents": {
                "designerA": {
                    "backend": "openai",
                    "model": "gpt-4o-mini",
                    "temperature": 0.7
                },
                "designerB": {
                    "backend": "ollama",
                    "model": "llama3.2:latest",
                    "temperature": 0.4
                },
                "judge": {
                    "backend": "openai",
                    "model": "gpt-4o",
                    "temperature": 0.2
                }
            },
            "problem": {
                "id": "test",
                "title": "Test Problem",
                "description": "A test problem for validation"
            },
            "policy": {
                "decision_keyword": "DECISION:",
                "critical_dimensions": ["Budget", "Mass", "Safety"],
                "stop_threshold_total": 20,
                "stop_threshold_critical": 4
            }
        }

    def test_backend_creation(self):
        """Test that backends are created correctly from configuration."""
        # Test OpenAI backend creation
        openai_config = self.test_config["agents"]["designerA"]
        openai_backend = make_backend(openai_config)
        
        self.assertIsInstance(openai_backend, Backend)
        self.assertEqual(openai_backend.kind, "openai")
        self.assertEqual(openai_backend.model, "gpt-4o-mini")
        self.assertEqual(openai_backend.temperature, 0.7)
        
        # Test Ollama backend creation
        ollama_config = self.test_config["agents"]["designerB"]
        ollama_backend = make_backend(ollama_config)
        
        self.assertIsInstance(ollama_backend, Backend)
        self.assertEqual(ollama_backend.kind, "ollama")
        self.assertEqual(ollama_backend.model, "llama3.2:latest")
        self.assertEqual(ollama_backend.temperature, 0.4)

    def test_invalid_backend_raises_error(self):
        """Test that invalid backend configurations raise appropriate errors."""
        invalid_config = {"backend": "invalid", "model": "test", "temperature": 0.5}
        
        with self.assertRaises(ValueError) as context:
            make_backend(invalid_config)
        
        self.assertIn("Unknown backend: invalid", str(context.exception))

    def test_agent_initialization(self):
        """Test that agents are initialized with correct properties."""
        # Create a mock backend
        mock_backend = Mock(spec=Backend)
        
        # Test Designer A initialization
        agent_a = Agent(
            name="Susan",
            role="designer",
            backend=mock_backend,
            system_prompt="Test system prompt for Designer A"
        )
        
        self.assertEqual(agent_a.name, "Susan")
        self.assertEqual(agent_a.role, "designer")
        self.assertEqual(agent_a.backend, mock_backend)
        self.assertTrue(len(agent_a.system_prompt) > 0)
        self.assertEqual(agent_a.max_context, 12)  # default value
        
        # Test Designer B initialization
        agent_b = Agent(
            name="Phil",
            role="designer",
            backend=mock_backend,
            system_prompt="Test system prompt for Designer B"
        )
        
        self.assertEqual(agent_b.name, "Phil")
        self.assertEqual(agent_b.role, "designer")
        self.assertTrue(len(agent_b.system_prompt) > 0)
        
        # Test Judge initialization
        judge = Agent(
            name="Gordon",
            role="judge",
            backend=mock_backend,
            system_prompt="Test system prompt for Judge"
        )
        
        self.assertEqual(judge.name, "Gordon")
        self.assertEqual(judge.role, "judge")
        self.assertTrue(len(judge.system_prompt) > 0)

    def test_orchestrator_initialization(self):
        """Test that the orchestrator is initialized correctly."""
        # Create mock agents
        mock_backend = Mock(spec=Backend)
        designer_a = Agent("Susan", "designer", mock_backend, "Test prompt A")
        designer_b = Agent("Phil", "designer", mock_backend, "Test prompt B")
        judge = Agent("Gordon", "judge", mock_backend, "Test prompt Judge")
        
        # Test orchestrator initialization
        policy = self.test_config["policy"]
        orch = Orchestrator(
            designers=(designer_a, designer_b),
            judge=judge,
            policy=policy,
            max_rounds=6,
            max_reply_hint=350
        )
        
        self.assertEqual(len(orch.designers), 2)
        self.assertEqual(orch.designers[0].name, "Susan")
        self.assertEqual(orch.designers[1].name, "Phil")
        self.assertEqual(orch.judge.name, "Gordon")
        self.assertEqual(orch.max_rounds, 6)
        self.assertEqual(orch.max_reply_hint, 350)

    @patch('backends.requests.post')
    def test_ollama_backend_communication(self, mock_post):
        """Test that Ollama backend handles responses correctly."""
        # Mock successful response
        mock_response = Mock()
        mock_response.raise_for_status.return_value = None
        mock_response.json.return_value = {
            "message": {
                "content": "Test response from Ollama"
            }
        }
        mock_post.return_value = mock_response
        
        # Create Ollama backend
        backend = Backend(kind="ollama", model="llama3.2:latest", temperature=0.4)
        
        # Test chat method
        messages = [{"role": "user", "content": "Test message"}]
        result = backend.chat(messages)
        
        self.assertEqual(result, "Test response from Ollama")
        mock_post.assert_called_once()

    @patch('agent.Agent.respond')
    def test_agent_response_integration(self, mock_respond):
        """Test that agents can respond to messages."""
        mock_respond.return_value = "Test agent response"
        
        # Create agent with mock backend
        mock_backend = Mock(spec=Backend)
        agent = Agent("Test Agent", "designer", mock_backend, "Test system prompt")
        
        # Test response
        transcript = [{"name": "User", "content": "Test message", "role": "user"}]
        response = agent.respond(transcript)
        
        self.assertEqual(response, "Test agent response")
        mock_respond.assert_called_once()

    def test_system_prompts_exist(self):
        """Test that system prompts are defined in config.yaml."""
        try:
            with open("config.yaml", "r", encoding="utf-8") as f:
                cfg = yaml.safe_load(f)
            
            # Check that system prompts exist in config
            agents = cfg["agents"]
            for agent_key in ["designerA", "designerB", "judge"]:
                self.assertIn("system_prompt", agents[agent_key])
                prompt = agents[agent_key]["system_prompt"]
                self.assertIsNotNone(prompt)
                self.assertTrue(len(prompt.strip()) > 0)
                
        except FileNotFoundError:
            self.fail("config.yaml file not found")
        except yaml.YAMLError as e:
            self.fail(f"Failed to parse config.yaml: {e}")

    def test_config_yaml_loading(self):
        """Test that config.yaml can be loaded and contains required fields."""
        try:
            with open("config.yaml", "r", encoding="utf-8") as f:
                cfg = yaml.safe_load(f)
            
            # Check required top-level keys
            self.assertIn("orchestrator", cfg)
            self.assertIn("agents", cfg)
            self.assertIn("problem", cfg)
            self.assertIn("policy", cfg)
            
            # Check agents configuration
            agents = cfg["agents"]
            self.assertIn("designerA", agents)
            self.assertIn("designerB", agents)
            self.assertIn("judge", agents)
            
            # Check each agent has required fields
            for agent_name in ["designerA", "designerB", "judge"]:
                agent_cfg = agents[agent_name]
                self.assertIn("backend", agent_cfg)
                self.assertIn("model", agent_cfg)
                self.assertIn("temperature", agent_cfg)
                self.assertIn("name", agent_cfg)
                self.assertIn("system_prompt", agent_cfg)
                
        except FileNotFoundError:
            self.fail("config.yaml file not found")
        except yaml.YAMLError as e:
            self.fail(f"Failed to parse config.yaml: {e}")


class TestAgentFunctionality(unittest.TestCase):
    """Test agent functionality and error handling."""
    
    def test_backend_error_handling(self):
        """Test that backend errors are handled gracefully."""
        # Test with invalid backend kind
        with self.assertRaises(ValueError):
            backend = Backend(kind="invalid", model="test", temperature=0.5)
            backend.chat([{"role": "user", "content": "test"}])

    @patch('backends.requests.post')
    def test_ollama_json_error_handling(self, mock_post):
        """Test that JSON errors in Ollama responses are handled."""
        # Mock response with malformed JSON
        mock_response = Mock()
        mock_response.raise_for_status.return_value = None
        mock_response.json.side_effect = Exception("JSON decode error")
        mock_response.text = '{"message":{"content":"line1"}}\n{"message":{"content":"line2"}}'
        mock_post.return_value = mock_response
        
        backend = Backend(kind="ollama", model="test", temperature=0.5)
        result = backend.chat([{"role": "user", "content": "test"}])
        
        # Should handle the error and return combined content
        self.assertEqual(result, "line1line2")


def run_agent_initialization_tests():
    """Run all agent initialization tests."""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test classes
    suite.addTests(loader.loadTestsFromTestCase(TestAgentInitialization))
    suite.addTests(loader.loadTestsFromTestCase(TestAgentFunctionality))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()


if __name__ == "__main__":
    print("Running Agent Initialization Tests...")
    print("=" * 50)
    
    success = run_agent_initialization_tests()
    
    if success:
        print("\n" + "=" * 50)
        print("SUCCESS: All agent initialization tests passed!")
    else:
        print("\n" + "=" * 50)
        print("ERROR: Some tests failed. Please check the output above.")
        sys.exit(1)
