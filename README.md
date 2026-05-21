# Electrostatic Field Visualizer

`electrostatic-field-visualizer` is a Python application for visualizing electrostatic potential, electric field vectors and test particle motion for systems of point electric charges placed on a two-dimensional plane.

The project was originally created as a student project and is currently being refactored into a more professional, object-oriented and modular application.

---

## Main features

The application allows the user to:

- define a system of point electric charges,
- compute the electric potential field,
- compute the electric field vector field,
- draw equipotential lines,
- draw electric field vectors,
- simulate the motion of a test particle in the generated field,
- save and load project data,
- generate demo configurations,
- export computed data.

The physical model is based on classical electrostatics.

Electric potential:

```math
V(x,y)=\frac{1}{4\pi\varepsilon_0\varepsilon_r}
\sum_i \frac{Q_i}{r_i}
```

Electric field:

```math
\vec E(x,y)=
\frac{1}{4\pi\varepsilon_0\varepsilon_r}
\sum_i Q_i
\frac{\vec r-\vec r_i}{|\vec r-\vec r_i|^3}
```

Force acting on a test particle:

```math
\vec F=q\vec E
```

Equation of motion:

```math
m\frac{d^2\vec r}{dt^2}=q\vec E
```

---

## Project structure

```text
electrostatic-field-visualizer/
│
├── electrostatic_field_visualizer/
│   ├── config/
│   ├── domain/
│   ├── physics/
│   ├── numerics/
│   ├── services/
│   ├── io/
│   ├── visualization/
│   ├── gui/
│   ├── app.py
│   ├── main.py
│   └── __init__.py
│
├── tests/
├── examples/
├── scripts/
├── docs/
├── pyproject.toml
├── README.md
├── LICENSE
└── .gitignore
```

---

## Architecture

The project is organized into layers.

### `config/`

Contains physical constants, default settings and unit conversion utilities.

Examples:

- vacuum permittivity,
- Coulomb constant,
- default simulation settings,
- SI unit conversion.

### `domain/`

Contains core domain objects.

Examples:

- `Charge`,
- `ChargeSystem`,
- `TestParticle`,
- `Potential`,
- `ElectricField`,
- `SimulationState`.

The domain layer stores data and basic object behavior. It does not perform plotting or GUI operations.

### `physics/`

Contains pure physical equations.

Examples:

- electric potential,
- electric field,
- electric force,
- kinetic energy,
- potential energy,
- equations of motion.

### `numerics/`

Contains numerical tools.

Examples:

- grid generation,
- numerical differentiation,
- regularization near point charge singularities,
- numerical integrators,
- high-level solvers.

### `services/`

Contains high-level application services.

Examples:

- `PotentialService`,
- `FieldService`,
- `SimulationService`,
- `ExportService`.

This layer connects configuration, domain objects and numerical computations.

### `io/`

Contains project saving, loading and serialization utilities.

Example supported format:

- JSON project files.

### `visualization/`

Contains Matplotlib-based plotting logic.

This layer does not depend on Tkinter.

### `gui/`

Contains the Tkinter-based graphical user interface.

### `scripts/`

Contains helper scripts for development and demo usage.

Examples:

- running the app,
- generating demo project files,
- running demo files,
- cleaning temporary Python files.

### `tests/`

Contains automated tests written with `pytest`.

---

## Requirements

The project requires:

- Python `3.14` or newer,
- NumPy,
- Matplotlib,
- pytest for development and testing.

---

## Installation

Create and activate a virtual environment.

### Windows PowerShell

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Install the project in editable mode:

```powershell
python -m pip install -e .
```

For development, install also test dependencies:

```powershell
python -m pip install -e ".[dev]"
```

---

## Running the application

After installation, run:

```powershell
electrostatic-field-visualizer
```

or:

```powershell
python -m electrostatic_field_visualizer.main
```

During development, you can also run:

```powershell
python scripts/run_app.py
```

---

## Running tests

Run all tests:

```powershell
pytest
```

Expected result:

```text
92 passed
```

or more, depending on newly added tests.

---

## Generating demo data

Generate demo project files:

```powershell
python scripts/generate_demo_data.py
```

This creates files such as:

```text
examples/projects/single_positive_charge.json
examples/projects/single_negative_charge.json
examples/projects/dipole.json
examples/projects/quadrupole.json
examples/projects/test_particle_motion.json
```

---

## Running demo data

After generating demo files, run for example:

```powershell
python scripts/run_demo.py examples/projects/dipole.json
```

or:

```powershell
python scripts/run_demo.py examples/projects/quadrupole.json
```

---

## Cleaning temporary files

Dry run:

```powershell
python scripts/clean_project.py --dry-run
```

Remove temporary files:

```powershell
python scripts/clean_project.py
```

This removes files and folders such as:

```text
__pycache__/
.pytest_cache/
*.pyc
*.pyo
```

---

## Current development status

The project is currently in active refactoring.

Implemented core layers:

- configuration,
- domain model,
- physical equations,
- numerical methods,
- services,
- I/O,
- visualization,
- GUI foundation,
- automated tests,
- helper scripts.

Planned improvements:

- project opening from GUI,
- project saving from GUI,
- better GUI layout,
- more simulation controls,
- improved vector field rendering,
- better handling of singularities near point charges,
- more examples,
- documentation cleanup,
- packaging improvements.

---

## Development principles

The project follows several architectural rules:

1. GUI does not compute physics directly.
2. Physics does not depend on GUI.
3. Domain objects do not depend on Matplotlib or Tkinter.
4. Numerical solvers operate on domain objects.
5. Services provide high-level application operations.
6. Plotting is separated from Tkinter.
7. Tests protect the refactoring process.

---

## License

This project is distributed under the MIT License.
