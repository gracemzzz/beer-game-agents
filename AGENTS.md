# Instructions for AI agents

1. **Start** by reading [HANDOFF.md](HANDOFF.md). **Finish** every session by updating its "Current state" and "Next steps", and adding a dated entry to its "Progress log": what changed, what you verified, what is unfinished. A new agent must be able to continue from HANDOFF.md alone.
2. **Keep it simple.** Plain Python and small modules. Code a person can read top to bottom. Add a dependency only when it is clearly needed. Every command a human should run goes in README.md.
3. **Money.** Never run `python run.py ... --live` without the project owner's explicit OK in the current conversation. Never raise `budget_usd` or invent prices: take them from the provider's price page and say where they came from.
4. **Keys** only in environment variables (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`). Never in files, logs, notebooks, commits or command arguments.
5. **Data integrity.**
   - Never edit or delete anything in an experiment's `runs/`.
   - Never fill in, default or fabricate an order or answer.
   - Failed attempts stay saved.
   - Once a live run of an experiment has started, do not change its prompts or config. Create a new numbered experiment folder instead.
6. **Science.**
   - Do not tune prompts toward a hypothesis direction, and do not stop or extend a study because of p-values.
   - Report null and opposite results.
   - Name both conditions and the subtraction direction (e.g. "B − A, 8 s minus 120 s") whenever you report a difference.
   - Mock-agent output is synthetic. Never present it as data.
7. **Tests.** `python -m pytest -q` must pass before you commit. Add a test when you add behaviour.
8. **Reports** contain only current definitions, methods and results. Keep revision history in HANDOFF.md, not in reports.
9. **Git.** Commit only tested work with a clear message. Never commit `.env`, keys, `runs_mock/` or `results_mock/`.
10. **Experiments and reruns.**
    - Each `experiments/NN_name/README.md` states the experiment's status and the exact commands to rerun it.
    - HANDOFF.md "Next steps" names the experiment in progress and how to rerun it.
    - Live Anthropic runs need Python ≥ 3.10: use the conda environment `beergame`. Experiments with `"runner": "claude_code_subagents"` are played by Claude Code subagents through `simulate.py`, never the API.
    - Claude Code attaches this file and CLAUDE.md to every subagent. Keep hypotheses and expected results out of both, so participant agents cannot see them.
    - Simulated participants are AI role-play. Label their results that way, never as human data.
