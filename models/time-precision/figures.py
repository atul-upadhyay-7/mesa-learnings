"""Draw the drift of the ticks and the ticks that a third of time loses. Run from this folder."""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mesa.time import EventGenerator

from model import AnchoredGenerator, tick_times, ticks_by

HERE = Path(__file__).parent


def draw() -> Path:
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.8))

    for generator, label, colour in [
        (EventGenerator, "mesa main", "#b3402a"),
        (AnchoredGenerator, "ticks anchored to the first", "#1b6ca8"),
    ]:
        times = tick_times(generator, count=1000)
        running = 0
        curve = []
        for k in range(1, 1001):
            if sum(1 for time in times if time <= k / 10) < k:
                running += 1
            curve.append(running)
        left.step(range(1, 1001), curve, label=label, color=colour, linewidth=1.4, where="post")

    left.set_xlabel("tick number")
    left.set_ylabel("deadlines that had lost a tick")
    left.set_title("Deadlines of k/10 that had lost a tick, up to k", fontsize=11)
    left.legend(fontsize=8, frameon=False, loc="upper left")

    cases = [
        ("run_until(0.3)", dict(interval=0.1, count=3), 0.3),
        ("Schedule(end=0.3)", dict(interval=0.1, end=0.3), 1.0),
    ]
    width = 0.36
    for offset, (generator, label, colour) in enumerate(
        [(EventGenerator, "mesa main", "#b3402a"), (AnchoredGenerator, "anchored", "#1b6ca8")]
    ):
        counts = [len(ticks_by(until, generator, **kwargs)) for _, kwargs, until in cases]
        positions = [index + offset * width for index in range(len(cases))]
        bars = right.bar(positions, counts, width, label=label, color=colour)
        right.bar_label(bars, fontsize=9)

    right.set_xticks([index + width / 2 for index in range(len(cases))])
    right.set_xticklabels([name for name, _, _ in cases], fontsize=9)
    right.set_ylim(0, 3.9)
    right.set_ylabel("ticks that ran, of 3")
    right.set_title("Ticks fired when time stops at 0.3", fontsize=11)
    right.legend(fontsize=8, frameon=False, loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.0))

    figure.suptitle("Two ways of placing a tick at interval 0.1", fontsize=12)
    figure.tight_layout(rect=(0, 0, 1, 0.94))
    path = HERE / "figures" / "tick_drift.png"
    figure.savefig(path, dpi=160)
    plt.close(figure)
    return path


if __name__ == "__main__":
    print(draw())
