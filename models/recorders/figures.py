"""Draw the recorder rows of the four runs. Run from this folder."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from model import recorded, run

HERE = Path(__file__).parent

CASES = [
    ("heartbeat, one run_until(4)", dict(heartbeat=True), "#1b6ca8", "o"),
    ("no heartbeat, one run_until(4)", dict(heartbeat=False), "#b3402a", "s"),
    ("no heartbeat, run_until(2) then run_until(4)", dict(heartbeat=False, split=True), "#2f7d4f", "^"),
]


def draw() -> Path:
    figure, (left, right) = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)

    for axes, stop, title in (
        (left, False, "run_until(4)"),
        (right, True, "run_until(4), then stop()"),
    ):
        for label, kwargs, colour, marker in CASES:
            rows = recorded(run(**kwargs, stop=stop))
            times = [time for time, _ in rows]
            levels = [level for _, level in rows]
            axes.step(times, levels, where="post", color=colour, linewidth=1.4, alpha=0.9)
            axes.plot(times, levels, marker, color=colour, markersize=6, label=label)
        axes.set_title(title, fontsize=11)
        axes.set_xlabel("model time of the recorder row")
        axes.grid(color="0.92")
        axes.set_xlim(-0.2, 4.2)

    left.set_ylabel("recorded level")
    left.legend(fontsize=7.5, frameon=False, loc="lower left")
    figure.suptitle("Recorder rows for the same four time units", fontsize=12)
    figure.tight_layout(rect=(0, 0, 1, 0.94))
    path = HERE / "figures" / "recorder_rows.png"
    figure.savefig(path, dpi=160)
    plt.close(figure)
    return path


if __name__ == "__main__":
    print(draw())
