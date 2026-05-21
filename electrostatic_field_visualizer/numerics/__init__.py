"""
Numerical package for the Electrostatic Field Visualizer.

This package contains numerical utilities:
- grid generation,
- numerical differentiation,
- regularization helpers,
- time integrators,
- high-level numerical solvers.
"""

from electrostatic_field_visualizer.numerics.differentiation import (
    curl_z_2d,
    divergence_2d,
    electric_field_from_potential,
    gradient_2d,
    laplacian_2d,
    laplacian_of_potential,
)
from electrostatic_field_visualizer.numerics.grid import (
    Grid2D,
    create_grid,
    create_grid_from_settings,
    grid_spacing,
)
from electrostatic_field_visualizer.numerics.integrators import (
    DerivativeFunction,
    EulerCromerIntegrator,
    EulerIntegrator,
    IntegrationResult,
    Integrator,
    RungeKutta4Integrator,
    get_integrator,
    integrate_particle_motion,
    step_particle,
)
from electrostatic_field_visualizer.numerics.regularization import (
    apply_mask,
    clip_array_abs,
    limit_vector_magnitude,
    mask_points_near_charges,
    normalize_vectors,
    replace_non_finite,
    softened_radius,
    softened_radius_squared,
)
from electrostatic_field_visualizer.numerics.solvers import (
    StaticFieldSolution,
    compute_electric_field_from_potential_solution,
    compute_electric_field_solution,
    compute_potential_solution,
    solve_static_field,
)

__all__ = [
    "Grid2D",
    "create_grid",
    "create_grid_from_settings",
    "grid_spacing",
    "gradient_2d",
    "electric_field_from_potential",
    "divergence_2d",
    "curl_z_2d",
    "laplacian_2d",
    "laplacian_of_potential",
    "softened_radius_squared",
    "softened_radius",
    "clip_array_abs",
    "replace_non_finite",
    "mask_points_near_charges",
    "apply_mask",
    "limit_vector_magnitude",
    "normalize_vectors",
    "Integrator",
    "DerivativeFunction",
    "EulerIntegrator",
    "EulerCromerIntegrator",
    "RungeKutta4Integrator",
    "IntegrationResult",
    "get_integrator",
    "step_particle",
    "integrate_particle_motion",
    "StaticFieldSolution",
    "compute_potential_solution",
    "compute_electric_field_solution",
    "compute_electric_field_from_potential_solution",
    "solve_static_field",
]