"""The same crossing cases against the head of mesa pull request #5045.

That branch makes the state an ordinary object that belongs to one agent, and the
threshold is created with ``when_below``. Install that head and run this file from
this folder:

    pip install "mesa @ git+https://github.com/mesa/mesa@4960970c"
    python crossings_5045.py

It is kept out of the test suite because it needs a Mesa that is not on main.
"""

from __future__ import annotations

import gc
import weakref

from mesa import Agent, Model
from mesa.experimental.states import ContinuousState


class Battery(Agent):
    def __init__(self, model, energy=100.0, drain=0.0):
        super().__init__(model)
        self.fired = []
        self.energy = ContinuousState(model, energy, drain)
        self.empty = self.energy.when_below(0.0, self.on_empty)

    def on_empty(self):
        self.fired.append(self.model.time)


class Grid(Model):
    def __init__(self, rng=42):
        super().__init__(rng=rng)
        self._default_schedule.cancel()


def main():
    model = Grid()
    battery = Battery(model, energy=0.0, drain=-1.0)
    model.run_until(2.0)
    print("battery starts at 0.0, drains 1 per unit")
    print("  on_empty ran at      ", battery.fired)

    model = Grid()
    battery = Battery(model, energy=100.0, drain=-10.0)
    model.run_until(12.0)
    print("battery starts at 100.0, drains 10 per unit")
    print("  on_empty ran at      ", battery.fired)

    model = Grid()
    battery = Battery(model, energy=100.0, drain=-10.0)
    model.run_until(1.0)
    battery.energy = 50.0
    print("level set to 50.0 by hand at t=1")
    print("  type of battery.energy", type(battery.energy).__name__)
    try:
        battery.energy.when_below(0.0, battery.on_empty)
    except AttributeError as error:
        print("  next when_below     ", f"AttributeError: {error}")
    model.run_until(10.0)
    print("  on_empty ran at      ", battery.fired)

    model = Grid()
    references = []
    states = []
    for _ in range(50):
        battery = Battery(model, energy=100.0, drain=-1.0)
        references.append(weakref.ref(battery))
        states.append(battery.energy)
    del battery
    model.run_until(1.0)
    removed = list(model.agents)
    for agent in removed:
        agent.remove()
    del agent, removed
    gc.collect()
    alive = sum(1 for reference in references if reference() is not None)
    print("50 agents removed while their crossing was pending")
    print("  still alive after gc ", alive)
    print("  thresholds still held by their state", sum(len(state._thresholds) for state in states))


if __name__ == "__main__":
    main()
