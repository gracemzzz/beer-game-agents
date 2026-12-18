"""Bar charts comparing the persona cohorts of the 2 x 2 design: undergraduates (02), business-school
undergraduates (05), master's students (03), business-school master's students (06) and supply-chain
professionals (04). No API calls. Run analyze.py on each experiment first; a cohort without results
is skipped with a note.

    python persona_figures.py      # -> experiments/persona_figures/

Needs matplotlib (pip install matplotlib).
"""
from pathlib import Path

from beergame.persona_figures import draw

# Display order puts each business cohort next to its mixed-major baseline. Same hue = same degree
# level; the darker, hatched bar is the business-school cohort.
EXPERIMENTS = {"Undergraduate": "experiments/02_participants_2x2",
               "Business undergrad": "experiments/05_business_undergrads_2x2",
               "Master's": "experiments/03_masters_2x2",
               "Business master's": "experiments/06_business_masters_2x2",
               "Professional": "experiments/04_professionals_2x2"}
STYLES = {"Undergraduate": ("#257de0", None), "Business undergrad": ("#184f95", "//"),
          "Master's": ("#f47230", None), "Business master's": ("#a8481a", "//"),
          "Professional": ("#00b894", None)}

if __name__ == "__main__":
    ready = {name: folder for name, folder in EXPERIMENTS.items()
             if (Path(folder) / "results" / "chains.csv").exists()}
    for name in EXPERIMENTS.keys() - ready.keys():
        print(f"Skipped {name}: no results yet (run analyze.py on {EXPERIMENTS[name]})")
    for path in draw(ready, "experiments/persona_figures", STYLES):
        print(f"Wrote {path}")
