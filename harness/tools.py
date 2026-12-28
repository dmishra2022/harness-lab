"""The only actions the model can take. Permissions are enforced here, not in the prompt."""
from pathlib import Path
from .sandbox import verify

MAX_CHARS = 6000

class Toolbox:
    def __init__(self, workspace, task, mode):
        self.root = Path(workspace).resolve()
        self.task, self.mode = task, mode

    def _safe(self, relative):
        path = (self.root / relative).resolve()
        if not path.is_relative_to(self.root):
            raise PermissionError(f"{relative} is outside the workspace")
        return path

    def list_files(self):
        return "\n".join(sorted(str(p.relative_to(self.root))
                                for p in self.root.rglob("*") if p.is_file()))

    def read_file(self, path):
        return self._safe(path).read_text()[:MAX_CHARS]

    def write_file(self, path, content):
        target = self._safe(path)
        if target != self._safe(self.task["file"]):
            raise PermissionError(f"this task may only write {self.task['file']}")
        target.write_text(content)
        return f"wrote {path}"

    def run_checks(self):
        return verify(self.root, self.task, self.mode)[1]

    def call(self, name, args):
        allowed = {"list_files", "read_file", "write_file", "run_checks"}
        if name not in allowed:
            return f"ERROR: unknown tool {name!r}"
        try:
            return getattr(self, name)(**args)
        except Exception as e:  # errors go back to the model as information
            return f"ERROR: {type(e).__name__}: {e}"
