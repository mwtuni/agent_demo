# agent.py
from __future__ import annotations
from dataclasses import dataclass
from typing import List, Dict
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

    def respond(self, transcript: List[Message], header: str = "") -> str:
        msgs: List[Message] = [{"role": "system", "content": self.system_prompt}]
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
