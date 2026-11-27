"""Build result tables from saved chains. No API calls.

    python analyze.py experiments/01_time_pressure_pilot          # live runs  -> results/
    python analyze.py experiments/01_time_pressure_pilot --mock   # mock runs  -> results_mock/
"""
import argparse

from beergame.analysis import analyze
from beergame.config import load_config


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("experiment", help="experiment folder containing config.json")
    parser.add_argument("--mock", action="store_true", help="analyze runs_mock/ instead of runs/")
    args = parser.parse_args()
    out = analyze(load_config(args.experiment), live=not args.mock)
    print(f"Wrote {out}/SUMMARY.md and CSV tables.")
    print((out / "SUMMARY.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
