"""The same three crossing cases against the head of mesa pull request #5018.

That branch has its own state API: the state and the threshold are descriptors on
the agent class, and the rate is a separate attribute. Install that head and run
this file from this folder:

    pip install "mesa @ git+https://github.com/mesa/mesa@1583e6b9"
    python crossings_5018.py

It is kept out of the test suite because it needs a Mesa that is not on main.
"""

from __future__ import annotations

import gc
import weakref

from mesa import Agent, Model
from mesa.experimental.states import ContinuousState, Threshold


class Battery(Agent):
    energy = ContinuousState()
    empty = Threshold(state=energy, limit=0.0, callback="on_empty", direction="falling")

    def __init__(self, model, energy=100.0, drain=0.0):
        super().__init__(model)
        self.energy = energy
        self.energy_rate = drain
        self.fired = []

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
    model.run_until(10.0)
    print("level set to 50.0 by hand at t=1")
    print("  on_empty ran at      ", battery.fired)

    model = Grid()
    references = []
    for _ in range(50):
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
    print("50 agents removed while their crossing was pending")
    print("  still alive after gc ", alive)
    model.run_until(200.0)
    gc.collect()
    alive_later = sum(1 for reference in references if reference() is not None)
    fired = sum(len(reference().fired) for reference in references if reference() is not None)
    print("  alive after the crossing time", alive_later)
    print("  on_empty runs after removal ", fired)


if __name__ == "__main__":
    main()
