# backends.py
from __future__ import annotations
import os, requests, json
from dataclasses import dataclass
from typing import List, Dict

@dataclass
class LLMBackend:
    """Minimal backend adapter supporting OpenAI or Ollama interchangeably."""
    kind: str           # "openai" or "ollama"
    model: str
    temperature: float = 0.7
    timeout: int = 120

    def chat(self, messages: List[Dict[str, str]]) -> str:
        if self.kind == "openai":
            return self._chat_openai(messages)
        if self.kind == "ollama":
            return self._chat_ollama(messages)
        raise ValueError(f"Unsupported backend kind: {self.kind}")

    def _chat_openai(self, messages: List[Dict[str, str]]) -> str:
        from openai import OpenAI
        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        resp = client.chat.completions.create(
            model=self.model, temperature=self.temperature, messages=messages
        )
        return (resp.choices[0].message.content or "").strip()

    def _chat_ollama(self, messages: List[Dict[str, str]]) -> str:
        payload = {
            "model": self.model, 
            "messages": messages, 
            "options": {"temperature": self.temperature},
            "stream": False  # Disable streaming to get single JSON response
        }
        r = requests.post("http://localhost:11434/api/chat", json=payload, timeout=self.timeout)
        r.raise_for_status()
        
        # Handle potential streaming response or malformed JSON
        response_text = r.text.strip()
        try:
            data = r.json()
        except Exception:
            # If JSON parsing fails, try to parse line by line (streaming format)
            lines = response_text.split('\n')
            content_parts = []
            for line in lines:
                line = line.strip()
                if line:
                    try:
                        line_data = json.loads(line)
                        if "message" in line_data and "content" in line_data["message"]:
                            content_parts.append(line_data["message"]["content"] or "")
                    except json.JSONDecodeError:
                        continue
            return "".join(content_parts).strip()
        
        if "message" in data and "content" in data["message"]:
            return (data["message"]["content"] or "").strip()
        if "messages" in data and isinstance(data["messages"], list):
            return "".join(ch.get("content", "") for ch in data["messages"]).strip()
        return ""
