"""A model that stops and then raises, and what that leaves behind.

This is the reproduction from mesa issue #4711. An event calls stop() and then
raises, so the exception leaves the run while a stop is still in flight. The
question is what state the model, its RUN_ENDED signal and its recorder are in
afterwards.
"""

from __future__ import annotations

from mesa import Model
from mesa.experimental.data_collection import DataRecorder, RecordingPolicy
from mesa.experimental.mesa_signals import ModelSignals


class Stepper(Model):
    """Counts steps, records them once per time unit, and can stop then fail.

    The recorder listens for RUN_ENDED to write the row for the time the run
    ended, so its rows show whether a stop actually landed.
    """

    def __init__(self, rng: int = 42) -> None:
        super().__init__(rng=rng)
        self.steps = 0
        self.ended_at: list[float] = []
        self.observe("model", ModelSignals.RUN_ENDED, self._on_run_ended)
        self.recorder = DataRecorder(self)
        self.data_registry.track_model(self, "run", "steps").record(
            self.recorder, policy=RecordingPolicy()
        )

    def _on_run_ended(self, signal) -> None:
        self.ended_at.append(self.time)

    def step(self) -> None:
        self.steps += 1

    def stop_then_raise(self) -> None:
        self.stop()
        raise RuntimeError("the event stopped the model and then raised")


def recorded_rows(model: Stepper) -> list[tuple[float, int]]:
    """The recorder rows as (time, steps) pairs."""
    table = model.recorder.get_table_dataframe("run")
    return [(row["time"], row["steps"]) for row in table.to_dict("records")]


def clean_stop() -> Stepper:
    """An event calls stop() at t=2 and the run ends there."""
    model = Stepper()
    model.schedule_event(model.stop, at=2.0)
    model.run_until(4)
    return model


def stop_then_raise() -> tuple[Stepper, str]:
    """An event calls stop() at t=2 and then raises, and the caller catches it."""
    model = Stepper()
    model.schedule_event(model.stop_then_raise, at=2.0)
    message = ""
    try:
        model.run_until(4)
    except RuntimeError as error:
        message = str(error)
    return model, message


def main() -> None:
    clean = clean_stop()
    print("stop() at t=2, run_until(4)")
    print("  model.stopped        ", clean.stopped)
    print("  RUN_ENDED at         ", clean.ended_at)
    print("  recorder rows        ", recorded_rows(clean))

    model, message = stop_then_raise()
    print("stop() then raise at t=2, run_until(4)")
    print("  exception            ", message)
    print("  model.stopped        ", model.stopped)
    print("  RUN_ENDED at         ", model.ended_at)
    print("  recorder rows        ", recorded_rows(model))

    model.stop()
    model.stop()
    print("stop() twice more on the same model")
    print("  model.stopped        ", model.stopped)
    print("  RUN_ENDED at         ", model.ended_at)
    print("  recorder rows        ", recorded_rows(model))


if __name__ == "__main__":
    main()
