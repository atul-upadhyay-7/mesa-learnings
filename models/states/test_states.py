"""The three crossing cases, on mesa main."""

from __future__ import annotations

from model import (
    assign_directly,
    crosses_from_above,
    remove_with_pending_threshold,
    starts_at_the_limit,
)


def test_a_value_that_starts_at_the_limit_never_fires():
    assert starts_at_the_limit() == []


def test_a_value_that_crosses_later_fires_at_the_crossing_time():
    fired, energy = crosses_from_above()
    assert fired == [10.0]
    assert energy < 0


def test_assigning_the_level_directly_moves_the_crossing():
    energy, fired = assign_directly()
    assert fired == [6.0]
    assert energy < 0


def test_a_removed_agent_is_collected_even_with_a_crossing_pending():
    alive, _ = remove_with_pending_threshold()
    assert alive == 0


def test_removing_an_agent_with_a_pending_crossing_warns_once():
    alive, warned = remove_with_pending_threshold()
    assert alive == 0
    assert warned == 50
