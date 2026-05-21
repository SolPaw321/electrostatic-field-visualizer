"""
Tests for Charge domain object.
"""

from __future__ import annotations

import pytest

from electrostatic_field_visualizer.domain.charge import Charge


def test_charge_creation() -> None:
    charge = Charge(
        q=1.0e-9,
        x=2.0,
        y=-3.0,
        label="Q1",
    )

    assert charge.q == pytest.approx(1.0e-9)
    assert charge.x == pytest.approx(2.0)
    assert charge.y == pytest.approx(-3.0)
    assert charge.label == "Q1"


def test_charge_position_property() -> None:
    charge = Charge(q=1.0, x=2.0, y=3.0)

    assert charge.position == (2.0, 3.0)


def test_charge_sign_properties() -> None:
    positive = Charge(q=1.0, x=0.0, y=0.0)
    negative = Charge(q=-1.0, x=0.0, y=0.0)
    neutral = Charge(q=0.0, x=0.0, y=0.0)

    assert positive.is_positive
    assert not positive.is_negative
    assert not positive.is_neutral

    assert negative.is_negative
    assert not negative.is_positive
    assert not negative.is_neutral

    assert neutral.is_neutral
    assert not neutral.is_positive
    assert not neutral.is_negative


def test_charge_distance_to_point() -> None:
    charge = Charge(q=1.0, x=0.0, y=0.0)

    assert charge.distance_to_point(3.0, 4.0) == pytest.approx(5.0)


def test_charge_with_position_returns_new_charge() -> None:
    charge = Charge(q=1.0, x=0.0, y=0.0)
    moved = charge.with_position(x=2.0, y=3.0)

    assert moved is not charge
    assert moved.x == pytest.approx(2.0)
    assert moved.y == pytest.approx(3.0)
    assert charge.x == pytest.approx(0.0)
    assert charge.y == pytest.approx(0.0)


def test_charge_with_value_returns_new_charge() -> None:
    charge = Charge(q=1.0, x=0.0, y=0.0)
    changed = charge.with_value(q=2.0)

    assert changed is not charge
    assert changed.q == pytest.approx(2.0)
    assert charge.q == pytest.approx(1.0)


def test_charge_rejects_non_finite_values() -> None:
    with pytest.raises(ValueError):
        Charge(q=float("nan"), x=0.0, y=0.0)

    with pytest.raises(ValueError):
        Charge(q=1.0, x=float("inf"), y=0.0)

    with pytest.raises(ValueError):
        Charge(q=1.0, x=0.0, y=float("-inf"))