# states

## The question

A threshold on a continuous state should call back when the value reaches the limit. Three cases
decide whether that works in practice:

1. the value starts exactly at the limit
2. the value is assigned by hand while the model is running
3. the agent is removed while a crossing is still pending

This is the crossing work in mesa#5018, checked on main and on both open heads.

## What this checks

`model.py` runs the three cases against main and prints them. `test_states.py` asserts all of them,
including that a removed agent is collected and that Mesa raises one warning per removed agent
whose pending crossing event was collected.

`crossings_5018.py` and `crossings_5045.py` run the same cases against the two open heads. They are
separate files because those branches have different APIs: on #5018 the state is a descriptor and
the rate is its own attribute, on #5045 the state is an ordinary object with `value` and `rate` and
the threshold comes from `when_below`. They are not part of the test suite, since they need a Mesa
that is not on main.

## What Mesa did

| case | main | #5018 | #5045 |
| --- | --- | --- | --- |
| starts at the limit | never fires | never fires | never fires |
| crosses later | fires at the crossing time | fires at the crossing time | fires at the crossing time |
| assigned by hand | works, crossing moves | works, crossing moves | replaces the state with a float |
| removed agent with a pending crossing | collected at once, one warning | kept alive until the crossing time | collected at once |

A value that starts exactly at the limit never fires on any of the three, because all three decide
a crossing is due only when there is still distance left to cover.

On #5045 the assignment is the problem: `battery.energy = 50.0` puts a float where the state was,
the next `when_below` raises `AttributeError`, and the threshold created earlier still fires at
t=10 off the state the agent no longer holds.

On #5018 the removal is the problem: all 50 removed agents are still alive after a collection,
because the pending event holds the agent in its arguments. They are freed once the crossing time
passes, and the callback does not run for them.

On main the agents are collected straight away, and Mesa raises one `RuntimeWarning` per agent
whose pending event was collected: "The callable '_execute_threshold' of this event was
garbage-collected before it could run, so the event did nothing."

The printed output of all three is in [results/states.md](results/states.md).

## What the figure shows

![Three batteries that start at different levels](figures/crossings.png)

The same falling value at three starting levels with the limit at 0. The line that starts at 100
fires at t=10, the one that starts at 50 fires at t=5, and the one that starts at 0 runs straight
past the limit with no callback.

## Run it

    pip install -r ../../requirements.txt
    python model.py
    python -m pytest -q
    python figures.py

For the two open heads, install that head first:

    pip install "mesa @ git+https://github.com/mesa/mesa@1583e6b98eb49f5cdde1413b3021ec04efefc35e"
    python crossings_5018.py
