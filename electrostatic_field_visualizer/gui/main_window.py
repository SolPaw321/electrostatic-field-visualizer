"""
Main Tkinter application window.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from dataclasses import replace

from electrostatic_field_visualizer.config.settings import (
    AppSettings,
    DEFAULT_APP_SETTINGS,
)
from electrostatic_field_visualizer.domain.charge import Charge
from electrostatic_field_visualizer.domain.simulation_state import SimulationState
from electrostatic_field_visualizer.domain.test_particle import TestParticle
from electrostatic_field_visualizer.gui.controllers.main_controller import (
    MainController,
)
from electrostatic_field_visualizer.gui.dialogs.error_dialog import show_error
from electrostatic_field_visualizer.gui.dialogs.export_dialog import (
    ask_save_figure_path,
)
from electrostatic_field_visualizer.gui.simulation_window import SimulationWindow
from electrostatic_field_visualizer.gui.widgets.charge_panel import ChargePanel
from electrostatic_field_visualizer.gui.widgets.field_options_panel import (
    FieldOptionsPanel,
    FieldViewOptions,
)
from electrostatic_field_visualizer.gui.widgets.plot_canvas import PlotCanvas
from electrostatic_field_visualizer.gui.widgets.simulation_panel import (
    SimulationPanel,
)
from electrostatic_field_visualizer.gui.widgets.plot_settings_panel import PlotSettingsPanel


class MainWindow(tk.Tk):
    """
    Main application window.
    """

    def __init__(
        self,
        settings: AppSettings = DEFAULT_APP_SETTINGS,
    ) -> None:
        super().__init__()

        self.title("Electrostatic Field Visualizer")
        self.geometry("1250x780")
        self.minsize(1000, 650)

        self._controller = MainController(
            settings=settings,
            on_state_changed=self._handle_state_changed,
        )

        self._status_text = tk.StringVar(value="Gotowe.")

        self._charge_panel: ChargePanel | None = None
        self._field_options_panel: FieldOptionsPanel | None = None
        self._simulation_panel: SimulationPanel | None = None
        self._plot_canvas: PlotCanvas | None = None
        self._plot_settings_panel: PlotSettingsPanel | None = None
        self._plot_settings_page: ttk.Frame | None = None

        self._left_canvas: tk.Canvas | None = None
        self._left_content_frame: ttk.Frame | None = None
        self._charges_settings_page: ttk.Frame | None = None
        self._field_settings_page: ttk.Frame | None = None

        self._last_solution = None

        self._build_menu()
        self._build_layout()
        self._sync_state_to_widgets()
        self.refresh_plot()

    def refresh_plot(self) -> None:
        """
        Recompute and redraw the current field.
        """

        try:
            if self._field_options_panel is None or self._plot_canvas is None:
                return

            options = self._get_view_options()
            solution = self._controller.compute_solution(options)
            self._last_solution = solution

            self._plot_canvas.draw_scene(
                solution=solution,
                charge_system=self._controller.state.charge_system,
                options=options,
                test_particle=self._controller.state.test_particle,
            )

            self._status_text.set(
                f"Ładunki: {len(self._controller.state.charge_system)} | "
                f"siatka: {solution.grid.points_x} × {solution.grid.points_y}"
            )

        except Exception as error:
            show_error(
                parent=self,
                title="Błąd odświeżania wykresu",
                message="Nie udało się odświeżyć wykresu.",
                exception=error,
            )

    def _build_menu(self) -> None:
        menu_bar = tk.Menu(self)

        file_menu = tk.Menu(menu_bar, tearoff=False)
        file_menu.add_command(label="Zapisz wykres...", command=self._save_figure)
        file_menu.add_separator()
        file_menu.add_command(label="Zamknij", command=self.destroy)

        view_menu = tk.Menu(menu_bar, tearoff=False)
        view_menu.add_command(label="Odśwież", command=self.refresh_plot)
        view_menu.add_separator()
        view_menu.add_command(
            label="Pokaż ustawienia ładunków",
            command=self._show_charge_settings,
        )
        view_menu.add_command(
            label="Pokaż ustawienia pola",
            command=self._show_field_settings,
        )

        menu_bar.add_cascade(label="Plik", menu=file_menu)
        menu_bar.add_cascade(label="Widok", menu=view_menu)

        menu_bar.add_command(label="Ładunki", command=self._show_charge_settings)
        menu_bar.add_command(label="Pole", command=self._show_field_settings)
        menu_bar.add_command(label="Wykres", command=self._show_plot_settings)

        self.config(menu=menu_bar)

    def _build_layout(self) -> None:
        main_frame = ttk.Frame(self)
        main_frame.pack(fill="both", expand=True)

        # Lewa kolumna z przewijaniem
        left_container = ttk.Frame(main_frame, width=330)
        left_container.pack(side="left", fill="y", padx=6, pady=6)
        left_container.pack_propagate(False)

        left_container.rowconfigure(0, weight=1)
        left_container.columnconfigure(0, weight=1)

        left_canvas = tk.Canvas(
            left_container,
            borderwidth=0,
            highlightthickness=0,
        )
        left_scrollbar = ttk.Scrollbar(
            left_container,
            orient="vertical",
            command=left_canvas.yview,
        )

        left_canvas.configure(yscrollcommand=left_scrollbar.set)

        left_canvas.grid(row=0, column=0, sticky="nsew")
        left_scrollbar.grid(row=0, column=1, sticky="ns")

        left_content_frame = ttk.Frame(left_canvas)

        self._left_canvas = left_canvas
        self._left_content_frame = left_content_frame

        left_window = left_canvas.create_window(
            (0, 0),
            window=left_content_frame,
            anchor="nw",
        )

        def update_scroll_region(event: tk.Event | None = None) -> None:
            left_canvas.configure(scrollregion=left_canvas.bbox("all"))

        def update_left_width(event: tk.Event) -> None:
            left_canvas.itemconfigure(left_window, width=event.width)

        def on_mousewheel(event: tk.Event) -> None:
            if getattr(event, "delta", 0):
                left_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
            elif getattr(event, "num", None) == 4:
                left_canvas.yview_scroll(-1, "units")
            elif getattr(event, "num", None) == 5:
                left_canvas.yview_scroll(1, "units")

        def bind_mousewheel(event: tk.Event | None = None) -> None:
            left_canvas.bind_all("<MouseWheel>", on_mousewheel)
            left_canvas.bind_all("<Button-4>", on_mousewheel)
            left_canvas.bind_all("<Button-5>", on_mousewheel)

        def unbind_mousewheel(event: tk.Event | None = None) -> None:
            left_canvas.unbind_all("<MouseWheel>")
            left_canvas.unbind_all("<Button-4>")
            left_canvas.unbind_all("<Button-5>")

        left_content_frame.bind("<Configure>", update_scroll_region)
        left_canvas.bind("<Configure>", update_left_width)

        left_canvas.bind("<Enter>", bind_mousewheel)
        left_canvas.bind("<Leave>", unbind_mousewheel)
        left_content_frame.bind("<Enter>", bind_mousewheel)
        left_content_frame.bind("<Leave>", unbind_mousewheel)

        # Prawa część z wykresem
        right_panel = ttk.Frame(main_frame)
        right_panel.pack(side="right", fill="both", expand=True, padx=6, pady=6)

        # Strony ustawień lewej kolumny
        self._charges_settings_page = ttk.Frame(left_content_frame)
        self._field_settings_page = ttk.Frame(left_content_frame)
        self._plot_settings_page = ttk.Frame(left_content_frame)

        self._charge_panel = ChargePanel(
            self._charges_settings_page,
            on_add_charge=self._add_charge,
            on_remove_charge=self._remove_charge,
            on_clear_charges=self._clear_charges,
        )
        self._charge_panel.pack(fill="x", pady=(0, 8))

        self._simulation_panel = SimulationPanel(
            self._charges_settings_page,
            settings=self._controller.state.settings,
            on_set_particle=self._set_test_particle,
            on_run_simulation=self._run_simulation,
        )
        self._simulation_panel.pack(fill="x", pady=(0, 8))

        # Zakładka: Pole
        self._field_options_panel = FieldOptionsPanel(
            self._field_settings_page,
            settings=self._controller.state.settings,
            on_change=self.refresh_plot,
        )
        self._field_options_panel.pack(fill="x", pady=(0, 8))

        ttk.Button(
            self._field_settings_page,
            text="Odśwież wykres",
            command=self.refresh_plot,
        ).pack(fill="x", pady=(0, 8))

        self._plot_canvas = PlotCanvas(right_panel)
        self._plot_canvas.pack(fill="both", expand=True)

        status_bar = ttk.Label(
            self,
            textvariable=self._status_text,
            anchor="w",
            relief="sunken",
        )
        status_bar.pack(side="bottom", fill="x")

        self._plot_settings_panel = PlotSettingsPanel(
            self._plot_settings_page,
            settings=self._controller.state.settings,
            on_change=self.refresh_plot,
        )
        self._plot_settings_panel.pack(fill="x", pady=(0, 8))

        # Domyślnie pokazujemy ustawienia wszystkich ładunków
        self._show_charge_settings()

    def _show_charge_settings(self) -> None:
        """
        Show only charge-related settings in the left panel.
        """

        self._show_left_settings_page(
            page=self._charges_settings_page,
            status="Ustawienia ładunków.",
        )

    def _show_field_settings(self) -> None:
        """
        Show only field-related settings in the left panel.
        """

        self._show_left_settings_page(
            page=self._field_settings_page,
            status="Ustawienia pola.",
        )

    def _show_plot_settings(self) -> None:
        """
        Show only plot-related settings in the left panel.
        """

        self._show_left_settings_page(
            page=self._plot_settings_page,
            status="Ustawienia wykresu.",
        )

    def _show_left_settings_page(
            self,
            page: ttk.Frame | None,
            status: str,
    ) -> None:
        """
        Replace the visible content of the left settings column.
        """

        if page is None or self._left_content_frame is None:
            return

        for child in self._left_content_frame.winfo_children():
            child.pack_forget()

        page.pack(fill="both", expand=True)

        if self._left_canvas is not None:
            self.update_idletasks()
            self._left_canvas.configure(scrollregion=self._left_canvas.bbox("all"))
            self._left_canvas.yview_moveto(0.0)

        self._status_text.set(status)

    def _add_charge(self, charge: Charge) -> None:
        try:
            self._controller.add_charge(charge)
            self.refresh_plot()
        except Exception as error:
            show_error(
                parent=self,
                title="Błąd dodawania ładunku",
                message="Nie udało się dodać ładunku.",
                exception=error,
            )

    def _remove_charge(self, index: int) -> None:
        try:
            self._controller.remove_charge(index)
            self.refresh_plot()
        except Exception as error:
            show_error(
                parent=self,
                title="Błąd usuwania ładunku",
                message="Nie udało się usunąć ładunku.",
                exception=error,
            )

    def _clear_charges(self) -> None:
        try:
            self._controller.clear_charges()
            self.refresh_plot()
        except Exception as error:
            show_error(
                parent=self,
                title="Błąd czyszczenia ładunków",
                message="Nie udało się wyczyścić ładunków.",
                exception=error,
            )

    def _set_test_particle(self, particle: TestParticle) -> None:
        try:
            self._controller.set_test_particle(particle)
            self.refresh_plot()
        except Exception as error:
            show_error(
                parent=self,
                title="Błąd ładunku próbnego",
                message="Nie udało się ustawić ładunku próbnego.",
                exception=error,
            )

    def _get_view_options(self) -> FieldViewOptions:
        if self._field_options_panel is None:
            options = FieldViewOptions()
        else:
            options = self._field_options_panel.get_options()

        if self._plot_settings_panel is None:
            return options

        plot_options = self._plot_settings_panel.get_options()

        return replace(
            options,
            plot_title=plot_options.title,
            length_unit=plot_options.length_unit,
            x_min=plot_options.x_min,
            x_max=plot_options.x_max,
            y_min=plot_options.y_min,
            y_max=plot_options.y_max,
        )

    def _run_simulation(
        self,
        duration: float,
        time_step: float,
    ) -> None:
        try:
            if self._field_options_panel is None:
                return

            options = self._get_view_options()
            solution = self._controller.compute_solution(options)
            result = self._controller.run_simulation(
                duration=duration,
                time_step=time_step,
            )

            SimulationWindow(
                master=self,
                solution=solution,
                charge_system=self._controller.state.charge_system,
                options=options,
                result=result,
                initial_particle=self._controller.state.test_particle,
            )

        except Exception as error:
            show_error(
                parent=self,
                title="Błąd symulacji",
                message="Nie udało się wykonać symulacji ruchu.",
                exception=error,
            )

    def _save_figure(self) -> None:
        try:
            if self._plot_canvas is None:
                return

            path = ask_save_figure_path(self)

            if path is None:
                return

            self._plot_canvas.save_figure(path)
            self._status_text.set(f"Zapisano wykres: {path}")

        except Exception as error:
            show_error(
                parent=self,
                title="Błąd zapisu wykresu",
                message="Nie udało się zapisać wykresu.",
                exception=error,
            )

    def _handle_state_changed(self, state: SimulationState) -> None:
        self._sync_state_to_widgets()

    def _sync_state_to_widgets(self) -> None:
        if self._charge_panel is not None:
            self._charge_panel.set_charges(
                self._controller.state.charge_system.charges
            )