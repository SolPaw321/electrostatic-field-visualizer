"""
Unit conversion utilities.

The internal unit system of the application is SI:

- electric charge: coulomb [C]
- mass: kilogram [kg]
- length: meter [m]
- time: second [s]
- velocity: meter per second [m/s]

GUI may display values using prefixes such as:

- pC, nC, uC, μC, mC
- mm, cm, km
- mg, g, kg
- ms
- mm/s, km/s
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from types import MappingProxyType


class Quantity(StrEnum):
    """
    Supported physical quantities.
    """

    CHARGE = "charge"
    MASS = "mass"
    LENGTH = "length"
    TIME = "time"
    VELOCITY = "velocity"


@dataclass(frozen=True, slots=True)
class UnitDefinition:
    """
    Definition of a unit.

    Attributes
    ----------
    symbol:
        Unit symbol visible to the user.

    quantity:
        Type of physical quantity.

    factor_to_si:
        Multiplicative factor converting a value to SI.

        Example:

            1 g = 1e-3 kg

        Therefore:

            factor_to_si = 1e-3
    """

    symbol: str
    quantity: Quantity
    factor_to_si: float


class UnitRegistry:
    """
    Registry of supported units.

    This class is intentionally independent from GUI.
    It can be safely used by widgets, services and tests.
    """

    def __init__(self, units: dict[str, UnitDefinition]) -> None:
        self._units = MappingProxyType(dict(units))

    def has_unit(self, symbol: str) -> bool:
        return symbol in self._units

    def get(self, symbol: str) -> UnitDefinition:
        try:
            return self._units[symbol]
        except KeyError as error:
            raise ValueError(f"Unsupported unit: {symbol!r}") from error

    def factor_to_si(self, symbol: str) -> float:
        return self.get(symbol).factor_to_si

    def quantity_of(self, symbol: str) -> Quantity:
        return self.get(symbol).quantity

    def to_si(self, value: float, unit_symbol: str) -> float:
        """
        Convert value from selected unit to SI.
        """

        return value * self.factor_to_si(unit_symbol)

    def from_si(self, value: float, unit_symbol: str) -> float:
        """
        Convert value from SI to selected unit.
        """

        return value / self.factor_to_si(unit_symbol)

    def convert(self, value: float, source_unit: str, target_unit: str) -> float:
        """
        Convert value between two supported units of the same quantity.
        """

        source = self.get(source_unit)
        target = self.get(target_unit)

        if source.quantity != target.quantity:
            raise ValueError(
                f"Cannot convert from {source.quantity!r} to {target.quantity!r}."
            )

        value_si = value * source.factor_to_si
        return value_si / target.factor_to_si

    def units_for(self, quantity: Quantity) -> tuple[str, ...]:
        """
        Return all unit symbols for selected quantity.
        """

        return tuple(
            symbol
            for symbol, unit in self._units.items()
            if unit.quantity == quantity
        )


def _build_default_units() -> dict[str, UnitDefinition]:
    units: dict[str, UnitDefinition] = {}

    def add(symbol: str, quantity: Quantity, factor_to_si: float) -> None:
        units[symbol] = UnitDefinition(
            symbol=symbol,
            quantity=quantity,
            factor_to_si=factor_to_si,
        )

    # Electric charge.
    add("pC", Quantity.CHARGE, 1.0e-12)
    add("nC", Quantity.CHARGE, 1.0e-9)
    add("uC", Quantity.CHARGE, 1.0e-6)
    add("μC", Quantity.CHARGE, 1.0e-6)
    add("µC", Quantity.CHARGE, 1.0e-6)
    add("mC", Quantity.CHARGE, 1.0e-3)
    add("C", Quantity.CHARGE, 1.0)
    add("kC", Quantity.CHARGE, 1.0e3)

    # Length.
    add("pm", Quantity.LENGTH, 1.0e-12)
    add("nm", Quantity.LENGTH, 1.0e-9)
    add("um", Quantity.LENGTH, 1.0e-6)
    add("μm", Quantity.LENGTH, 1.0e-6)
    add("µm", Quantity.LENGTH, 1.0e-6)
    add("mm", Quantity.LENGTH, 1.0e-3)
    add("cm", Quantity.LENGTH, 1.0e-2)
    add("m", Quantity.LENGTH, 1.0)
    add("km", Quantity.LENGTH, 1.0e3)

    # Mass.
    #
    # Internal SI unit:
    #
    #     kg
    #
    add("pg", Quantity.MASS, 1.0e-15)
    add("ng", Quantity.MASS, 1.0e-12)
    add("ug", Quantity.MASS, 1.0e-9)
    add("μg", Quantity.MASS, 1.0e-9)
    add("µg", Quantity.MASS, 1.0e-9)
    add("mg", Quantity.MASS, 1.0e-6)
    add("g", Quantity.MASS, 1.0e-3)
    add("kg", Quantity.MASS, 1.0)

    # Time.
    add("ps", Quantity.TIME, 1.0e-12)
    add("ns", Quantity.TIME, 1.0e-9)
    add("us", Quantity.TIME, 1.0e-6)
    add("μs", Quantity.TIME, 1.0e-6)
    add("µs", Quantity.TIME, 1.0e-6)
    add("ms", Quantity.TIME, 1.0e-3)
    add("s", Quantity.TIME, 1.0)

    # Velocity.
    #
    # Internal SI unit:
    #
    #     m/s
    #
    add("pm/s", Quantity.VELOCITY, 1.0e-12)
    add("nm/s", Quantity.VELOCITY, 1.0e-9)
    add("um/s", Quantity.VELOCITY, 1.0e-6)
    add("μm/s", Quantity.VELOCITY, 1.0e-6)
    add("µm/s", Quantity.VELOCITY, 1.0e-6)
    add("mm/s", Quantity.VELOCITY, 1.0e-3)
    add("cm/s", Quantity.VELOCITY, 1.0e-2)
    add("m/s", Quantity.VELOCITY, 1.0)
    add("km/s", Quantity.VELOCITY, 1.0e3)

    return units


DEFAULT_UNIT_REGISTRY = UnitRegistry(_build_default_units())