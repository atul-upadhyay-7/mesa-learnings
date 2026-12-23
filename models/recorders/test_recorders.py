"""What the recorder writes with and without a heartbeat to advance time."""

from __future__ import annotations

from model import recorded, run

AGREE = [(0.0, 100.0), (1.0, 98.0), (2.0, 96.0), (3.0, 94.0)]


def test_with_the_heartbeat_one_call_and_two_calls_agree():
    assert recorded(run(heartbeat=True)) == AGREE
    assert recorded(run(heartbeat=True, split=True)) == AGREE


def test_without_a_heartbeat_one_call_stamps_the_starting_value():
    # Nothing ran, so the recorder reads the level where the model still stands
    # and writes it under every grid time it passes.
    assert recorded(run(heartbeat=False)) == [
        (0.0, 100.0),
        (1.0, 100.0),
        (2.0, 100.0),
        (3.0, 100.0),
    ]


def test_without_a_heartbeat_splitting_the_run_changes_the_rows():
    assert recorded(run(heartbeat=False, split=True)) == [
        (0.0, 100.0),
        (1.0, 100.0),
        (2.0, 96.0),
        (3.0, 96.0),
    ]


def test_the_stop_row_holds_the_level_at_the_stop_time():
    for heartbeat in (True, False):
        for split in (False, True):
            rows = recorded(run(heartbeat=heartbeat, split=split, stop=True))
            assert rows[-1] == (4.0, 92.0)
