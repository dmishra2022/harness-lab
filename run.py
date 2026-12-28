import argparse, shutil, tempfile
from pathlib import Path
from harness.loop import run_agent
from harness.models import AnthropicModel, ScriptedModel
from harness.state import Checkpoint
from harness.tools import Toolbox
from tasks.tasks import TASKS

ROOT = Path(__file__).resolve().parent

def fresh_workspace(folder):
    """The agent gets a copy. It never sees checks/, tasks/ or harness/."""
    for name in ("shop", "docs"):
        shutil.copytree(ROOT / name, Path(folder) / name, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy(ROOT / "AGENTS.md", folder)
    return folder

def common_args():
    p = argparse.ArgumentParser()
    p.add_argument("--task", default="checkout", choices=TASKS)
    p.add_argument("--model", default="scripted", help="'scripted' or an Anthropic model id")
    p.add_argument("--sandbox", default="docker", choices=["docker", "local"])
    p.add_argument("--unsafe-local", action="store_true",
                   help="allow model-written code to run directly on your machine")
    return p

def check(args):
    if args.sandbox == "docker" and not shutil.which("docker"):
        raise SystemExit("Docker not found. For the offline demo add: --sandbox local")
    if args.sandbox == "local" and args.model != "scripted" and not args.unsafe_local:
        raise SystemExit("Refusing to run real model output outside Docker (see --unsafe-local).")

def make_model(args):
    return ScriptedModel(args.task) if args.model == "scripted" else AnthropicModel(args.model)

if __name__ == "__main__":
    parser = common_args()
    parser.add_argument("--checkpoint", help="file used to save and resume progress")
    parser.add_argument("--max-steps", type=int, default=12)
    parser.add_argument("--workspace", help="reuse a folder (needed to resume)")
    args = parser.parse_args()
    check(args)
    work = Path(args.workspace or tempfile.mkdtemp(prefix="agent-"))
    if not (work / "AGENTS.md").exists():
        work.mkdir(parents=True, exist_ok=True)
        fresh_workspace(work)
    task = TASKS[args.task]
    ok, steps = run_agent(make_model(args), Toolbox(work, task, args.sandbox), task,
                          Checkpoint(args.checkpoint) if args.checkpoint else None, args.max_steps)
    print(f"{'PASS' if ok else 'FAIL'} after {steps} steps. Workspace: {work}")
