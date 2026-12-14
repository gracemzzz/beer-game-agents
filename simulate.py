"""Game controller for Claude Code subagents (no API calls, no API cost). See beergame/subagents.py.

    python simulate.py experiments/02_participants_2x2 setup              # create the plan and chain folders
    python simulate.py experiments/02_participants_2x2 agents             # list agent ids by squad
    python simulate.py experiments/02_participants_2x2 status             # progress per chain
    python simulate.py experiments/02_participants_2x2 brief  AGENT       # what an agent's students know
    python simulate.py experiments/02_participants_2x2 play   AGENT [--orders "P1=4 P2=0 ..."]
    python simulate.py experiments/02_participants_2x2 quiz   AGENT [--answers "P1=B,B,D,8 ..."]
    python simulate.py experiments/02_participants_2x2 audit  TRANSCRIPTS_DIR   # check agents only ran their commands

The agents run `brief`, then `play` once per week, then `quiz`. Their commands are logged in
runs/_agents/<agent>/log.jsonl. Analyze afterwards with: python analyze.py <experiment>
"""
import argparse
import sys

from beergame import subagents
from beergame.config import load_config


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("experiment")
    parser.add_argument("command", choices=["setup", "agents", "status", "brief", "play", "quiz", "audit"])
    parser.add_argument("agent", nargs="?")
    parser.add_argument("--orders")
    parser.add_argument("--answers")
    args = parser.parse_args()
    config = load_config(args.experiment)
    if config.get("runner") != subagents.RUNNER:
        print(f"{args.experiment} does not use runner {subagents.RUNNER!r}.")
        return 2
    config["experiment_arg"] = args.experiment
    if args.command in ("brief", "play", "quiz") and not args.agent:
        print("Give the agent id, e.g.: python simulate.py <experiment> play TE-A-retailer")
        return 2
    if args.command == "setup":
        agents = subagents.setup(config)
        print(f"Set up {len(agents)} agents in {len({a['squad'] for a in agents.values()})} squads.")
    elif args.command == "agents":
        squads = {}
        for agent_id, a in subagents.plan(config).items():
            squads.setdefault(a["squad"], []).append(f"{agent_id} ({len(a['participants'])} participants)")
        for squad, members in squads.items():
            print(squad + ": " + ", ".join(members))
    elif args.command == "status":
        rows = subagents.status(config)
        for r in rows:
            print(f"{r['chain_id']:8} {r['squad']:6} {r['status']:10} {r['completed_weeks']:>3}/{r['weeks']}")
        print(f"complete: {sum(r['status'] == 'complete' for r in rows)}/{len(rows)}")
    elif args.command == "audit":
        if not args.agent:
            print("Give the transcripts folder, e.g. ~/.claude/projects/<project>/<session>/subagents")
            return 2
        result = subagents.audit(config, args.agent)
        for agent_id, e in result["agents"].items():
            print(f"{agent_id:22} transcripts {e['transcripts']}  tool calls {e['tool_calls']:3}  "
                  f"violations {len(e['violations'])}" + "".join(f"\n    {v}" for v in e["violations"]))
        print(f"agents without a transcript: {', '.join(result['agents_without_transcript']) or 'none'}")
        print(f"total violations: {result['total_violations']} (saved to runs/audit.json)")
    elif args.command == "brief":
        print(subagents.cmd_brief(config, args.agent))
    elif args.command == "play":
        print(subagents.cmd_play(config, args.agent, args.orders))
    else:
        print(subagents.cmd_quiz(config, args.agent, args.answers))
    return 0


if __name__ == "__main__":
    sys.exit(main())
