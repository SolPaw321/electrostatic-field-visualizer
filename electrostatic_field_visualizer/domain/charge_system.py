"""
Domain model for a system of point electric charges.

This module stores and manages source charges.
It does not compute electric potential or electric field.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator, Sequence

from electrostatic_field_visualizer.domain.charge import Charge


class ChargeSystem:
    """
    Collection of point charges.

    This class is mutable because it represents an aggregate edited by the user.
    Individual ``Charge`` objects remain immutable value objects.
    """

    def __init__(
        self,
        charges: Iterable[Charge] | None = None,
        max_charges: int | None = None,
    ) -> None:
        if max_charges is not None and max_charges < 1:
            raise ValueError("max_charges must be at least 1 or None.")

        self._max_charges = max_charges
        self._charges: list[Charge] = []

        if charges is not None:
            for charge in charges:
                self.add(charge)

    @property
    def max_charges(self) -> int | None:
        return self._max_charges

    @property
    def charges(self) -> tuple[Charge, ...]:
        """
        Return charges as an immutable tuple.
        """

        return tuple(self._charges)

    @property
    def total_charge(self) -> float:
        """
        Return algebraic sum of all charges.
        """

        return sum(charge.q for charge in self._charges)

    def __len__(self) -> int:
        return len(self._charges)

    def __iter__(self) -> Iterator[Charge]:
        return iter(self._charges)

    def __getitem__(self, index: int) -> Charge:
        return self._charges[index]

    def is_empty(self) -> bool:
        return len(self._charges) == 0

    def can_add_charge(self) -> bool:
        return self._max_charges is None or len(self._charges) < self._max_charges

    def add(self, charge: Charge) -> None:
        """
        Add a charge to the system.
        """

        self._validate_charge_type(charge)

        if not self.can_add_charge():
            raise ValueError(f"Cannot add more than {self._max_charges} charges.")

        self._charges.append(charge)

    def extend(self, charges: Iterable[Charge]) -> None:
        """
        Add many charges to the system.
        """

        for charge in charges:
            self.add(charge)

    def remove_at(self, index: int) -> Charge:
        """
        Remove and return charge at selected index.
        """

        return self._charges.pop(index)

    def replace_at(self, index: int, charge: Charge) -> None:
        """
        Replace charge at selected index.
        """

        self._validate_charge_type(charge)
        self._charges[index] = charge

    def clear(self) -> None:
        """
        Remove all charges.
        """

        self._charges.clear()

    def copy(self) -> ChargeSystem:
        """
        Return a shallow copy of the charge system.

        A shallow copy is sufficient because ``Charge`` objects are immutable.
        """

        return ChargeSystem(self._charges, max_charges=self._max_charges)

    def positions(self) -> tuple[tuple[float, float], ...]:
        """
        Return all charge positions.
        """

        return tuple(charge.position for charge in self._charges)

    def values(self) -> tuple[float, ...]:
        """
        Return all charge values.
        """

        return tuple(charge.q for charge in self._charges)

    @classmethod
    def from_sequence(
        cls,
        charges: Sequence[Charge],
        max_charges: int | None = None,
    ) -> ChargeSystem:
        return cls(charges=charges, max_charges=max_charges)

    @staticmethod
    def _validate_charge_type(charge: Charge) -> None:
        if not isinstance(charge, Charge):
            raise TypeError("charge must be an instance of Charge.")