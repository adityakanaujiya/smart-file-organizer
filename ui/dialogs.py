"""Simple dialogs used across the app."""

from __future__ import annotations

import customtkinter as ctk
from tkinter import messagebox, simpledialog

from utils.constants import COLORS


def show_error(title: str, message: str) -> None:
    """Show an error dialog."""
    messagebox.showerror(title, message)


def show_info(title: str, message: str) -> None:
    """Show an informational dialog."""
    messagebox.showinfo(title, message)


def ask_confirmation(title: str, message: str) -> bool:
    """Ask the user for confirmation."""
    return bool(messagebox.askyesno(title, message))


def ask_text(title: str, prompt: str, initial_value: str = "") -> str | None:
    """Prompt the user for short text input."""
    return simpledialog.askstring(title, prompt, initialvalue=initial_value)


class AboutDialog(ctk.CTkToplevel):
    """Application about dialog."""

    def __init__(self, master) -> None:
        super().__init__(master)
        self.title("About")
        self.geometry("500x300")
        self.configure(fg_color=COLORS["bg"])
        self.grab_set()

        ctk.CTkLabel(
            self,
            text="Smart File Organizer System",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=COLORS["text"],
        ).pack(pady=(26, 10))
        ctk.CTkLabel(
            self,
            text=(
                "A portfolio-grade Python desktop app for smart organization,\n"
                "duplicate cleanup, undo support, and dashboard insights."
            ),
            justify="center",
            text_color=COLORS["muted"],
        ).pack(padx=24)
        ctk.CTkLabel(
            self,
            text="Built with Python, CustomTkinter, pathlib, threading, and logging.",
            text_color=COLORS["text"],
        ).pack(pady=18, padx=24)
        ctk.CTkButton(self, text="Close", command=self.destroy).pack(pady=8)


class TextEditorDialog(ctk.CTkToplevel):
    """Simple in-app editor for text files."""

    def __init__(self, master, title: str, content: str, on_save) -> None:
        super().__init__(master)
        self.title(title)
        self.geometry("860x620")
        self.configure(fg_color=COLORS["bg"])
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        self.on_save = on_save
        self.grab_set()

        ctk.CTkLabel(
            self,
            text=title,
            text_color=COLORS["text"],
            font=ctk.CTkFont(size=20, weight="bold"),
        ).grid(row=0, column=0, sticky="w", padx=18, pady=(18, 8))

        self.editor = ctk.CTkTextbox(
            self,
            fg_color=COLORS["surface"],
            text_color=COLORS["text"],
            corner_radius=14,
        )
        self.editor.grid(row=1, column=0, sticky="nsew", padx=18, pady=(0, 12))
        self.editor.insert("1.0", content)

        action_row = ctk.CTkFrame(self, fg_color="transparent")
        action_row.grid(row=2, column=0, sticky="e", padx=18, pady=(0, 18))
        ctk.CTkButton(action_row, text="Cancel", command=self.destroy).pack(side="right")
        ctk.CTkButton(
            action_row,
            text="Save Changes",
            fg_color=COLORS["accent"],
            text_color=COLORS["on_accent"],
            command=self._save,
        ).pack(side="right", padx=(0, 10))

    def _save(self) -> None:
        self.on_save(self.editor.get("1.0", "end-1c"))
        self.destroy()
