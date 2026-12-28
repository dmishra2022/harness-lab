"""A model is just: complete(system, messages) -> one JSON action as text."""
import json, os, urllib.request

class ScriptedModel:
    """Offline stand-in that replays fixed actions. It proves the plumbing works.
    It proves NOTHING about how good any real model is."""
    def __init__(self, task_name):
        from .scripts import SCRIPTS
        self.actions = SCRIPTS[task_name]
        self.tokens = 0

    def complete(self, system, messages):
        turn = sum(1 for m in messages if m["role"] == "assistant")
        return json.dumps(self.actions[min(turn, len(self.actions) - 1)])

class AnthropicModel:
    def __init__(self, name):
        self.name, self.key, self.tokens = name, os.environ["ANTHROPIC_API_KEY"], 0

    def complete(self, system, messages):
        merged = []  # the API wants alternating roles
        for m in messages:
            if merged and merged[-1]["role"] == m["role"]:
                merged[-1]["content"] += "\n\n" + m["content"]
            else:
                merged.append(dict(m))
        body = json.dumps({"model": self.name, "max_tokens": 2000,
                           "system": system, "messages": merged}).encode()
        request = urllib.request.Request(
            "https://api.anthropic.com/v1/messages", data=body,
            headers={"x-api-key": self.key, "anthropic-version": "2023-06-01",
                     "content-type": "application/json"})
        with urllib.request.urlopen(request, timeout=120) as response:
            data = json.load(response)
        self.tokens += data["usage"]["input_tokens"] + data["usage"]["output_tokens"]
        return "".join(b.get("text", "") for b in data["content"])
