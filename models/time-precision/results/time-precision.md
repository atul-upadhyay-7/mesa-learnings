# time-precision: what the runs printed

Mesa at `ab5911df04884137c7ff7bd3ae9bcd125d4e529e` (main, 22 December 2026), CPython 3.12.16.

    python model.py

```
mesa: interval 0.1, count 1000
  ticks run            1000
  time of the last     99.9999999999986
anchored: interval 0.1, count 1000
  ticks run            1000
  time of the last     100.0
mesa: run_until(0.3), interval 0.1, count 3
  ticks                2 at [0.1, 0.2]
anchored: run_until(0.3), interval 0.1, count 3
  ticks                3 at [0.1, 0.2, 0.3]
mesa: run_until(1.0), interval 0.1, end 0.3
  ticks                2 at [0.1, 0.2]
anchored: run_until(1.0), interval 0.1, end 0.3
  ticks                3 at [0.1, 0.2, 0.3]
mesa: three run_for(0.1) calls, then schedule_event(at=0.3)
  model.time           0.30000000000000004
  scheduling at 0.3    Cannot schedule event in the past. Scheduled time is 0.3, but current time is 0.30000000000000004
anchored: three run_for(0.1) calls, then schedule_event(at=0.3)
  model.time           0.30000000000000004
  scheduling at 0.3    Cannot schedule event in the past. Scheduled time is 0.3, but current time is 0.30000000000000004
```

Reading it:

- At interval 0.1 the 1000th tick lands at 99.9999999999986 instead of 100.0. The drift is
  1.4e-12, so rounding the accumulated time to 12 decimal places gives 99.999999999999 and does
  not recover the grid.
- At 591 of the 1000 deadlines k/10, the tick that should have run by then had not.
- `run_until(0.3)` fires 2 of the 3 ticks, and so does `Schedule(interval=0.1, end=0.3)`.
- Three `run_for(0.1)` calls leave `model.time` at 0.30000000000000004, so an event at 0.3 is
  rejected as being in the past.

The anchored generator computes each tick as `round(first_tick + k * interval, 12)` instead of
`model.time + interval`. It fixes the first three: the 1000th tick is at 100.0, no deadline
among the 1000 loses a tick, and both 0.3 cases fire all three ticks. It does not fix the
fourth, because that one is the model clock adding the duration of each `run_for` call, not the
schedule. Fixing it needs a change in `Model._advance_time`, which is what mesa#4145 is about.
