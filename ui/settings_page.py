"""Settings page."""

from __future__ import annotations

import customtkinter as ctk

from ui.widgets import SectionFrame
from utils.constants import COLORS


class SettingsPage(ctk.CTkFrame):
    """User preferences page."""

    def __init__(self, master, on_save) -> None:
        super().__init__(master, fg_color="transparent")
        self.on_save = on_save
        self.grid_columnconfigure(0, weight=1)

        section = SectionFrame(
            self,
            "Settings",
            "Persisted preferences that control organization behavior and appearance.",
        )
        section.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)

        self.theme_var = ctk.StringVar(value="dark")
        self.default_dir_var = ctk.StringVar(value="")
        self.auto_organize_var = ctk.BooleanVar(value=False)
        self.by_date_var = ctk.BooleanVar(value=False)

        ctk.CTkLabel(section, text="Theme", text_color=COLORS["text"]).grid(
            row=2, column=0, sticky="w", padx=18, pady=(0, 8)
        )
        self.theme_menu = ctk.CTkOptionMenu(
            section,
            values=["dark", "light"],
            variable=self.theme_var,
        )
        self.theme_menu.grid(row=3, column=0, sticky="w", padx=18)

        ctk.CTkLabel(
            section, text="Default Directory", text_color=COLORS["text"]
        ).grid(row=4, column=0, sticky="w", padx=18, pady=(18, 8))
        self.default_entry = ctk.CTkEntry(
            section, textvariable=self.default_dir_var, width=480
        )
        self.default_entry.grid(row=5, column=0, sticky="w", padx=18)

        self.auto_switch = ctk.CTkSwitch(
            section,
            text="Auto organize after folder selection",
            variable=self.auto_organize_var,
        )
        self.auto_switch.grid(row=6, column=0, sticky="w", padx=18, pady=(18, 8))

        self.date_switch = ctk.CTkSwitch(
            section,
            text="Organize by date inside each category",
            variable=self.by_date_var,
        )
        self.date_switch.grid(row=7, column=0, sticky="w", padx=18, pady=(0, 18))

        ctk.CTkButton(
            section,
            text="Save Settings",
            fg_color=COLORS["accent"],
            text_color=COLORS["on_accent"],
            command=self._save_clicked,
        ).grid(row=8, column=0, sticky="w", padx=18, pady=(0, 18))

    def load_settings(self, settings: dict) -> None:
        """Populate widget state from saved settings."""
        self.theme_var.set(settings.get("theme", "dark"))
        self.default_dir_var.set(settings.get("default_directory", ""))
        self.auto_organize_var.set(settings.get("auto_organize", False))
        self.by_date_var.set(settings.get("organize_by_date", False))

    def _save_clicked(self) -> None:
        self.on_save(
            {
                "theme": self.theme_var.get(),
                "default_directory": self.default_dir_var.get(),
                "auto_organize": self.auto_organize_var.get(),
                "organize_by_date": self.by_date_var.get(),
            }
        )
