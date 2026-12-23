"""What a recorder writes when nothing advances time but time itself.

The level in this model is computed from model.time, which is the same shape as
a ContinuousState: the value is a function of the time it is read at. A recorder
takes its snapshot when time is about to move on, so with no events in between
it reads the value at the time it is standing on and stamps it under every grid
time up to the next event. This is the recording half of discussion #4977.
"""

from __future__ import annotations

from mesa import Model
from mesa.experimental.data_collection import DataRecorder, RecordingPolicy


class Ramp(Model):
    """A level that falls two units per unit of time, recorded once per time unit."""

    def __init__(self, heartbeat: bool = True, rng: int = 42) -> None:
        super().__init__(rng=rng)
        if not heartbeat:
            # Without the default step schedule nothing runs at all, so time
            # only moves when a run call moves it.
            self._default_schedule.cancel()
        self.recorder = DataRecorder(self)
        self.data_registry.track_model(self, "run", "level").record(
            self.recorder, policy=RecordingPolicy(interval=1)
        )

    @property
    def level(self) -> float:
        return 100 - 2 * self.time

    def step(self) -> None:
        """The heartbeat has to exist; it changes nothing itself."""


def recorded(model: Ramp) -> list[tuple[float, float]]:
    """The recorder rows as (time, level) pairs."""
    table = model.recorder.get_table_dataframe("run")
    return [(row["time"], row["level"]) for row in table.to_dict("records")]


def run(heartbeat: bool = True, split: bool = False, stop: bool = False) -> Ramp:
    """Run the same four time units, in one call or in two, and optionally stop."""
    model = Ramp(heartbeat=heartbeat)
    if split:
        model.run_until(2)
        model.run_until(4)
    else:
        model.run_until(4)
    if stop:
        model.stop()
    return model


def main() -> None:
    for heartbeat in (True, False):
        for split in (False, True):
            model = run(heartbeat=heartbeat, split=split)
            calls = "run_until(2) then run_until(4)" if split else "run_until(4)"
            print(f"heartbeat {heartbeat!s:5}  {calls:32}  {recorded(model)}")

    print()
    for heartbeat in (True, False):
        for split in (False, True):
            model = run(heartbeat=heartbeat, split=split, stop=True)
            calls = "run_until(2) then run_until(4)" if split else "run_until(4)"
            print(f"heartbeat {heartbeat!s:5}  {calls:32}  then stop()  {recorded(model)}")


if __name__ == "__main__":
    main()
