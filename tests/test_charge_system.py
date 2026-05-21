"""
Tests for ChargeSystem domain object.
"""

from __future__ import annotations

import pytest

from electrostatic_field_visualizer.domain.charge import Charge
from electrostatic_field_visualizer.domain.charge_system import ChargeSystem


def test_empty_charge_system() -> None:
    system = ChargeSystem(max_charges=3)

    assert len(system) == 0
    assert system.is_empty()
    assert system.max_charges == 3
    assert system.total_charge == pytest.approx(0.0)


def test_add_charge(positive_charge: Charge) -> None:
    system = ChargeSystem(max_charges=3)

    system.add(positive_charge)

    assert len(system) == 1
    assert not system.is_empty()
    assert system[0] == positive_charge
    assert system.total_charge == pytest.approx(positive_charge.q)


def test_extend_charges(
    positive_charge: Charge,
    negative_charge: Charge,
) -> None:
    system = ChargeSystem(max_charges=3)

    system.extend([positive_charge, negative_charge])

    assert len(system) == 2
    assert system.total_charge == pytest.approx(0.0)


def test_max_charges_limit(
    positive_charge: Charge,
    negative_charge: Charge,
) -> None:
    system = ChargeSystem(max_charges=1)

    system.add(positive_charge)

    with pytest.raises(ValueError):
        system.add(negative_charge)


def test_remove_charge(
    positive_charge: Charge,
    negative_charge: Charge,
) -> None:
    system = ChargeSystem(
        charges=[positive_charge, negative_charge],
        max_charges=3,
    )

    removed = system.remove_at(0)

    assert removed == positive_charge
    assert len(system) == 1
    assert system[0] == negative_charge


def test_replace_charge(
    positive_charge: Charge,
    negative_charge: Charge,
) -> None:
    system = ChargeSystem(
        charges=[positive_charge],
        max_charges=3,
    )

    system.replace_at(0, negative_charge)

    assert len(system) == 1
    assert system[0] == negative_charge


def test_clear_charges(
    positive_charge: Charge,
    negative_charge: Charge,
) -> None:
    system = ChargeSystem(
        charges=[positive_charge, negative_charge],
        max_charges=3,
    )

    system.clear()

    assert len(system) == 0
    assert system.is_empty()


def test_copy_charge_system(
    positive_charge: Charge,
    negative_charge: Charge,
) -> None:
    system = ChargeSystem(
        charges=[positive_charge, negative_charge],
        max_charges=3,
    )

    copied = system.copy()

    assert copied is not system
    assert copied.charges == system.charges
    assert copied.max_charges == system.max_charges


def test_positions_and_values(
    positive_charge: Charge,
    negative_charge: Charge,
) -> None:
    system = ChargeSystem(
        charges=[positive_charge, negative_charge],
        max_charges=3,
    )

    assert system.positions() == (
        positive_charge.position,
        negative_charge.position,
    )
    assert system.values() == (
        positive_charge.q,
        negative_charge.q,
    )


def test_rejects_invalid_charge_type() -> None:
    system = ChargeSystem()

    with pytest.raises(TypeError):
        system.add(object())  # type: ignore[arg-type]


def test_rejects_invalid_max_charges() -> None:
    with pytest.raises(ValueError):
        ChargeSystem(max_charges=0)