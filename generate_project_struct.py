from pathlib import Path


ROOT = Path(".")

DIRECTORIES = [
    "docs",

    "src/electrostatic_field_visualizer",

    "src/electrostatic_field_visualizer/config",
    "src/electrostatic_field_visualizer/domain",
    "src/electrostatic_field_visualizer/physics",
    "src/electrostatic_field_visualizer/numerics",
    "src/electrostatic_field_visualizer/visualization",

    "src/electrostatic_field_visualizer/gui",
    "src/electrostatic_field_visualizer/gui/controllers",
    "src/electrostatic_field_visualizer/gui/widgets",
    "src/electrostatic_field_visualizer/gui/dialogs",

    "src/electrostatic_field_visualizer/services",
    "src/electrostatic_field_visualizer/io",
    "src/electrostatic_field_visualizer/utils",

    "src/electrostatic_field_visualizer/resources",
    "src/electrostatic_field_visualizer/resources/icons",
    "src/electrostatic_field_visualizer/resources/themes",

    "tests",
    "examples",
    "scripts",
]


FILES = [
    "README.md",
    "pyproject.toml",
    ".gitignore",
    "LICENSE",

    "src/electrostatic_field_visualizer/__init__.py",
    "src/electrostatic_field_visualizer/app.py",
    "src/electrostatic_field_visualizer/main.py",

    "src/electrostatic_field_visualizer/config/__init__.py",
    "src/electrostatic_field_visualizer/config/constants.py",
    "src/electrostatic_field_visualizer/config/settings.py",
    "src/electrostatic_field_visualizer/config/units.py",

    "src/electrostatic_field_visualizer/domain/__init__.py",
    "src/electrostatic_field_visualizer/domain/charge.py",
    "src/electrostatic_field_visualizer/domain/charge_system.py",
    "src/electrostatic_field_visualizer/domain/test_particle.py",
    "src/electrostatic_field_visualizer/domain/field.py",
    "src/electrostatic_field_visualizer/domain/potential.py",
    "src/electrostatic_field_visualizer/domain/simulation_state.py",

    "src/electrostatic_field_visualizer/physics/__init__.py",
    "src/electrostatic_field_visualizer/physics/electrostatics.py",
    "src/electrostatic_field_visualizer/physics/force.py",
    "src/electrostatic_field_visualizer/physics/energy.py",
    "src/electrostatic_field_visualizer/physics/equations.py",

    "src/electrostatic_field_visualizer/numerics/__init__.py",
    "src/electrostatic_field_visualizer/numerics/grid.py",
    "src/electrostatic_field_visualizer/numerics/differentiation.py",
    "src/electrostatic_field_visualizer/numerics/integrators.py",
    "src/electrostatic_field_visualizer/numerics/regularization.py",
    "src/electrostatic_field_visualizer/numerics/solvers.py",

    "src/electrostatic_field_visualizer/visualization/__init__.py",
    "src/electrostatic_field_visualizer/visualization/plot_config.py",
    "src/electrostatic_field_visualizer/visualization/field_plotter.py",
    "src/electrostatic_field_visualizer/visualization/potential_plotter.py",
    "src/electrostatic_field_visualizer/visualization/vector_plotter.py",
    "src/electrostatic_field_visualizer/visualization/trajectory_plotter.py",
    "src/electrostatic_field_visualizer/visualization/styles.py",

    "src/electrostatic_field_visualizer/gui/__init__.py",
    "src/electrostatic_field_visualizer/gui/main_window.py",
    "src/electrostatic_field_visualizer/gui/simulation_window.py",

    "src/electrostatic_field_visualizer/gui/controllers/__init__.py",
    "src/electrostatic_field_visualizer/gui/controllers/main_controller.py",
    "src/electrostatic_field_visualizer/gui/controllers/charge_controller.py",
    "src/electrostatic_field_visualizer/gui/controllers/simulation_controller.py",

    "src/electrostatic_field_visualizer/gui/widgets/__init__.py",
    "src/electrostatic_field_visualizer/gui/widgets/charge_panel.py",
    "src/electrostatic_field_visualizer/gui/widgets/field_options_panel.py",
    "src/electrostatic_field_visualizer/gui/widgets/simulation_panel.py",
    "src/electrostatic_field_visualizer/gui/widgets/plot_canvas.py",

    "src/electrostatic_field_visualizer/gui/dialogs/__init__.py",
    "src/electrostatic_field_visualizer/gui/dialogs/error_dialog.py",
    "src/electrostatic_field_visualizer/gui/dialogs/export_dialog.py",

    "src/electrostatic_field_visualizer/services/__init__.py",
    "src/electrostatic_field_visualizer/services/field_service.py",
    "src/electrostatic_field_visualizer/services/potential_service.py",
    "src/electrostatic_field_visualizer/services/simulation_service.py",
    "src/electrostatic_field_visualizer/services/export_service.py",

    "src/electrostatic_field_visualizer/io/__init__.py",
    "src/electrostatic_field_visualizer/io/project_loader.py",
    "src/electrostatic_field_visualizer/io/project_saver.py",
    "src/electrostatic_field_visualizer/io/exporters.py",
    "src/electrostatic_field_visualizer/io/serializers.py",

    "src/electrostatic_field_visualizer/utils/__init__.py",
    "src/electrostatic_field_visualizer/utils/validation.py",
    "src/electrostatic_field_visualizer/utils/exceptions.py",
    "src/electrostatic_field_visualizer/utils/math_utils.py",
    "src/electrostatic_field_visualizer/utils/logging_config.py",

    "tests/__init__.py",
    "tests/test_charge.py",
    "tests/test_charge_system.py",
    "tests/test_potential.py",
    "tests/test_field.py",
    "tests/test_integrators.py",
    "tests/test_units.py",

    "examples/two_charges.py",
    "examples/dipole.py",
    "examples/quadrupole.py",
    "examples/test_particle_motion.py",

    "scripts/run_app.py",
    "scripts/generate_demo_data.py",
]


def create_project_structure(root: Path) -> None:
    for directory in DIRECTORIES:
        path = root / directory
        path.mkdir(parents=True, exist_ok=True)

    for file in FILES:
        path = root / file
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("", encoding="utf-8")

    print(f"Utworzono strukturę projektu w katalogu: {root.resolve()}")


if __name__ == "__main__":
    create_project_structure(ROOT)