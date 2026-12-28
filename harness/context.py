"""Compaction: keep the task and recent turns, shrink the middle."""
def compact(messages, keep_last=6, limit=12000):
    if sum(len(m["content"]) for m in messages) <= limit or len(messages) <= keep_last + 1:
        return messages
    head, middle, tail = messages[0], messages[1:-keep_last], messages[-keep_last:]
    notes = [f"- {m['role']}: {m['content'].splitlines()[0][:120]}" for m in middle if m["content"]]
    summary = {"role": "user", "content": "Summary of earlier steps:\n" + "\n".join(notes[-20:])}
    return [head, summary, *tail]
