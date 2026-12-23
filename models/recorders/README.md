# recorders

## The question

A recorder takes its snapshot when model time is about to move on. If nothing happens between two
points in time, what does it write under the times in between, and does the answer depend on where
you pause the run?

This is the recording half of discussion #4977. The model here has a level computed from
`model.time`, which is the same shape as a `ContinuousState`: the value is a function of the time
you read it at. The default heartbeat is what makes time move in steps of one; without it, time
jumps straight to whatever the run call asks for.

## What this checks

`model.py` runs the same four time units four ways, with and without the heartbeat, in one call and
in two, and prints the recorder rows each time. `test_recorders.py` asserts all four, plus the row
that stopping adds.

## What Mesa did

| heartbeat | how the run was made | rows (time, level) |
| --- | --- | --- |
| yes | `run_until(4)` | 0: 100, 1: 98, 2: 96, 3: 94 |
| yes | `run_until(2)` then `run_until(4)` | 0: 100, 1: 98, 2: 96, 3: 94 |
| no | `run_until(4)` | 0: 100, 1: 100, 2: 100, 3: 100 |
| no | `run_until(2)` then `run_until(4)` | 0: 100, 1: 100, 2: 96, 3: 96 |

With the heartbeat the two executions agree. Without it, one call writes the starting level under
every grid time the model passes, and splitting the same run in two puts the jump at t=2 instead
and produces a different table for the same four time units.

Stopping at 4 adds a row for t=4 in all four cases, and that row holds the real level at the stop
time, 92, because it comes from the `RUN_ENDED` handler rather than from an advance.

My numbers differ from the table in EwoutH's comment on #4977. His first rows are 100, 100, 100,
100 as well, but he also shows a trailing row at the horizon with 96 in it, and I cannot reproduce
that in any of the four ways here. The only way I get a row at the horizon is by stopping the
model, and it then holds the level at the stop time. I do not know what his model had at t=4, so I
am not claiming his setup matches mine.

The printed output is in [results/recorders.md](results/recorders.md).

## What the figure shows

![Recorder rows for the same four time units](figures/recorder_rows.png)

Left, a single `run_until(4)`: the blue line with the heartbeat falls as the level falls, and the
red and green lines without it stay at 100 until the end. Right, the same runs with `stop()`
afterwards: every line drops to 92 at t=4, because that row is written at the stop time.

## Run it

    pip install -r ../../requirements.txt
    python model.py
    python -m pytest -q
    python figures.py
