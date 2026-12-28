"""Checkpoints (resume after a crash) and idempotency (never repeat a side effect)."""
import json, os, sqlite3
from pathlib import Path

class Checkpoint:
    def __init__(self, path):
        self.path = Path(path)

    def load(self):
        return json.loads(self.path.read_text()) if self.path.exists() else None

    def save(self, data):
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, indent=2))
        os.replace(tmp, self.path)  # atomic: old file or new file, never half

class PaymentGateway:
    """Stand-in for a payment provider that accepts idempotency keys.
    The key and the charge are stored in ONE transaction, on the provider side."""
    def __init__(self, path=":memory:"):
        self.db = sqlite3.connect(path)
        self.db.execute("CREATE TABLE IF NOT EXISTS charges(key TEXT PRIMARY KEY, cents INT)")

    def charge(self, key, cents):
        with self.db:
            self.db.execute("INSERT OR IGNORE INTO charges VALUES (?, ?)", (key, cents))
        stored = self.db.execute("SELECT cents FROM charges WHERE key=?", (key,)).fetchone()[0]
        if stored != cents:
            raise ValueError("same key, different amount")
        return stored

    def total(self):
        return self.db.execute("SELECT COALESCE(SUM(cents),0) FROM charges").fetchone()[0]
