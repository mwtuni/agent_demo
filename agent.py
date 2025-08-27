# agent.py
from __future__ import annotations
from dataclasses import dataclass
from typing import List, Dict, Optional
from backends import LLMBackend

Message = Dict[str, str]

@dataclass
class Agent:
    """Generic agent for Designers and Judge."""
    name: str
    role: str                  # "designer" or "judge"
    backend: LLMBackend
    system_prompt: str
    max_context: int = 12      # rolling window size
    rag_system: Optional[object] = None  # RAG system for document retrieval

    def respond(self, transcript: List[Message], header: str = "") -> str:
        msgs: List[Message] = [{"role": "system", "content": self.system_prompt}]
        
        # Add RAG context if available and this is a designer
        if self.rag_system and self.rag_system.is_available() and self.role == "designer":
            print(f"RAG: {self.name} is consulting reference documents...")
            
            # Create query from recent messages and header
            query_parts = []
            if header:
                query_parts.append(header)
            
            # Add recent messages for context
            recent_messages = transcript[-3:] if transcript else []
            for m in recent_messages:
                content = m.get("content", "")
                if content and len(content) > 20:  # Skip very short messages
                    query_parts.append(content)
            
            if query_parts:
                query = " ".join(query_parts)
                rag_context = self.rag_system.get_context(query)
                if rag_context:
                    # Add RAG context to system prompt
                    enhanced_prompt = f"{self.system_prompt}\n\n{rag_context}"
                    msgs[0]["content"] = enhanced_prompt
        
        # Feed last N messages with speaker labels so all share one channel naturally.
        for m in transcript[-self.max_context:]:
            role = m.get("role", "user")
            speaker = m.get("name", "")
            content = m.get("content", "")
            msgs.append({
                "role": role if role in ("user", "system", "assistant") else "user",
                "content": f"{speaker}: {content}".strip()
            })
        if header:
            msgs.append({"role": "user", "content": header})
        return self.backend.chat(msgs).strip()
