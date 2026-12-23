"""What a stop leaves behind, whether or not an exception interrupts it."""

from __future__ import annotations

import pytest

from model import clean_stop, recorded_rows, stop_then_raise


def test_a_stop_ends_the_run():
    model = clean_stop()
    assert model.stopped is True


def test_run_ended_is_sent_once_at_the_time_the_run_ended():
    model = clean_stop()
    assert model.ended_at == [2.0]


def test_the_recorder_keeps_the_row_of_the_time_the_run_ended():
    model = clean_stop()
    assert recorded_rows(model) == [(0.0, 0), (1.0, 1), (2.0, 2)]


def test_a_second_stop_does_nothing():
    model = clean_stop()
    model.stop()
    model.stop()
    assert model.ended_at == [2.0]
    assert recorded_rows(model) == [(0.0, 0), (1.0, 1), (2.0, 2)]


def test_the_exception_reaches_the_caller():
    model, message = stop_then_raise()
    assert message == "the event stopped the model and then raised"
    assert model.time == 2.0


@pytest.mark.xfail(
    strict=True,
    reason=(
        "Known defect in mesa main (#4711). A stop that an exception interrupts "
        "is never landed: the model stays not stopped, RUN_ENDED is not sent, and "
        "the recorder has no row for the time the run ended. mesa#5024 fixes it, "
        "and this test then passes, which turns the xfail into a failure so the "
        "marker gets removed."
    ),
)
def test_a_stop_interrupted_by_an_exception_still_ends_the_run():
    model, _ = stop_then_raise()
    assert model.stopped is True
    assert model.ended_at == [2.0]
    assert recorded_rows(model) == [(0.0, 0), (1.0, 1), (2.0, 2)]
    model.stop()
    assert model.ended_at == [2.0]
