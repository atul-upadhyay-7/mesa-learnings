# states: what the runs printed

Three Mesa revisions, CPython 3.12.16:

| what | commit |
| --- | --- |
| main | `ab5911df04884137c7ff7bd3ae9bcd125d4e529e` |
| mesa#5018 head | `1583e6b98eb49f5cdde1413b3021ec04efefc35e` |
| mesa#5045 head | `4960970cdc1bc0f5db44b5c743773e0823a2c60e` |

## main

    python model.py

```
battery starts at 0.0, drains 1 per unit, limit 0.0
  on_empty ran at       []
battery starts at 100.0, drains 10 per unit, limit 0.0
  on_empty ran at       [10.0]
  level after the run   -20.0
level set to 50.0 by hand at t=1
  on_empty ran at       [6.0]
  level after the run   -40.0
50 agents removed while their crossing was pending
  still alive after gc  0
  warnings about them   50
```

## mesa#5018 head

That branch has a different API, so it has its own file. With that head installed:

    python crossings_5018.py

```
battery starts at 0.0, drains 1 per unit
  on_empty ran at       []
battery starts at 100.0, drains 10 per unit
  on_empty ran at       [10.0]
level set to 50.0 by hand at t=1
  on_empty ran at       [6.0]
50 agents removed while their crossing was pending
  still alive after gc  50
  alive after the crossing time 0
  on_empty runs after removal  0
```

## mesa#5045 head

    python crossings_5045.py

```
battery starts at 0.0, drains 1 per unit
  on_empty ran at       []
battery starts at 100.0, drains 10 per unit
  on_empty ran at       [10.0]
level set to 50.0 by hand at t=1
  type of battery.energy float
  next when_below      AttributeError: 'float' object has no attribute 'when_below'
  on_empty ran at       [10.0]
50 agents removed while their crossing was pending
  still alive after gc  0
  thresholds still held by their state 50
```

## Reading it

- A level that starts exactly at the limit never fires on any of the three. All three decide a
  crossing is due only when there is still distance to cover, so a value already at the limit has
  nothing to cross. The third line of each block shows the level running straight past the limit
  with no callback.
- Setting the level by hand is where the branches differ. On main and on #5018 the state is a
  descriptor and the assignment is part of its job: the crossing moves to the new value. On #5045
  the state is an ordinary object, so the assignment replaces the object with a float, the next
  `when_below` raises `AttributeError`, and the threshold created earlier still fires at t=10 off
  the state the agent no longer holds.
- Removed agents: on main they are collected straight away, and Mesa raises one
  `RuntimeWarning` per agent whose pending crossing event was collected. On #5018 all 50 removed
  agents stay alive until their crossing time, because the pending event holds the agent in its
  arguments, and they are freed after that. On #5045 the agents are collected at once, and the
  thresholds stay registered in their state objects.
