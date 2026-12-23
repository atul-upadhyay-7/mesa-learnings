"""Draw three batteries that start at different levels. Run from this folder."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from model import trajectory

HERE = Path(__file__).parent


def draw() -> Path:
    figure, axes = plt.subplots(figsize=(7.2, 4))
    for start, colour in ((100.0, "#1b6ca8"), (50.0, "#2f7d4f"), (0.0, "#b3402a")):
        points, fired = trajectory(energy=start)
        times = [time for time, _ in points]
        levels = [level for _, level in points]
        axes.plot(times, levels, color=colour, linewidth=1.5, label=f"starts at {start:.0f}")
        for time in fired:
            axes.plot([time], [0.0], "o", color=colour, markersize=8, markeredgecolor="white")
            axes.annotate(
                f"on_empty at t={time:g}",
                (time, 0.0),
                textcoords="offset points",
                xytext=(6, 10),
                fontsize=8,
                color=colour,
            )
    axes.axhline(0.0, color="0.4", linestyle="--", linewidth=1)
    axes.text(0.2, 1.5, "limit 0.0", fontsize=9, color="0.35")
    axes.set_xlabel("model time")
    axes.set_ylabel("energy level")
    axes.set_title("A threshold at 0.0 on a value falling 10 per unit", fontsize=11)
    axes.grid(color="0.92")
    axes.legend(fontsize=8, frameon=False, loc="upper right")
    figure.text(
        0.01,
        0.01,
        "filled dots mark where on_empty ran; the line that starts at 0.0 has none",
        fontsize=8,
        color="0.35",
    )
    figure.tight_layout(rect=(0, 0.04, 1, 1))
    path = HERE / "figures" / "crossings.png"
    figure.savefig(path, dpi=160)
    plt.close(figure)
    return path


if __name__ == "__main__":
    print(draw())
