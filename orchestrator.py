# orchestrator.py
from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Any
from agent import Agent

Message = Dict[str, str]

@dataclass
class Orchestrator:
    """Round-robin orchestrator with Judge opener and Judge-gated stopping."""
    designers: Tuple[Agent, Agent]
    judge: Agent
    policy: Dict[str, Any]
    max_rounds: int = 6
    max_reply_hint: int = 350
    transcript: List[Message] = field(default_factory=list)

    def post(self, name: str, content: str, role: str = "user"):
        self.transcript.append({"name": name, "content": content, "role": role})

    # --- Helpers -------------------------------------------------------------

    def _rolling_decisions(self, decision_kw: str, k: int = 10) -> str:
        lines = []
        for m in self.transcript[-k:]:
            c = m.get("content", "")
            if decision_kw in c:
                try:
                    snippet = c.split(decision_kw, 1)[1][:160].strip()
                except Exception:
                    snippet = c[:160].strip()
                lines.append(f"- {m['name']}: {snippet}")
        return "Recent decisions:\n" + ("\n".join(lines) if lines else "- (none)")

    def _format_constraints(self, constraints: Dict[str, Any]) -> str:
        if not constraints:
            return "- (none)"
        out = []
        for k, v in constraints.items():
            if isinstance(v, list):
                out.append(f"- {k}:")
                for item in v:
                    out.append(f"  • {item}")
            else:
                out.append(f"- {k}: {v}")
        return "\n".join(out)

    def _judge_opener_header(self, problem: Dict[str, Any], decision_kw: str,
                             critical_dims: List[str], stop_total: int, stop_crit: int) -> str:
        title = problem.get("title", "Problem")
        desc = problem.get("description", "").strip()
        constraints = self._format_constraints(problem.get("constraints", {}))
        rubric = ", ".join(critical_dims) + ", plus Clarity and Execution Path"
        return (
            f"Please post the opening brief for the designers.\n"
            f"Title: {title}\n"
            f"Problem (natural language): {desc}\n"
            f"Constraints:\n{constraints}\n\n"
            f"Rules of engagement: Short, structured replies; one shared channel; "
            f"mark clear choices with '{decision_kw}'.\n"
            f"Evaluation rubric: Critical dimensions = {', '.join(critical_dims)}. "
            f"Stop when each critical ≥ {stop_crit} and total ≥ {stop_total}.\n"
            f"Turn order: Ask Susan to begin, then Phil."
        )

    def _agent_header(self, to_name: str, decision_kw: str) -> str:
        return (
            f"You are {to_name}. Be concise (≈{self.max_reply_hint} tokens max). "
            f"Mark clear choices with '{decision_kw}'. "
            + self._rolling_decisions(decision_kw)
        )

    def _judge_eval_header(self, decision_kw: str, critical_dims: List[str],
                           stop_total: int, stop_crit: int) -> str:
        return (
            "Evaluate progress using the rubric and decide CONTINUE or STOP. "
            f"Critical dimensions: {', '.join(critical_dims)}; "
            f"stop when each critical ≥ {stop_crit} and total ≥ {stop_total}. "
            + self._rolling_decisions(decision_kw)
        )

    # --- Run ----------------------------------------------------------------

    def run(self, problem: Dict[str, Any]) -> List[Message]:
        # Policy knobs with defaults
        decision_kw = str(self.policy.get("decision_keyword", "DECISION:"))
        critical_dims = list(self.policy.get("critical_dimensions", ["Budget", "Mass", "Safety"]))
        stop_total = int(self.policy.get("stop_threshold_total", 20))
        stop_crit = int(self.policy.get("stop_threshold_critical", 4))

        # Session banner (system)
        self.post("Orchestrator",
                  "Session start. Single shared channel. Keep replies short and structured.",
                  role="system")
        
        # Display the session start
        self._display_message("Orchestrator", "Session start. Single shared channel. Keep replies short and structured.")

        # Judge posts opener based on config problem
        print(f"\n{self.judge.name} is thinking...")
        opener = self.judge.respond(
            self.transcript,
            self._judge_opener_header(problem, decision_kw, critical_dims, stop_total, stop_crit)
        )
        self.post(self.judge.name, opener, role="assistant")
        self._display_message(self.judge.name, opener)

        # Round-robin loop
        for round_num in range(1, self.max_rounds + 1):
            print(f"\n--- Round {round_num} ---")
            
            a, b = self.designers
            
            # Designer A responds
            print(f"\n{a.name} is thinking...")
            out_a = a.respond(self.transcript, self._agent_header(a.name, decision_kw))
            self.post(a.name, out_a, role="assistant")
            self._display_message(a.name, out_a)

            # Designer B responds
            print(f"\n{b.name} is thinking...")
            out_b = b.respond(self.transcript, self._agent_header(b.name, decision_kw))
            self.post(b.name, out_b, role="assistant")
            self._display_message(b.name, out_b)

            # Judge evaluates
            print(f"\n{self.judge.name} is evaluating...")
            judge_out = self.judge.respond(
                self.transcript,
                self._judge_eval_header(decision_kw, critical_dims, stop_total, stop_crit)
            )
            self.post(self.judge.name, judge_out, role="assistant")
            self._display_message(self.judge.name, judge_out)

            if "STOP_AND_SUMMARIZE" in judge_out:
                print(f"\n{self.judge.name} has decided to conclude the session.")
                break

        # If Judge didn't stop explicitly, ask for a final concise summary
        if "STOP_AND_SUMMARIZE" not in self.transcript[-1]["content"]:
            print(f"\n{self.judge.name} is preparing final summary...")
            fin = self.judge.respond(self.transcript, "Produce final concise summary and DoD checklist.")
            self.post(self.judge.name, fin, role="assistant")
            self._display_message(self.judge.name, fin)

        return self.transcript

    def _display_message(self, speaker: str, content: str):
        """Display a message in real-time with nice formatting."""
        print(f"\n=== {speaker} ===")
        print(content)
        print()
