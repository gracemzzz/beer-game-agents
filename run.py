"""Run an experiment's chains.

    python run.py experiments/01_time_pressure_pilot              # offline mock agent (free, synthetic)
    python run.py experiments/01_time_pressure_pilot --status     # show progress, no calls
    python run.py experiments/01_time_pressure_pilot --live --chains b01_A   # one real chain first
    python run.py experiments/01_time_pressure_pilot --live       # all chains (costs money)

Rerunning the same command resumes stopped chains and skips finished ones.
"""
import argparse
import sys

from beergame.config import check_live_ready, load_config
from beergame.runner import experiment_status, run_experiment, runs_dir


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("experiment", help="experiment folder containing config.json")
    parser.add_argument("--live", action="store_true", help="call the real API (costs money); default is the mock agent")
    parser.add_argument("--chains", nargs="+", help="only these chain ids, e.g. b01_A b01_B")
    parser.add_argument("--workers", type=int, default=1, help="chains to run in parallel (default 1)")
    parser.add_argument("--restart-failed", action="store_true",
                        help="move failed chains to runs/_failed_attempts/ and start them again")
    parser.add_argument("--status", action="store_true", help="print progress only")
    args = parser.parse_args()

    config = load_config(args.experiment)
    if args.status:
        rows = experiment_status(config, args.live)
        print(f"{'chain':10} {'status':12} {'weeks':>7} {'cost $':>9}  note")
        for r in rows:
            print(f"{r['chain_id']:10} {r['status']:12} {r['completed_weeks']:>3}/{r['weeks']:<3} "
                  f"{r['cost_usd']:>9.4f}  {r['note']}")
        print(f"(folder: {runs_dir(config, args.live)})")
        return 0
    if args.live:
        try:
            check_live_ready(config)
        except ValueError as error:
            print(error)
            return 2
        print(f"LIVE run: {config['agent']['provider']} / {config['agent']['model']}, "
              f"budget cap ${config['budget_usd']:.2f}")
    else:
        print("MOCK run (offline, synthetic). Use --live for real API calls.")
    results = run_experiment(config, args.live, chain_ids=args.chains, workers=args.workers,
                             restart_failed=args.restart_failed)
    counts = {}
    for _, status in results:
        counts[status] = counts.get(status, 0) + 1
    print("Done:", ", ".join(f"{n} {s}" for s, n in sorted(counts.items())))
    return 0 if set(counts) <= {"complete"} else 1


if __name__ == "__main__":
    sys.exit(main())
