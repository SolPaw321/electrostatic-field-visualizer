"""
Physical and numerical constants used by the project.

All constants are expressed in SI units unless explicitly stated otherwise.
"""

from math import pi


# Vacuum electric permittivity:
#
#     epsilon_0 [F / m]
#
EPSILON_0: float = 8.854_187_8128e-12


# Coulomb constant:
#
#     k = 1 / (4 * pi * epsilon_0)
#
# Unit:
#
#     N * m^2 / C^2
#
COULOMB_CONSTANT: float = 1.0 / (4.0 * pi * EPSILON_0)


# Default relative electric permittivity.
#
# For vacuum:
#
#     epsilon_r = 1
#
DEFAULT_EPSILON_R: float = 1.0


# In simple electrostatic visualization we do not allow:
#
#     epsilon_r < 1
#
# because most ordinary physical media satisfy epsilon_r >= 1.
#
MIN_EPSILON_R: float = 1.0


# Small positive value used to avoid division by zero near point charges.
#
# This is not a physical radius of a charge.
# It is only a numerical regularization parameter.
#
DEFAULT_SOFTENING_LENGTH: float = 1.0e-9


# Safety limit for electric field magnitude.
#
# It protects plotting and simulation from numerical blow-ups near point charges.
#
DEFAULT_MAX_FIELD_MAGNITUDE: float = 1.0e12


# Safety limit for potential magnitude.
#
DEFAULT_MAX_POTENTIAL_MAGNITUDE: float = 1.0e12