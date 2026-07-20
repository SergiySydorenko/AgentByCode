import json

from openai import OpenAI

import tools
from models import AgentAction
from prompts import SYSTEM_PROMPT, USER_GOAL
from state import AgentState

MODEL = "gpt-4o-mini"
MAX_ITERATIONS = 30


class AgentLoop:
    def __init__(self) -> None:
        self.client = OpenAI()
        self.state = AgentState()
        self.history: list[dict] = []

    def _decide(self) -> AgentAction:
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": USER_GOAL},
            *self.history,
            {"role": "user", "content": f"Current state:\n{json.dumps(self.state.to_dict(), indent=2)}"},
        ]
        response = self.client.beta.chat.completions.parse(
            model=MODEL,
            messages=messages,
            response_format=AgentAction,
        )
        print(f"Input:  {response.usage.prompt_tokens}")
        print(f"Output: {response.usage.completion_tokens}")
        print(f"Total:  {response.usage.total_tokens}")
        
        return response.choices[0].message.parsed

    def _execute(self, decision: AgentAction) -> str:
        if decision.action == "LIST_FILES":
            files = tools.list_files()
            self.state.files = files
            return f"files={files}"

        if decision.action == "READ_FILE":
            text = tools.read_file(decision.path)
            self.state.current_file = decision.path
            self.state.current_text = text
            return f"read {decision.path} ({len(text)} chars)"

        if decision.action == "WRITE_FILE":
            tools.write_file(decision.path, decision.content)
            if self.state.current_file:
                self.state.processed_files.append(self.state.current_file)
            self.state.current_file = None
            self.state.current_text = None
            return f"wrote {decision.path}"

        if decision.action == "FINISH":
            self.state.finished = True
            return "finished"

        raise ValueError(f"Unknown action: {decision.action}")

    def run(self) -> None:
        for _ in range(MAX_ITERATIONS):
            print("\n=== STATE ===")
            print(json.dumps(self.state.to_dict(), indent=2))

            decision = self._decide()
            print("=== DECISION ===")
            print(decision.model_dump_json(indent=2))

            result = self._execute(decision)
            print(f"=== TOOL RESULT ===\n{result}")

            self.history.append({"role": "assistant", "content": decision.model_dump_json()})
            self.history.append({"role": "user", "content": f"Tool result: {result}"})

            if self.state.finished:
                break
        else:
            print("\nStopped: reached MAX_ITERATIONS without finishing.")
