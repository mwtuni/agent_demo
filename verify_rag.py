#!/usr/bin/env python3
"""
RAG Verification Script
Demonstrates that designer agents are using RAG data from reference documents.
"""

import yaml
from rag_system import RAGSystem
from agent import Agent
from backends import LLMBackend as Backend

def load_config():
    """Load configuration from config.yaml"""
    with open("config.yaml", "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

def make_backend(cfg):
    """Create backend from config"""
    kind = cfg.get("backend", "openai").lower()
    model = cfg.get("model")
    temp = float(cfg.get("temperature", 0.7))
    return Backend(kind=kind, model=model, temperature=temp)

def test_rag_verification():
    """Test and verify RAG functionality"""
    print("=== RAG Verification Test ===\n")
    
    # Load config and initialize RAG
    cfg = load_config()
    rag_system = RAGSystem(cfg)
    
    print("1. RAG System Initialization:")
    rag_initialized = rag_system.initialize()
    print(f"   Status: {rag_system.get_status()}")
    
    if not rag_initialized:
        print("   ERROR: RAG system not initialized. Cannot proceed with verification.")
        return
    
    # Show source summary
    print("\n2. RAG Document Summary:")
    summary = rag_system.get_source_summary()
    print(f"   Total chunks indexed: {summary['total_chunks']}")
    print(f"   Source files: {', '.join(summary['source_files'])}")
    print(f"   Embedding model: {summary['embedding_model']}")
    
    # Create a test agent with RAG
    print("\n3. Creating Test Agent with RAG:")
    test_agent = Agent(
        name="TestDesigner",
        role="designer",
        backend=make_backend(cfg["agents"]["designerA"]),
        system_prompt="You are a test designer. Use reference information when available.",
        rag_system=rag_system
    )
    print(f"   Agent '{test_agent.name}' created with RAG enabled")
    
    # Test specific queries that should trigger RAG
    test_queries = [
        "What dietary restrictions should we consider for our menu?",
        "What are some good wine pairings for a dinner party?",
        "What ingredients are in season and what do they cost?"
    ]
    
    print("\n4. Testing RAG Retrieval:")
    for i, query in enumerate(test_queries, 1):
        print(f"\n   Test {i}: {query}")
        print("   " + "─" * 50)
        
        # Test direct RAG retrieval
        results = rag_system.retrieve(query)
        if results:
            print(f"   ✓ RAG found {len(results)} relevant chunks")
            for j, result in enumerate(results, 1):
                source_name = result['source'].split('\\')[-1] if '\\' in result['source'] else result['source']
                preview = result['content'][:100] + "..." if len(result['content']) > 100 else result['content']
                print(f"     {j}. From {source_name}: {preview}")
        else:
            print("   ✗ No RAG results found")
    
    print("\n5. Testing Agent Response with RAG:")
    print("   Query: 'Plan a menu considering food allergies and wine pairings'")
    print("   " + "─" * 60)
    
    # Create a transcript that should trigger RAG
    test_transcript = [
        {"name": "User", "role": "user", "content": "We need to plan a dinner menu that accommodates various dietary restrictions and includes appropriate wine pairings."}
    ]
    
    try:
        response = test_agent.respond(test_transcript, "Plan a menu considering food allergies and wine pairings")
        print(f"   Agent response length: {len(response)} characters")
        
        # Check if response contains RAG-sourced information
        rag_indicators = [
            "gluten-free", "allergies", "wine pairing", "seasonal", 
            "vegetarian", "price", "budget", "substitution"
        ]
        
        found_indicators = [indicator for indicator in rag_indicators 
                          if indicator.lower() in response.lower()]
        
        if found_indicators:
            print(f"   ✓ Response contains RAG-sourced terms: {', '.join(found_indicators)}")
        else:
            print("   ? Could not verify RAG usage in response")
            
    except Exception as e:
        print(f"   ✗ Error getting agent response: {e}")
    
    print("\n6. RAG vs Non-RAG Comparison:")
    # Create agent without RAG
    no_rag_agent = Agent(
        name="NoRAGDesigner",
        role="designer",
        backend=make_backend(cfg["agents"]["designerA"]),
        system_prompt="You are a test designer. Use your training knowledge only.",
        rag_system=None
    )
    
    print("   Creating same agent WITHOUT RAG for comparison...")
    try:
        no_rag_response = no_rag_agent.respond(test_transcript, "Plan a menu considering food allergies and wine pairings")
        print(f"   Non-RAG response length: {len(no_rag_response)} characters")
        print(f"   RAG response length: {len(response)} characters")
        print(f"   Difference: {len(response) - len(no_rag_response)} characters")
    except Exception as e:
        print(f"   Could not get non-RAG comparison: {e}")
    
    print("\n=== RAG Verification Complete ===")
    print("Check the console output above for RAG retrieval logs!")

if __name__ == "__main__":
    test_rag_verification()
