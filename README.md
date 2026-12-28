# harness-lab

A small, readable agent harness in plain Python (3.10+, no packages needed to run it).
Inspired by https://www.youtube.com/watch?v=SOfSwa44Bgk

## Try it offline (scripted model, no API key)
    python3 run.py --sandbox local
    python3 -m unittest discover -s tests
    python3 parallel_demo.py          # needs git
    python3 sqllab/benchmark.py       # about a minute

The scripted model replays fixed replies. It shows that the harness works, NOT how good a model is.

## Use a real model (needs Docker and an API key; costs money)
    export ANTHROPIC_API_KEY=...
    docker pull python:3.12-slim
    python3 run.py --model <model-id>
    python3 experiment.py --model <model-id> --trials 10
    python3 experiment.py --model <model-id> --task shipping --trials 10

The Docker sandbox and the real-model adapter have not been run yet; test them first.
`--sandbox local` runs code with your user's permissions. Use it only for the scripted demo.

## Resume after a crash
    python3 run.py --sandbox local --workspace /tmp/w --checkpoint /tmp/c.json --max-steps 3
    python3 run.py --sandbox local --workspace /tmp/w --checkpoint /tmp/c.json
Delete both to start over.

## Layout
    harness/    loop, tools and permissions, sandbox and verifier, context, state, models
    shop/       the buggy code the agent fixes
    docs/       rules the agent reads, plus architecture.md
    tasks/      visible and hidden test cases (never copied into the workspace)
    checks/     the runner that executes candidate code
    sqllab/     speed plus correctness check for a slow report
    media/      thumbnails, diagrams, and the script that draws them

## Limits
Two tiny tasks; Docker is not perfect isolation; compaction is a crude line summary;
the payment gateway is a stand-in; verification is only as good as the cases.
