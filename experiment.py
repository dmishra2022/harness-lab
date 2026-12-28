"""One shot vs. independent retries vs. a feedback loop, with the same attempt budget.
With --model scripted this only smoke-tests the code. Use a real model for real results."""
import tempfile, time
from harness.loop import parse
from harness.sandbox import verify
from harness.tools import Toolbox
from harness.loop import run_agent
from run import common_args, check, fresh_workspace, make_model
from tasks.tasks import TASKS

ASK = "Reply with only the full new Python source of the file. No markdown."

def attempt_once(model, task, work, sandbox):
    box = Toolbox(work, task, sandbox)
    prompt = (f"{task['goal']}\n\n{box.read_file('docs/pricing-rules.md')}\n\n"
              f"{box.read_file(task['file'])}\n\n{ASK}")
    if hasattr(model, "actions"):  # scripted: take its first write
        code = next(a["args"]["content"] for a in model.actions if a["tool"] == "write_file")
    else:
        code = model.complete("You fix code.", [{"role": "user", "content": prompt}])
        code = code.strip().removeprefix("```python").removeprefix("```").removesuffix("```")
    box.write_file(task["file"], code)
    return verify(work, task, sandbox)[0], work

def trial(strategy, args, budget):
    task, model, start = TASKS[args.task], make_model(args), time.time()
    if strategy == "feedback loop":
        work = fresh_workspace(tempfile.mkdtemp())
        # about 3 write+check rounds, plus reading and finishing
        passed, _ = run_agent(model, Toolbox(work, task, args.sandbox), task,
                              max_steps=2 * budget + 2, log=lambda *_: None)
    else:
        tries = 1 if strategy == "one shot" else budget
        for _ in range(tries):  # pick a winner with visible checks, as a real pipeline would
            visible, work = attempt_once(model, task, fresh_workspace(tempfile.mkdtemp()), args.sandbox)
            if visible:
                break
        passed = verify(work, task, args.sandbox, final=True)[0]
    return passed, time.time() - start, model.tokens

if __name__ == "__main__":
    parser = common_args()
    parser.add_argument("--trials", type=int, default=5)
    parser.add_argument("--budget", type=int, default=3)
    args = parser.parse_args()
    check(args)
    print(f"{'strategy':22}{'passed':>8}{'avg sec':>10}{'avg tokens':>12}")
    for strategy in ("one shot", "independent retries", "feedback loop"):
        rows = [trial(strategy, args, args.budget) for _ in range(args.trials)]
        print(f"{strategy:22}{sum(r[0] for r in rows):>5}/{len(rows)}"
              f"{sum(r[1] for r in rows) / len(rows):>10.2f}{sum(r[2] for r in rows) // len(rows):>12}")
