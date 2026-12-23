"""Draw the recorder rows of the two stop cases. Run from this folder."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from model import clean_stop, recorded_rows, stop_then_raise

HERE = Path(__file__).parent


def draw() -> Path:
    clean = recorded_rows(clean_stop())
    interrupted = recorded_rows(stop_then_raise()[0])

    figure, axes = plt.subplots(figsize=(7, 3.2))
    for row, (label, rows, colour) in enumerate(
        [
            ("stop() at t=2", clean, "#1b6ca8"),
            ("stop() then raise at t=2", interrupted, "#b3402a"),
        ]
    ):
        times = [time for time, _ in rows]
        axes.plot(times, [row] * len(times), "o", color=colour, markersize=9)
        for time, steps in rows:
            axes.annotate(
                f"{steps}",
                (time, row),
                textcoords="offset points",
                xytext=(0, 10),
                ha="center",
                fontsize=9,
                color=colour,
            )

    axes.axvline(2.0, color="0.6", linestyle="--", linewidth=1)
    axes.text(2.05, 1.45, "stop requested", fontsize=9, color="0.35")
    axes.set_yticks([0, 1])
    axes.set_yticklabels(["stop() at t=2", "stop() then raise at t=2"])
    axes.set_xlim(-0.2, 4.0)
    axes.set_ylim(-0.6, 1.8)
    axes.set_xlabel("model time of the recorder row")
    axes.set_title("Recorder rows for the same model, ended two ways", fontsize=11)
    axes.grid(axis="x", color="0.9")
    figure.text(0.01, 0.01, "numbers above the dots are the recorded step count", fontsize=8, color="0.35")
    figure.tight_layout(rect=(0, 0.04, 1, 1))
    path = HERE / "figures" / "recorder_rows.png"
    figure.savefig(path, dpi=160)
    plt.close(figure)
    return path


if __name__ == "__main__":
    print(draw())
