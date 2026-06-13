"""Dashboard page."""

from __future__ import annotations

import customtkinter as ctk

from ui.widgets import SectionFrame, StatCard
from utils.constants import COLORS
from utils.helpers import format_bytes


class DashboardPage(ctk.CTkFrame):
    """Visual dashboard for high-level statistics."""

    def __init__(self, master, on_refresh: callable = None) -> None:
        super().__init__(master, fg_color="transparent")

        self.on_refresh = on_refresh

        # Configure grid
        self.grid_columnconfigure((0, 1, 2, 3), weight=1)
        self.grid_rowconfigure(2, weight=1)

        # =========================
        # Header
        # =========================
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.grid(
            row=0,
            column=0,
            columnspan=4,
            sticky="ew",
            padx=8,
            pady=(0, 8),
        )

        header_frame.grid_columnconfigure(0, weight=1)

        title_label = ctk.CTkLabel(
            header_frame,
            text="Dashboard",
            font=ctk.CTkFont(size=22, weight="bold"),
        )
        title_label.grid(row=0, column=0, sticky="w")

        self.refresh_button = ctk.CTkButton(
            header_frame,
            text="🔄 Refresh Dashboard",
            command=self._on_refresh_clicked,
            height=32,
            width=150,
        )
        self.refresh_button.grid(row=0, column=1, sticky="e")

        # =========================
        # Statistic Cards
        # =========================
        self.cards = {
            "total_files": StatCard(self, "Total Files", "0", icon="F"),
            "categories": StatCard(self, "Categories", "0", icon="C"),
            "duplicates": StatCard(self, "Duplicates", "0", icon="D"),
            "storage_organized": StatCard(
                self,
                "Storage Organized",
                "0 B",
                icon="S",
            ),
        }

        for index, card in enumerate(self.cards.values()):
            card.grid(
                row=1,
                column=index,
                sticky="nsew",
                padx=8,
                pady=(0, 16),
            )

        # =========================
        # Category Breakdown
        # =========================
        self.category_frame = SectionFrame(
            self,
            "Category Breakdown",
            "A live view of the selected folder content.",
        )

        self.category_frame.grid(
            row=2,
            column=0,
            columnspan=2,
            sticky="nsew",
            padx=8,
            pady=(0, 8),
        )

        self.category_text = ctk.CTkTextbox(
            self.category_frame,
            fg_color=COLORS["surface_alt"],
            text_color=COLORS["text"],
            corner_radius=12,
            height=260,
        )

        self.category_text.grid(
            row=2,
            column=0,
            sticky="nsew",
            padx=18,
            pady=(0, 18),
        )

        # =========================
        # Recent Activity
        # =========================
        self.activity_frame = SectionFrame(
            self,
            "Recent Activity",
            "Latest organization and undo batches saved by the app.",
        )

        self.activity_frame.grid(
            row=2,
            column=2,
            columnspan=2,
            sticky="nsew",
            padx=8,
            pady=(0, 8),
        )

        self.activity_text = ctk.CTkTextbox(
            self.activity_frame,
            fg_color=COLORS["surface_alt"],
            text_color=COLORS["text"],
            corner_radius=12,
            height=260,
        )

        self.activity_text.grid(
            row=2,
            column=0,
            sticky="nsew",
            padx=18,
            pady=(0, 18),
        )

    def _on_refresh_clicked(self) -> None:
        """Handle manual refresh button click."""
        if self.on_refresh:
            self.on_refresh()

    def update_stats(self, stats: dict, activity: list[dict]) -> None:
        """Refresh dashboard cards and panels."""

        self.cards["total_files"].update_value(
            str(stats.get("total_files", 0))
        )

        self.cards["categories"].update_value(
            str(stats.get("categories", 0))
        )

        self.cards["duplicates"].update_value(
            str(stats.get("duplicates", 0))
        )

        self.cards["storage_organized"].update_value(
            format_bytes(stats.get("storage_organized", 0))
        )

        # Update category breakdown
        self.category_text.delete("1.0", "end")

        category_counts = stats.get("category_counts", {})

        if category_counts:
            for category, count in sorted(category_counts.items()):
                self.category_text.insert(
                    "end",
                    f"{category:<18} {count}\n"
                )
        else:
            self.category_text.insert(
                "end",
                "No files scanned yet.\n"
            )

        # Update recent activity
        self.activity_text.delete("1.0", "end")

        if activity:
            for item in activity:
                moved = len(item.get("moves", []))

                self.activity_text.insert(
                    "end",
                    f"{item.get('timestamp', 'Unknown time')} | {moved} files\n",
                )
        else:
            self.activity_text.insert(
                "end",
                "No recent activity.\n"
            )