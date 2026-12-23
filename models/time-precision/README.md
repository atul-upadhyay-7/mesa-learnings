# time-precision

## The question

A schedule with interval 0.1 should put ticks at 0.1, 0.2, 0.3 and so on. Where does it actually
put them, and which deadlines does that cost you a tick at?

Mesa schedules the next execution of a recurring event at `model.time + interval`, so the rounding
error of one tick is carried into the next. This folder measures what that does over a thousand
ticks and at a third of a time unit, then runs the same four measurements with a generator that
computes every tick from the first one instead.

## What this checks

`model.py` runs four measurements twice, once with Mesa's `EventGenerator` and once with
`AnchoredGenerator`, which computes each tick as `round(first_tick + k * interval, 12)`:

1. interval 0.1, count 1000: how many ticks run, and the time of the last one
2. `run_until(0.3)` with interval 0.1: how many of the three ticks run
3. `Schedule(interval=0.1, end=0.3)`: how many of the three ticks run
4. three `run_for(0.1)` calls, then `schedule_event(at=0.3)`: the model time, and whether the event
   is accepted

It also counts, for each of the 1000 deadlines `k/10`, whether the tick that should have run by
then had run.

## What Mesa did

- The 1000th tick lands at 99.9999999999986 instead of 100.0. The drift is 1.4e-12, which is
  larger than 12 decimal places, so rounding the accumulated time to 12 places gives
  99.999999999999 and does not recover the grid.
- At 591 of the 1000 deadlines `k/10`, the tick that should have run by then had not.
- `run_until(0.3)` fires 2 of the 3 ticks, and so does `Schedule(interval=0.1, end=0.3)`.
- Three `run_for(0.1)` calls leave `model.time` at 0.30000000000000004, so an event at 0.3 is
  rejected with "Cannot schedule event in the past".

Anchoring the ticks to the first one fixes the first three measurements: the 1000th tick is at
100.0, no deadline among the 1000 loses a tick, and both 0.3 cases fire all three. It does not fix
the fourth, because that one comes from the model clock adding the duration of each `run_for`
call, not from the schedule. That part needs a change in `Model._advance_time`.

The printed output of both runs is in [results/time-precision.md](results/time-precision.md).

## What the figure shows

![Deadlines that lost a tick, and ticks fired at 0.3](figures/tick_drift.png)

Left: how many of the deadlines `k/10` up to k had lost a tick by then. With Mesa's generator the
count rises to 591 and stops there; with the anchored ticks it stays at zero. Right: how many of
the three ticks run when time stops at 0.3, for the two ways of asking. Mesa fires 2, the anchored
generator fires 3.

## Run it

    pip install -r ../../requirements.txt
    python model.py
    python -m pytest -q
    python figures.py

`AnchoredGenerator` subclasses Mesa's `EventGenerator` and overrides one method, so it is a
sketch of a change rather than a proposal for one.
