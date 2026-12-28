"""Two workers, two git worktrees, one coordinator that merges only verified work."""
import shutil, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from harness.loop import run_agent
from harness.models import ScriptedModel
from harness.tools import Toolbox
from run import fresh_workspace
from tasks.tasks import TASKS

def git(cwd, *args):
    subprocess.run(["git", "-c", "user.name=agent", "-c", "user.email=agent@example.com", *args],
                   cwd=cwd, check=True, capture_output=True)

def worker(repo, name):
    tree = repo.parent / f"wt-{name}"
    ok, _ = run_agent(ScriptedModel(name), Toolbox(tree, TASKS[name], "local"), TASKS[name],
                      log=lambda *_: None)
    if ok:
        git(tree, "add", TASKS[name]["file"])
        git(tree, "commit", "-m", f"fix {name}")
    return name, ok

if __name__ == "__main__":
    base = Path(tempfile.mkdtemp())
    repo = base / "repo"
    repo.mkdir()
    fresh_workspace(repo)
    git(repo, "init", "-b", "main")
    git(repo, "add", ".")
    git(repo, "commit", "-m", "start")
    for name in TASKS:  # create worktrees one at a time, then work in parallel
        git(repo, "worktree", "add", "-b", name, str(base / f"wt-{name}"))
    with ThreadPoolExecutor() as pool:
        results = list(pool.map(lambda n: worker(repo, n), TASKS))
    for name, ok in results:
        if ok:
            git(repo, "merge", "--no-edit", name)
        print(f"{name}: {'merged' if ok else 'rejected'}")
    shutil.rmtree(base)
