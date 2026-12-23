# run-lifecycle: what the runs printed

Mesa at `ab5911df04884137c7ff7bd3ae9bcd125d4e529e` (main, 22 December 2026), CPython 3.12.16.

    python model.py

```
stop() at t=2, run_until(4)
  model.stopped         True
  RUN_ENDED at          [2.0]
  recorder rows         [(0.0, 0), (1.0, 1), (2.0, 2)]
stop() then raise at t=2, run_until(4)
  exception             the event stopped the model and then raised
  model.stopped         False
  RUN_ENDED at          []
  recorder rows         [(0.0, 0), (1.0, 1)]
stop() twice more on the same model
  model.stopped         False
  RUN_ENDED at          []
  recorder rows         [(0.0, 0), (1.0, 1)]
```

The second block is the defect. The event calls `stop()` at t=2 and then raises, and after the
exception has been caught the model reports `stopped` False, no `RUN_ENDED` was sent, and the
recorder has no row for t=2. Two more `stop()` calls change nothing: `stop()` returns early
because the request is already recorded, and the stop only lands on the next run call, which
also sends `RUN_ENDED` at that later moment.

The same file run against the head of mesa#5024 (`9983d0c473869459d2c6ebf7e153aac57d7a9b19`,
"Send RUN_ENDED when a stop follows an error"):

```
stop() at t=2, run_until(4)
  model.stopped         True
  RUN_ENDED at          [2.0]
  recorder rows         [(0.0, 0), (1.0, 1), (2.0, 2)]
stop() then raise at t=2, run_until(4)
  exception             the event stopped the model and then raised
  model.stopped         True
  RUN_ENDED at          [2.0]
  recorder rows         [(0.0, 0), (1.0, 1), (2.0, 2)]
stop() twice more on the same model
  model.stopped         True
  RUN_ENDED at          [2.0]
  recorder rows         [(0.0, 0), (1.0, 1), (2.0, 2)]
```

Every line of the second block now matches the first: the model is stopped, `RUN_ENDED` was
sent once at t=2, the recorder kept the row for t=2, and the two later `stop()` calls are
silent.

The test file expects the fixed behaviour for that case and marks the test
`xfail(strict=True)`. On main it fails as expected; on a Mesa that has the fix it passes, and
strict xfail reports that as a failure, which is the reminder to drop the marker.
