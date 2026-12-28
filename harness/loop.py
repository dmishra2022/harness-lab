"""Decide, act, observe, repeat. The harness owns the limits and the definition of done."""
import json, re
from .context import compact
from .sandbox import verify

SYSTEM = """You fix code. Reply with ONE JSON object and nothing else:
{"tool": "list_files" | "read_file" | "write_file" | "run_checks" | "done", "args": {...}}
read_file takes path. write_file takes path and content. The others take no args."""

def parse(text):
    match = re.search(r"\{.*\}", text, re.S)
    action = json.loads(match.group(0)) if match else None
    if not isinstance(action, dict) or "tool" not in action:
        raise ValueError("reply was not a JSON action")
    return action["tool"], action.get("args") or {}

def run_agent(model, toolbox, task, checkpoint=None, max_steps=12, log=print):
    saved = checkpoint.load() if checkpoint else None
    if saved:
        messages, start = saved["messages"], saved["step"]
        log(f"resuming at step {start + 1}")
    else:
        agents = (toolbox.root / "AGENTS.md").read_text()
        messages = [{"role": "user", "content": f"{task['goal']}\n\n{agents}"}]
        start = 0
    for step in range(start, max_steps):
        reply = model.complete(SYSTEM, compact(messages))
        messages.append({"role": "assistant", "content": reply})
        try:
            tool, args = parse(reply)
        except ValueError as e:
            tool, result = "?", f"ERROR: {e}"
        else:
            if tool == "done":
                passed, result = verify(toolbox.root, task, toolbox.mode, final=True)
                if passed:  # the model saying "done" is a request, not a fact
                    log(f"step {step + 1}: done, verified {result}")
                    return True, step + 1
                result = "Not done yet. " + result
            else:
                result = toolbox.call(tool, args)
        log(f"step {step + 1}: {tool} -> {result.splitlines()[0][:70] if result else ''}")
        messages.append({"role": "user", "content": f"Result of {tool}:\n{result}"})
        if checkpoint:
            checkpoint.save({"step": step + 1, "messages": messages})
    return verify(toolbox.root, task, toolbox.mode, final=True)[0], max_steps
