"""Where a recurring schedule puts its next tick, and where the model's own time lands.

Four measurements from mesa issue #4145, each run twice: once with Mesa's
EventGenerator as it is on main, and once with a generator that computes the
next tick from the first tick instead of adding the interval to the current
time. The point is to see which of the four the change fixes and which it
leaves alone.
"""

from __future__ import annotations

from mesa import Model
from mesa.time import EventGenerator, EventGeneratorState, Priority, Schedule


class Ticker(Model):
    """A model with no heartbeat, so the only events are the ones a test schedules."""

    def __init__(self, rng: int = 42) -> None:
        super().__init__(rng=rng)
        self.ticks: list[float] = []
        # The default heartbeat would tick at every whole time unit and hide
        # what the schedule under test does, so remove it.
        self._default_schedule.cancel()

    def tick(self) -> None:
        self.ticks.append(self.time)


class AnchoredGenerator(EventGenerator):
    """An EventGenerator whose ticks stay on the grid of its first tick.

    Mesa's generator schedules the next tick at model.time + interval, so the
    rounding error of every tick is carried into the next one. This one keeps
    the first tick and computes each later tick as round(first + k * interval, 12).
    """

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self._first_tick: float | None = None

    def _schedule_following(self) -> bool:
        if self.schedule.end is not None and self.model.time >= self.schedule.end:
            self._end(EventGeneratorState.FINISHED)
            return False

        interval = self._get_interval()
        if self._first_tick is None:
            self._first_tick = (
                self.schedule.start
                if self.schedule.start is not None
                else self.model.time + interval
            )
            next_time = self._first_tick
        else:
            next_time = round(self._first_tick + self._execution_count * interval, 12)

        if (
            self._state is not EventGeneratorState.ACTIVE
            or self._current_event is not None
        ):
            return False
        if self.schedule.start is not None:
            next_time = max(next_time, self.schedule.start)
        if self.schedule.end is not None and next_time > self.schedule.end:
            self._end(EventGeneratorState.FINISHED)
            return False
        self._schedule_next(next_time)
        return True


GENERATORS = {"mesa": EventGenerator, "anchored": AnchoredGenerator}


def start(model: Ticker, generator, **schedule_kwargs):
    """Start a recurring tick with the given generator and schedule."""
    return generator(
        model, model.tick, Schedule(**schedule_kwargs), priority=Priority.HIGH
    )._start()


def tick_times(generator, count: int = 1000) -> list[float]:
    """Every tick time of a run of ``count`` ticks at interval 0.1."""
    model = Ticker()
    start(model, generator, interval=0.1, count=count)
    model.run_until(10 * count)
    return model.ticks


def thousandth_tick(generator) -> tuple[int, float]:
    """Tick every 0.1 for 1000 ticks and return how many ran and the time of the last."""
    model = Ticker()
    start(model, generator, interval=0.1, count=1000)
    model.run_until(1000)
    return len(model.ticks), model.ticks[-1]


def ticks_by(model_time: float, generator, **schedule_kwargs) -> list[float]:
    """The tick times recorded when the model runs to the given time."""
    model = Ticker()
    start(model, generator, **schedule_kwargs)
    model.run_until(model_time)
    return model.ticks


def three_pauses(generator) -> tuple[float, str]:
    """Three run_for(0.1) calls, then try to schedule an event at 0.3.

    Returns the model time and the error text, or "scheduled" if it was accepted.
    """
    model = Ticker()
    start(model, generator, interval=0.1)
    for _ in range(3):
        model.run_for(0.1)
    try:
        model.schedule_event(model.tick, at=0.3)
    except ValueError as error:
        return model.time, str(error)
    return model.time, "scheduled"


def main() -> None:
    for name, generator in GENERATORS.items():
        count, last = thousandth_tick(generator)
        print(f"{name}: interval 0.1, count 1000")
        print(f"  ticks run            {count}")
        print(f"  time of the last     {last!r}")

    for name, generator in GENERATORS.items():
        ticks = ticks_by(0.3, generator, interval=0.1, count=3)
        print(f"{name}: run_until(0.3), interval 0.1, count 3")
        print(f"  ticks                {len(ticks)} at {ticks}")

    for name, generator in GENERATORS.items():
        ticks = ticks_by(1.0, generator, interval=0.1, end=0.3)
        print(f"{name}: run_until(1.0), interval 0.1, end 0.3")
        print(f"  ticks                {len(ticks)} at {ticks}")

    for name, generator in GENERATORS.items():
        time, outcome = three_pauses(generator)
        print(f"{name}: three run_for(0.1) calls, then schedule_event(at=0.3)")
        print(f"  model.time           {time!r}")
        print(f"  scheduling at 0.3    {outcome}")


if __name__ == "__main__":
    main()
