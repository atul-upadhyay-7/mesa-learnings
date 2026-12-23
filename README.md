# Mesa learnings

I keep this repo to answer questions about Mesa with runs instead of opinions. Each folder takes
one behaviour, builds the smallest model that shows it, prints what Mesa does, and keeps the output
next to the code. The tests are written so that a change in Mesa shows up as a failing test rather
than as a note that quietly went out of date.

Everything here was measured on Mesa `ab5911df04884137c7ff7bd3ae9bcd125d4e529e` (main, 22 December
2026) with CPython 3.12.16.

| folder | the question | where it came from |
| --- | --- | --- |
| [run-lifecycle](models/run-lifecycle/) | If an event calls `stop()` and then raises, is the run over? | mesa#4711, fixed by mesa#5024 |
| [time-precision](models/time-precision/) | Where does a schedule with interval 0.1 actually put its ticks, and what does that cost? | mesa#4145 |
| [recorders](models/recorders/) | With nothing advancing time, what does a recorder write, and does pausing the run change it? | discussion #4977 |
| [states](models/states/) | What happens to a threshold when the value starts at the limit, is set by hand, or its agent is removed? | mesa#5018 and mesa#5045 |

![Three batteries that start at different levels, and where their threshold fires](models/states/figures/crossings.png)

The same falling value at three starting levels with a threshold at 0. The lines that start at 100
and 50 fire where they reach the limit. The line that starts at 0 runs past it without firing,
which is one of the cases [states](models/states/) is about.

## How a folder is laid out

```
models/<name>/
├── model.py          the model and a main() that prints every measurement
├── test_*.py         the same measurements as assertions
├── results/*.md      the printed output, with the Mesa commit it came from
├── figures/*.png     drawn from the same runs by figures.py
└── README.md         the question, what it checks, what Mesa did, how to run it
```

## Running it

Each folder runs on its own:

    pip install -r requirements.txt
    cd models/recorders
    python model.py
    python -m pytest -q
    python figures.py

CI runs the tests for every folder on Ubuntu and Windows against the pinned Mesa, and on Ubuntu
against Mesa's main branch once a week. The weekly run is the one that tells me a behaviour has
changed; when it goes red, the folder whose test failed is where the answer is.

Two folders describe behaviour that is still open in Mesa: `run-lifecycle` marks its exception case
`xfail(strict=True)` because the fix is in mesa#5024 and not on main, and `states` runs the two open
heads from separate scripts rather than from the test suite.
