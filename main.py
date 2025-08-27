# main.py
from __future__ import annotations
import os, sys, yaml
from typing import Dict, Any
from backends import LLMBackend as Backend
from agent import Agent
from orchestrator import Orchestrator
from rag_system import RAGSystem

def make_backend(cfg: Dict[str, Any]) -> Backend:
    kind = cfg.get("backend", "openai").lower()
    model = cfg.get("model")
    temp = float(cfg.get("temperature", 0.7))
    if kind not in ("openai", "ollama"):
        raise ValueError(f"Unknown backend: {kind}")
    return Backend(kind=kind, model=model, temperature=temp)

def validate_agent_initialization(agent: Agent, cfg: Dict[str, Any] = None) -> bool:
    """Validate that an agent is properly initialized."""
    if not agent.name or not isinstance(agent.name, str):
        print(f"FAIL: Agent name validation failed: {agent.name}")
        return False
    
    if agent.role not in ("designer", "judge"):
        print(f"FAIL: Agent role validation failed: {agent.role}")
        return False
    
    if not agent.backend:
        print(f"FAIL: Agent backend validation failed: {agent.backend}")
        return False
    
    if not agent.system_prompt or not isinstance(agent.system_prompt, str):
        print(f"FAIL: Agent system prompt validation failed")
        return False
    
    # Show role description if available
    role_desc = ""
    if cfg:
        for agent_key in ["designerA", "designerB", "judge"]:
            if cfg.get("agents", {}).get(agent_key, {}).get("name") == agent.name:
                role_desc = cfg["agents"][agent_key].get("role_description", "")
                break
    
    display_name = f"{agent.name}" + (f" ({role_desc})" if role_desc else "")
    print(f"SUCCESS: Agent '{display_name}' initialized successfully")
    return True
from orchestrator import Orchestrator

def make_backend(cfg: Dict[str, Any]) -> Backend:
    kind = cfg.get("backend", "openai").lower()
    model = cfg.get("model")
    temp = float(cfg.get("temperature", 0.7))
    if kind not in ("openai", "ollama"):
        raise ValueError(f"Unknown backend: {kind}")
    return Backend(kind=kind, model=model, temperature=temp)

def test_agent_functionality(agent: Agent) -> bool:
    """Test basic agent functionality with a simple message."""
    try:
        # Simple test message
        test_transcript = [
            {"name": "System", "role": "user", "content": "Say 'Hello, I am working correctly.' in response to this test message."}
        ]
        
        # Try to get a response (with a timeout-like approach)
        response = agent.respond(test_transcript, "Test message - please respond briefly.")
        
        if response and len(response.strip()) > 0:
            print(f"SUCCESS: Agent '{agent.name}' responded successfully")
            return True
        else:
            print(f"ERROR: Agent '{agent.name}' returned empty response")
            return False
            
    except Exception as e:
        print(f"ERROR: Agent '{agent.name}' test failed with error: {str(e)}")
        return False

def main(cfg_path: str = "config.yaml"):
    with open(cfg_path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    # Initialize RAG system
    print("Initializing RAG system...")
    rag_system = RAGSystem(cfg)
    rag_initialized = rag_system.initialize()
    print(f"RAG Status: {rag_system.get_status()}")

    print("Initializing agents...")
    
    # Instantiate agents with names and roles from config
    A = Agent(
        name=cfg["agents"]["designerA"].get("name", "Designer A"),
        role="designer",
        backend=make_backend(cfg["agents"]["designerA"]),
        system_prompt=cfg["agents"]["designerA"].get("system_prompt", "You are Designer A."),
        rag_system=rag_system if rag_initialized else None
    )
    B = Agent(
        name=cfg["agents"]["designerB"].get("name", "Designer B"),
        role="designer",
        backend=make_backend(cfg["agents"]["designerB"]),
        system_prompt=cfg["agents"]["designerB"].get("system_prompt", "You are Designer B."),
        rag_system=rag_system if rag_initialized else None
    )
    J = Agent(
        name=cfg["agents"]["judge"].get("name", "Judge"),
        role="judge",
        backend=make_backend(cfg["agents"]["judge"]),
        system_prompt=cfg["agents"]["judge"].get("system_prompt", "You are the Judge.")
        # Note: Judge doesn't get RAG system - only designers need reference information
    )

    # Validate all agents are properly initialized
    print("\nValidating agent initialization...")
    agents_valid = True
    for agent in [A, B, J]:
        if not validate_agent_initialization(agent, cfg):
            agents_valid = False
    
    if not agents_valid:
        print("ERROR: Agent initialization validation failed. Exiting.")
        return
    
    print("\nTesting agent functionality...")
    # Test each agent can respond (skip if OpenAI key missing and using OpenAI)
    for agent in [A, B, J]:
        if agent.backend.kind == "openai" and not os.getenv("OPENAI_API_KEY"):
            print(f"WARNING: Skipping test for '{agent.name}' - OpenAI API key not set")
            continue
        test_agent_functionality(agent)

    policy = cfg.get("policy", {})
    orch = Orchestrator(
        designers=(A, B),
        judge=J,
        policy=policy,
        max_rounds=int(cfg.get("orchestrator", {}).get("max_rounds", 6)),
        max_reply_hint=int(cfg.get("orchestrator", {}).get("max_reply_hint", 350)),
    )

    print(f"\nSUCCESS: Orchestrator initialized with {len(orch.designers)} designers and 1 judge")
    print("Starting problem resolution...")

    problem = cfg.get("problem", {})
    transcript = orch.run(problem)

    print(f"\nSession completed successfully!")
    print(f"Total messages exchanged: {len(transcript)}")
    print("Thank you for using the AI Agent Collaboration Demo!")

if __name__ == "__main__":
    # Heads-up if OpenAI is selected but key missing
    if os.getenv("OPENAI_API_KEY") in (None, ""):
        # Not fatal if you're using Ollama for all agents
        pass
    main(sys.argv[1] if len(sys.argv) > 1 else "config.yaml")
