"""Draw presentation figures (PNG) from a 2 x 2 experiment's analysis results. No API calls.

    python figures.py experiments/02_participants_2x2          # results/      -> results/figures/
    python figures.py experiments/02_participants_2x2 --mock   # results_mock/ -> results_mock/figures/

Run analyze.py first. Needs matplotlib (pip install matplotlib).
"""
import argparse
from pathlib import Path

from beergame.figures import draw


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("experiment", help="experiment folder containing results/")
    parser.add_argument("--mock", action="store_true", help="draw from results_mock/ (synthetic) instead of results/")
    args = parser.parse_args()
    results = Path(args.experiment) / ("results_mock" if args.mock else "results")
    for path in draw(results, synthetic=args.mock):
        print(f"Wrote {path}")


if __name__ == "__main__":
    main()
