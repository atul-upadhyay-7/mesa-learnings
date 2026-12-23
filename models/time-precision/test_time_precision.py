"""Four measurements of where the schedule and the model put time, on mesa main."""

from __future__ import annotations

import pytest

from mesa.time import EventGenerator

from model import AnchoredGenerator, three_pauses, thousandth_tick, tick_times, ticks_by


def test_the_thousandth_tick_misses_its_grid():
    count, last = thousandth_tick(EventGenerator)
    assert count == 1000
    assert last == 99.9999999999986
    # The drift is 1.4e-12, which is larger than 12 decimal places, so
    # rounding the accumulated time to 12 places gives 99.999999999999.
    assert round(last, 12) == 99.999999999999


def test_run_until_a_third_fires_two_of_three_ticks():
    assert ticks_by(0.3, EventGenerator, interval=0.1, count=3) == [0.1, 0.2]


def test_a_schedule_ending_at_a_third_fires_two_of_three_ticks():
    assert ticks_by(1.0, EventGenerator, interval=0.1, end=0.3) == [0.1, 0.2]


def test_three_pauses_leave_time_past_the_third():
    time, outcome = three_pauses(EventGenerator)
    assert time == 0.30000000000000004
    assert outcome.startswith("Cannot schedule event in the past")


def test_anchoring_the_ticks_to_the_first_one_puts_the_thousandth_on_its_grid():
    count, last = thousandth_tick(AnchoredGenerator)
    assert count == 1000
    assert last == 100.0


def test_anchoring_fires_all_three_ticks_at_a_third():
    assert ticks_by(0.3, AnchoredGenerator, interval=0.1, count=3) == [0.1, 0.2, 0.3]
    assert ticks_by(1.0, AnchoredGenerator, interval=0.1, end=0.3) == [0.1, 0.2, 0.3]


def test_every_tick_of_a_thousand_lands_on_its_grid():
    times = tick_times(AnchoredGenerator, count=1000)
    assert times == [round(0.1 * (index + 1), 12) for index in range(1000)]


def test_anchoring_does_not_change_the_model_clock():
    # The schedule no longer drifts, but model.time still accumulates the
    # duration of each run_for, so scheduling at 0.3 is still rejected.
    time, outcome = three_pauses(AnchoredGenerator)
    assert time == 0.30000000000000004
    assert outcome.startswith("Cannot schedule event in the past")
