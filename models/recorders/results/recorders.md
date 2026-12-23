# recorders: what the runs printed

Mesa at `ab5911df04884137c7ff7bd3ae9bcd125d4e529e` (main, 22 December 2026), CPython 3.12.16.

    python model.py

```
heartbeat True   run_until(4)                      [(0.0, 100.0), (1.0, 98.0), (2.0, 96.0), (3.0, 94.0)]
heartbeat True   run_until(2) then run_until(4)    [(0.0, 100.0), (1.0, 98.0), (2.0, 96.0), (3.0, 94.0)]
heartbeat False  run_until(4)                      [(0.0, 100.0), (1.0, 100.0), (2.0, 100.0), (3.0, 100.0)]
heartbeat False  run_until(2) then run_until(4)    [(0.0, 100.0), (1.0, 100.0), (2.0, 96.0), (3.0, 96.0)]

heartbeat True   run_until(4)                      then stop()  [(0.0, 100.0), (1.0, 98.0), (2.0, 96.0), (3.0, 94.0), (4.0, 92.0)]
heartbeat True   run_until(2) then run_until(4)    then stop()  [(0.0, 100.0), (1.0, 98.0), (2.0, 96.0), (3.0, 94.0), (4.0, 92.0)]
heartbeat False  run_until(4)                      then stop()  [(0.0, 100.0), (1.0, 100.0), (2.0, 100.0), (3.0, 100.0), (4.0, 92.0)]
heartbeat False  run_until(2) then run_until(4)    then stop()  [(0.0, 100.0), (1.0, 100.0), (2.0, 96.0), (3.0, 96.0), (4.0, 92.0)]
```

Reading it:

- With the default heartbeat the recorder reads the level at every whole time unit, so one call
  and two calls give the same four rows: 100, 98, 96, 94.
- Without the heartbeat nothing runs, so when the model jumps from 0 to 4 the recorder reads the
  level where it still stands, 100, and writes it under 0, 1, 2 and 3.
- Splitting the same run in two puts the jump at t=2 instead, and the rows change to
  100, 100, 96, 96. Same model, same time span, different table.
- Stopping at 4 adds a row for t=4 in every case, and that row holds the real level at the stop
  time, 92, because it comes from the `RUN_ENDED` handler rather than from the advance.

My numbers differ from the table in EwoutH's comment on discussion #4977. His rows are
100, 100, 100, 100 as well, but he also shows a trailing row at the horizon with 96 in it, and I
cannot reproduce that row in any of the four ways here. The only way I get a row at the horizon
is by stopping the model, and it then holds the level at the stop time. I do not know what his
model had at t=4, so I am not going to claim his setup was the same as mine.
