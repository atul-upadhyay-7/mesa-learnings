# run-lifecycle

## The question

If an event calls `stop()` and then raises, is the run over?

`stop()` promises that the run ends for good: later `run_for`, `run_until` and `step` calls raise,
and `RUN_ENDED` tells every observer, recorders included, that the state it can see is the state
the run ended in. An exception leaving the same event is the awkward case, because the stop is
already recorded when the exception goes past.

## What this checks

`model.py` builds one small model that counts its steps and records them once per time unit, then
ends the run two ways at t=2: a clean `stop()`, and a `stop()` followed by a raise. For each it
prints four things:

1. `model.stopped` after the call that ended the run
2. the times `RUN_ENDED` was sent
3. the recorder's rows
4. what two more `stop()` calls do

`test_run_lifecycle.py` asserts the same four things. The exception case is marked
`xfail(strict=True)` with the reason, because it describes what the run should look like rather
than what main does today. On main it fails as expected. When Mesa lands the fix it passes, and
strict xfail turns that into a failure, which is the reminder to remove the marker.

## What Mesa did

On main (`ab5911df`) the interrupted stop is never landed. `stopped` stays False, `RUN_ENDED` is
not sent, and the recorder keeps no row for t=2, so the table ends at t=1. Two more `stop()`
calls change nothing, because the request is already recorded; the stop only lands on some later
run call, and `RUN_ENDED` is sent at that moment instead.

On the head of mesa#5024 (`9983d0c4`) the same four lines read: stopped True, `RUN_ENDED` at
`[2.0]`, rows `[(0.0, 0), (1.0, 1), (2.0, 2)]`, and the two later `stop()` calls silent.

The printed output of both runs is in [results/run-lifecycle.md](results/run-lifecycle.md).

## What the figure shows

![Recorder rows for the same model, ended two ways](figures/recorder_rows.png)

The blue line is the clean stop and has rows at 0, 1 and 2. The red line is the same model with
the exception, and its rows stop at 1, so the run has no row for the time it ended at. The
numbers above the dots are the recorded step count.

## Run it

    pip install -r ../../requirements.txt
    python model.py
    python -m pytest -q
    python figures.py

The last command redraws `figures/recorder_rows.png` from the same two runs.
