"""Execute candidate code, then judge it on the host."""
import json, shutil, subprocess, sys, tempfile, uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def docker_command(folder, args, name):
    return ["docker", "run", "--rm", "-i", "--name", name,
            "--network", "none", "--memory", "256m", "--cpus", "1",
            "--pids-limit", "64", "--read-only", "--cap-drop", "ALL",
            "--security-opt", "no-new-privileges", "--user", "65534:65534",
            "-v", f"{folder}:/work:ro", "-w", "/work",
            "python:3.12-slim", "python", "-I", "runner.py", *args]

def verify(workspace, task, mode="docker", timeout=30, final=False):
    """Return (passed, feedback). mode is 'docker' or 'local' (trusted code only)."""
    cases = task["cases"] + (task["holdout"] if final else [])
    name = "harness-" + uuid.uuid4().hex[:8]
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        folder.chmod(0o755)
        shutil.copy(ROOT / "checks" / "runner.py", folder / "runner.py")
        shutil.copy(Path(workspace) / task["file"], folder / "candidate.py")
        args = ["candidate.py", task["function"]]
        command = (docker_command(folder, args, name) if mode == "docker"
                   else [sys.executable, "-I", "runner.py", *args])
        inputs = json.dumps([case[0] for case in cases])
        try:
            done = subprocess.run(command, cwd=folder, input=inputs,
                                  capture_output=True, text=True, timeout=timeout)
            results = json.loads(done.stdout.strip().splitlines()[-1])
        except subprocess.TimeoutExpired:
            if mode == "docker":  # killing the client does not stop the container
                subprocess.run(["docker", "kill", name], capture_output=True)
            return False, "Timed out."
        except (IndexError, json.JSONDecodeError):
            return False, "No result from sandbox: " + done.stderr[-500:]
    if isinstance(results, dict):
        return False, results.get("crash", "Crashed.")
    if not isinstance(results, list) or len(results) != len(cases):
        return False, "Sandbox returned a malformed report."
    failures = []
    for (args, expected), got in zip(cases, results):
        if expected == "ValueError":
            ok = got == {"type": "raised", "value": "ValueError"}
        else:
            ok = got == {"type": "int", "value": expected}
        if not ok:
            failures.append(f"input={json.dumps(args)} expected={expected} got={got['value']} ({got['type']})")
    total = len(cases)
    if failures and final:  # do not leak the hidden inputs or answers
        public = verify(workspace, task, mode, timeout)
        if public[0]:
            return False, "Visible checks pass, but hidden checks fail. Solve the rules, not the examples."
        return public
    if failures:
        shown = "\n".join(failures[:4])
        return False, f"{total - len(failures)}/{total} passed.\n{shown}"
    return True, f"{total}/{total} passed."
