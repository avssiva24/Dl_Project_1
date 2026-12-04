"""Runs one script, saving every matplotlib figure (plt.show) as a PNG."""
import os, runpy, sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

script, outdir, prefix = sys.argv[1:4]
ROOT = Path(__file__).parent
sys.path.insert(0, str(Path(script).parent))
sys.path.insert(0, str(ROOT))
count = [0]


def save_figures(*args, **kwargs):
    for num in plt.get_fignums():
        count[0] += 1
        plt.figure(num).savefig(
            os.path.join(outdir, f"{prefix}_{count[0]:02d}.png"),
            dpi=110, bbox_inches="tight",
        )
    plt.close("all")


plt.show = save_figures
runpy.run_path(script, run_name="__main__")
save_figures()
