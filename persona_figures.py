"""Bar charts comparing the persona cohorts of the 2 x 2 design: undergraduates (02), master's students (03)
and supply-chain professionals (04). No API calls. Run analyze.py on each experiment first.

    python persona_figures.py      # -> experiments/persona_figures/

Needs matplotlib (pip install matplotlib).
"""
from beergame.persona_figures import draw

EXPERIMENTS = {"Undergraduate": "experiments/02_participants_2x2",
               "Master's": "experiments/03_masters_2x2",
               "Professional": "experiments/04_professionals_2x2"}

if __name__ == "__main__":
    for path in draw(EXPERIMENTS, "experiments/persona_figures"):
        print(f"Wrote {path}")
