"""Sidebar navigation."""

from __future__ import annotations

import customtkinter as ctk

from utils.constants import APP_NAME, COLORS


class Sidebar(ctk.CTkFrame):
    """Application sidebar with navigation buttons."""

    def __init__(self, master, on_navigate) -> None:
        super().__init__(master, width=260, fg_color=COLORS["surface"], corner_radius=0)
        self.grid_rowconfigure(7, weight=1)
        ctk.CTkLabel(
            self,
            text=APP_NAME,
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=COLORS["text"],
            justify="left",
        ).grid(row=0, column=0, sticky="w", padx=20, pady=(24, 12))

        buttons = [
            ("Dashboard", "dashboard"),
            ("Organize And Search", "organize"),
            ("Duplicate Finder", "duplicates"),
            ("Settings", "settings"),
            ("Logs", "logs"),
            ("About", "about"),
        ]

        self.nav_buttons: dict[str, ctk.CTkButton] = {}
        for index, (label, page) in enumerate(buttons, start=1):
            button = ctk.CTkButton(
                self,
                text=label,
                fg_color=COLORS["surface_alt"],
                hover_color=COLORS["card"],
                anchor="w",
                corner_radius=14,
                height=42,
                command=lambda target=page: on_navigate(target),
            )
            button.grid(row=index, column=0, sticky="ew", padx=16, pady=7)
            self.nav_buttons[page] = button

    def set_active(self, page: str) -> None:
        """Highlight the active page."""
        for name, button in self.nav_buttons.items():
            button.configure(
                fg_color=COLORS["accent"] if name == page else COLORS["surface_alt"],
                text_color=COLORS["on_accent"] if name == page else COLORS["text"],
            )
