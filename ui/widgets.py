"""Reusable CustomTkinter widgets."""

from __future__ import annotations

import customtkinter as ctk

from utils.constants import COLORS


class StatCard(ctk.CTkFrame):
    """Dashboard metric card."""

    def __init__(self, master, title: str, value: str, icon: str = "•") -> None:
        super().__init__(master, fg_color=COLORS["surface"], corner_radius=18)
        self.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(
            self,
            text=icon,
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=COLORS["accent"],
        ).grid(row=0, column=0, sticky="w", padx=18, pady=(16, 6))
        self.title_label = ctk.CTkLabel(
            self,
            text=title,
            text_color=COLORS["muted"],
            font=ctk.CTkFont(size=13),
        )
        self.title_label.grid(row=1, column=0, sticky="w", padx=18)
        self.value_label = ctk.CTkLabel(
            self,
            text=value,
            text_color=COLORS["text"],
            font=ctk.CTkFont(size=24, weight="bold"),
        )
        self.value_label.grid(row=2, column=0, sticky="w", padx=18, pady=(6, 16))

    def update_value(self, value: str) -> None:
        """Refresh the main displayed metric."""
        self.value_label.configure(text=value)


class SectionFrame(ctk.CTkFrame):
    """Styled section container."""

    def __init__(self, master, title: str, subtitle: str = "") -> None:
        super().__init__(master, fg_color=COLORS["surface"], corner_radius=18)
        self.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(
            self,
            text=title,
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=COLORS["text"],
        ).grid(row=0, column=0, sticky="w", padx=18, pady=(16, 4))
        if subtitle:
            ctk.CTkLabel(
                self,
                text=subtitle,
                font=ctk.CTkFont(size=12),
                text_color=COLORS["muted"],
            ).grid(row=1, column=0, sticky="w", padx=18, pady=(0, 12))


class PillLabel(ctk.CTkLabel):
    """Compact badge-like label."""

    def __init__(self, master, text: str, accent: bool = False) -> None:
        super().__init__(
            master,
            text=text,
            text_color=COLORS["on_accent"] if accent else COLORS["text"],
            fg_color=COLORS["accent"] if accent else COLORS["surface_alt"],
            corner_radius=999,
            padx=10,
            pady=4,
            font=ctk.CTkFont(size=12, weight="bold"),
        )


class SearchResultCard(ctk.CTkFrame):
    """Clickable search result row."""

    def __init__(self, master, item: dict, on_select, selected: bool = False) -> None:
        super().__init__(
            master,
            fg_color=COLORS["card"] if selected else COLORS["surface_alt"],
            corner_radius=14,
            border_width=1,
            border_color=COLORS["accent"] if selected else COLORS["card"],
        )
        self.item = item
        self.on_select = on_select
        self.grid_columnconfigure(0, weight=1)

        kind = "Folder" if item["is_dir"] else "File"
        title = ctk.CTkLabel(
            self,
            text=item["name"],
            text_color=COLORS["text"],
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w",
        )
        title.grid(row=0, column=0, sticky="ew", padx=14, pady=(12, 4))

        subtitle = ctk.CTkLabel(
            self,
            text=item["relative_path"],
            text_color=COLORS["muted"],
            anchor="w",
        )
        subtitle.grid(row=1, column=0, sticky="ew", padx=14, pady=(0, 8))

        meta_row = ctk.CTkFrame(self, fg_color="transparent")
        meta_row.grid(row=2, column=0, sticky="w", padx=14, pady=(0, 12))
        PillLabel(meta_row, kind, accent=True).pack(side="left", padx=(0, 8))
        if item["category"]:
            PillLabel(meta_row, item["category"]).pack(side="left", padx=(0, 8))
        if item["size"]:
            PillLabel(meta_row, item["size"]).pack(side="left")

        for widget in (self, title, subtitle, meta_row):
            widget.bind("<Button-1>", lambda _event, path=item["path"]: self.on_select(path))


class ToastNotification(ctk.CTkToplevel):
    """Transient toast-style popup."""

    def __init__(self, master, message: str, success: bool = True) -> None:
        super().__init__(master)
        self.overrideredirect(True)
        self.attributes("-topmost", True)
        width = 340
        height = 80
        x = master.winfo_x() + master.winfo_width() - width - 30
        y = master.winfo_y() + 30
        self.geometry(f"{width}x{height}+{x}+{y}")
        self.configure(fg_color=COLORS["surface"])

        accent = COLORS["success"] if success else COLORS["danger"]
        ctk.CTkFrame(self, fg_color=accent, width=6).pack(side="left", fill="y")
        ctk.CTkLabel(
            self,
            text=message,
            text_color=COLORS["text"],
            wraplength=280,
            justify="left",
            font=ctk.CTkFont(size=13),
        ).pack(fill="both", expand=True, padx=16, pady=16)
        self.after(2600, self.destroy)


class ProgressSection(ctk.CTkFrame):
    """Progress bar and status text."""

    def __init__(self, master) -> None:
        super().__init__(master, fg_color="transparent")
        self.grid_columnconfigure(0, weight=1)
        self.progress = ctk.CTkProgressBar(self, progress_color=COLORS["accent"])
        self.progress.set(0)
        self.progress.grid(row=0, column=0, sticky="ew")
        self.label = ctk.CTkLabel(
            self,
            text="Ready",
            text_color=COLORS["muted"],
            anchor="w",
        )
        self.label.grid(row=1, column=0, sticky="w", pady=(8, 0))

    def update_progress(self, value: float, status: str | None = None) -> None:
        """Update progress UI."""
        self.progress.set(value)
        if status is not None:
            self.label.configure(text=status)
