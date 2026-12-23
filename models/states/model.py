"""A threshold on a falling value, in the three places it can go wrong.

The battery has an energy level that falls at a constant rate, and a threshold
that should call on_empty when the level reaches zero. This is the crossing work
from mesa pull request #5018: what happens when the level starts exactly at the
limit, what happens when the level is assigned directly, and what happens to an
agent whose threshold is still pending when it is removed.
"""

from __future__ import annotations

import gc
import warnings
import weakref

from mesa import Agent, Model
from mesa.experimental.mesa_signals import HasEmitters, Observable
from mesa.experimental.states import ContinuousState, Threshold


class Battery(Agent, HasEmitters):
    """An energy level that falls at the rate in ``drain`` and reports reaching zero."""

    energy = ContinuousState(fallback_value=0.0, rate=lambda agent: agent.drain)
    drain = Observable(fallback_value=0.0)
    empty = Threshold(state=energy, limit=0.0, callback="on_empty", direction="falling")

    def __init__(self, model: Model, energy: float = 100.0, drain: float = 0.0) -> None:
        super().__init__(model)
        self.energy = energy
        self.drain = drain
        self.fired: list[float] = []

    def on_empty(self) -> None:
        self.fired.append(self.model.time)


class Grid(Model):
    """A model with no heartbeat, so only the threshold events move time."""

    def __init__(self, rng: int = 42) -> None:
        super().__init__(rng=rng)
        self._default_schedule.cancel()


def starts_at_the_limit() -> list[float]:
    """A battery that starts at zero and falls: does on_empty run at all?"""
    model = Grid()
    battery = Battery(model, energy=0.0, drain=-1.0)
    model.run_until(2.0)
    return battery.fired


def crosses_from_above() -> tuple[list[float], float]:
    """A battery that starts at 100 and falls 10 per unit: when does on_empty run?"""
    model = Grid()
    battery = Battery(model, energy=100.0, drain=-10.0)
    model.run_until(12.0)
    return battery.fired, battery.energy


def assign_directly() -> tuple[float, list[float]]:
    """Set the level to 50 by hand at t=1 and see where the crossing moves to."""
    model = Grid()
    battery = Battery(model, energy=100.0, drain=-10.0)
    model.run_until(1.0)
    battery.energy = 50.0
    model.run_until(10.0)
    return battery.energy, battery.fired


def remove_with_pending_threshold(count: int = 50) -> tuple[int, int]:
    """Remove agents that still have a crossing pending, then collect.

    Returns how many of the removed agents are still alive after a collection,
    and how many RuntimeWarnings Mesa raised about their events.
    """
    model = Grid()
    references = []
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        for _ in range(count):
            battery = Battery(model, energy=100.0, drain=-1.0)
            references.append(weakref.ref(battery))
        del battery
        model.run_until(1.0)
        removed = list(model.agents)
        for agent in removed:
            agent.remove()
        del agent, removed
        gc.collect()
        alive = sum(1 for reference in references if reference() is not None)
        model.run_until(200.0)
    about_events = [
        warning for warning in caught if "garbage-collected before it could run" in str(warning.message)
    ]
    return alive, len(about_events)


def trajectory(energy: float = 100.0, drain: float = -10.0, until: float = 12.0, step: float = 0.25):
    """Sample the level of one battery as it runs, and where on_empty ran."""
    model = Grid()
    battery = Battery(model, energy=energy, drain=drain)
    points = [(model.time, battery.energy)]
    while model.time < until:
        model.run_for(step)
        points.append((model.time, battery.energy))
    return points, list(battery.fired)


def main() -> None:
    print("battery starts at 0.0, drains 1 per unit, limit 0.0")
    print("  on_empty ran at      ", starts_at_the_limit())
    fired, energy = crosses_from_above()
    print("battery starts at 100.0, drains 10 per unit, limit 0.0")
    print("  on_empty ran at      ", fired)
    print("  level after the run  ", energy)
    energy, fired = assign_directly()
    print("level set to 50.0 by hand at t=1")
    print("  on_empty ran at      ", fired)
    print("  level after the run  ", energy)
    alive, warned = remove_with_pending_threshold()
    print("50 agents removed while their crossing was pending")
    print("  still alive after gc ", alive)
    print("  warnings about them  ", warned)


if __name__ == "__main__":
    main()
