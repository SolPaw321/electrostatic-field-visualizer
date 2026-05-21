"""
Tests for unit conversion utilities.
"""

from __future__ import annotations

import pytest

from electrostatic_field_visualizer.config.units import (
    DEFAULT_UNIT_REGISTRY,
    Quantity,
)


def test_charge_unit_conversion_to_si() -> None:
    registry = DEFAULT_UNIT_REGISTRY

    assert registry.to_si(1.0, "C") == pytest.approx(1.0)
    assert registry.to_si(1.0, "mC") == pytest.approx(1.0e-3)
    assert registry.to_si(1.0, "uC") == pytest.approx(1.0e-6)
    assert registry.to_si(1.0, "μC") == pytest.approx(1.0e-6)
    assert registry.to_si(1.0, "nC") == pytest.approx(1.0e-9)
    assert registry.to_si(1.0, "pC") == pytest.approx(1.0e-12)


def test_length_unit_conversion_to_si() -> None:
    registry = DEFAULT_UNIT_REGISTRY

    assert registry.to_si(1.0, "km") == pytest.approx(1000.0)
    assert registry.to_si(1.0, "m") == pytest.approx(1.0)
    assert registry.to_si(1.0, "cm") == pytest.approx(1.0e-2)
    assert registry.to_si(1.0, "mm") == pytest.approx(1.0e-3)


def test_mass_unit_conversion_to_si() -> None:
    registry = DEFAULT_UNIT_REGISTRY

    assert registry.to_si(1.0, "kg") == pytest.approx(1.0)
    assert registry.to_si(1.0, "g") == pytest.approx(1.0e-3)
    assert registry.to_si(1.0, "mg") == pytest.approx(1.0e-6)


def test_velocity_unit_conversion_to_si() -> None:
    registry = DEFAULT_UNIT_REGISTRY

    assert registry.to_si(1.0, "m/s") == pytest.approx(1.0)
    assert registry.to_si(1.0, "km/s") == pytest.approx(1000.0)
    assert registry.to_si(1.0, "cm/s") == pytest.approx(1.0e-2)


def test_convert_between_units() -> None:
    registry = DEFAULT_UNIT_REGISTRY

    assert registry.convert(100.0, "cm", "m") == pytest.approx(1.0)
    assert registry.convert(1.0, "C", "nC") == pytest.approx(1.0e9)
    assert registry.convert(1000.0, "g", "kg") == pytest.approx(1.0)


def test_invalid_unit_raises_error() -> None:
    registry = DEFAULT_UNIT_REGISTRY

    with pytest.raises(ValueError):
        registry.to_si(1.0, "invalid_unit")


def test_incompatible_unit_conversion_raises_error() -> None:
    registry = DEFAULT_UNIT_REGISTRY

    with pytest.raises(ValueError):
        registry.convert(1.0, "m", "kg")


def test_units_for_quantity() -> None:
    registry = DEFAULT_UNIT_REGISTRY

    charge_units = registry.units_for(Quantity.CHARGE)
    length_units = registry.units_for(Quantity.LENGTH)

    assert "C" in charge_units
    assert "nC" in charge_units
    assert "m" in length_units
    assert "cm" in length_units