"""Primary organization workflow page."""

from __future__ import annotations

import customtkinter as ctk

from ui.widgets import PillLabel, ProgressSection, SearchResultCard, SectionFrame
from utils.constants import ALL_CATEGORIES, COLORS, SEARCH_TARGETS


class OrganizerPage(ctk.CTkFrame):
    """File organization workspace."""

    def __init__(self, master, callbacks: dict[str, callable]) -> None:
        super().__init__(master, fg_color="transparent")
        self.callbacks = callbacks
        self.grid_columnconfigure(0, weight=5)
        self.grid_columnconfigure(1, weight=4)
        self.grid_rowconfigure(1, weight=1)

        self.selected_path_var = ctk.StringVar()
        self.search_var = ctk.StringVar()
        self.extension_var = ctk.StringVar()
        self.search_target_var = ctk.StringVar(value=SEARCH_TARGETS[0])
        self.category_var = ctk.StringVar(value="All")
        self.organize_by_date_var = ctk.BooleanVar(value=False)
        self.search_summary_var = ctk.StringVar(value="Search files or folders by name, extension, or category.")
        self.selection_title_var = ctk.StringVar(value="No item selected")
        self.selection_meta_var = ctk.StringVar(value="Pick a file or folder from the results to see actions.")

        self._build_workspace()
        self._build_explorer()

    def _build_workspace(self) -> None:
        workspace = SectionFrame(
            self,
            "Workspace",
            "Choose a folder once, then preview, organize, and manage everything from here.",
        )
        workspace.grid(row=0, column=0, sticky="nsew", padx=(8, 8), pady=8)
        workspace.grid_columnconfigure(0, weight=1)

        self.path_entry = ctk.CTkEntry(
            workspace,
            textvariable=self.selected_path_var,
            height=42,
            placeholder_text="Select a folder to work with",
        )
        self.path_entry.grid(row=2, column=0, sticky="ew", padx=18, pady=(0, 12))

        action_row = ctk.CTkFrame(workspace, fg_color="transparent")
        action_row.grid(row=3, column=0, sticky="ew", padx=18, pady=(0, 10))
        action_row.grid_columnconfigure((0, 1, 2), weight=1)

        ctk.CTkButton(
            action_row,
            text="Browse Folder",
            command=self.callbacks["browse"],
            height=40,
        ).grid(row=0, column=0, sticky="ew", padx=(0, 8))
        ctk.CTkButton(
            action_row,
            text="Preview Content",
            command=self.callbacks["preview"],
            height=40,
        ).grid(row=0, column=1, sticky="ew", padx=8)
        ctk.CTkButton(
            action_row,
            text="Refresh Dashboard",
            command=self.callbacks["refresh"],
            height=40,
        ).grid(row=0, column=2, sticky="ew", padx=(8, 0))

        self.drop_label = ctk.CTkLabel(
            workspace,
            text="Drag and drop a folder here when available, or use Browse Folder.",
            text_color=COLORS["muted"],
            fg_color=COLORS["surface_alt"],
            corner_radius=16,
            height=70,
        )
        self.drop_label.grid(row=4, column=0, sticky="ew", padx=18, pady=(0, 12))

        setting_row = ctk.CTkFrame(workspace, fg_color="transparent")
        setting_row.grid(row=5, column=0, sticky="ew", padx=18, pady=(0, 10))
        self.date_switch = ctk.CTkSwitch(
            setting_row,
            text="Organize into year and month folders",
            variable=self.organize_by_date_var,
        )
        self.date_switch.pack(side="left")
        PillLabel(setting_row, "Safer file moves").pack(side="right")

        organize_row = ctk.CTkFrame(workspace, fg_color="transparent")
        organize_row.grid(row=6, column=0, sticky="ew", padx=18, pady=(0, 10))
        organize_row.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkButton(
            organize_row,
            text="Organize Files",
            fg_color=COLORS["accent"],
            text_color=COLORS["on_accent"],
            height=42,
            command=lambda: self.callbacks["organize"](self.organize_by_date_var.get()),
        ).grid(row=0, column=0, sticky="ew", padx=(0, 8))
        ctk.CTkButton(
            organize_row,
            text="Undo Last Operation",
            command=self.callbacks["undo"],
            height=42,
        ).grid(row=0, column=1, sticky="ew", padx=(8, 0))

        self.progress = ProgressSection(workspace)
        self.progress.grid(row=7, column=0, sticky="ew", padx=18, pady=(4, 18))

        lower_row = ctk.CTkFrame(self, fg_color="transparent")
        lower_row.grid(row=1, column=0, sticky="nsew", padx=(8, 8), pady=(0, 8))
        lower_row.grid_columnconfigure(0, weight=1)
        lower_row.grid_rowconfigure((0, 1), weight=1)

        preview = SectionFrame(
            lower_row,
            "Quick Preview",
            "A simple glance at what is inside the selected folder.",
        )
        preview.grid(row=0, column=0, sticky="nsew", pady=(0, 8))
        self.preview_box = ctk.CTkTextbox(
            preview,
            fg_color=COLORS["surface_alt"],
            text_color=COLORS["text"],
            corner_radius=12,
            height=220,
        )
        self.preview_box.grid(row=2, column=0, sticky="nsew", padx=18, pady=(0, 18))

        activity = SectionFrame(
            lower_row,
            "Recent Activity",
            "Your latest organization history and undo batches.",
        )
        activity.grid(row=1, column=0, sticky="nsew", pady=(8, 0))
        self.activity_box = ctk.CTkTextbox(
            activity,
            fg_color=COLORS["surface_alt"],
            text_color=COLORS["text"],
            corner_radius=12,
            height=200,
        )
        self.activity_box.grid(row=2, column=0, sticky="nsew", padx=18, pady=(0, 18))

    def _build_explorer(self) -> None:
        explorer = SectionFrame(
            self,
            "Search And Manage",
            "Find any file or folder, narrow the results, then rename, edit, or delete it.",
        )
        explorer.grid(row=0, column=1, rowspan=2, sticky="nsew", padx=(0, 8), pady=8)
        explorer.grid_columnconfigure(0, weight=1)
        explorer.grid_rowconfigure(5, weight=1)

        search_row = ctk.CTkFrame(explorer, fg_color="transparent")
        search_row.grid(row=2, column=0, sticky="ew", padx=18, pady=(0, 10))
        search_row.grid_columnconfigure(0, weight=1)

        self.search_entry = ctk.CTkEntry(
            search_row,
            textvariable=self.search_var,
            placeholder_text="Search by name, partial name, or extension like .pdf",
            height=40,
        )
        self.search_entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        ctk.CTkButton(
            search_row,
            text="Search",
            width=120,
            height=40,
            fg_color=COLORS["accent"],
            text_color=COLORS["on_accent"],
            command=self._run_search,
        ).grid(row=0, column=1, sticky="ew")

        filter_row = ctk.CTkFrame(explorer, fg_color="transparent")
        filter_row.grid(row=3, column=0, sticky="ew", padx=18, pady=(0, 12))
        filter_row.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.target_menu = ctk.CTkOptionMenu(
            filter_row,
            values=SEARCH_TARGETS,
            variable=self.search_target_var,
        )
        self.target_menu.grid(row=0, column=0, sticky="ew", padx=(0, 8))

        self.category_menu = ctk.CTkOptionMenu(
            filter_row,
            values=["All"] + ALL_CATEGORIES,
            variable=self.category_var,
        )
        self.category_menu.grid(row=0, column=1, sticky="ew", padx=8)

        self.extension_entry = ctk.CTkEntry(
            filter_row,
            textvariable=self.extension_var,
            placeholder_text="Extension e.g. .txt",
            height=32,
        )
        self.extension_entry.grid(row=0, column=2, sticky="ew", padx=8)

        clear_button = ctk.CTkButton(
            filter_row,
            text="Clear Filters",
            command=self.callbacks["clear_search"],
        )
        clear_button.grid(row=0, column=3, sticky="ew", padx=(8, 0))

        self.search_summary = ctk.CTkLabel(
            explorer,
            textvariable=self.search_summary_var,
            text_color=COLORS["muted"],
            justify="left",
            anchor="w",
        )
        self.search_summary.grid(row=4, column=0, sticky="new", padx=18, pady=(0, 8))

        result_area = ctk.CTkFrame(explorer, fg_color="transparent")
        result_area.grid(row=5, column=0, sticky="nsew", padx=18, pady=(0, 12))
        result_area.grid_columnconfigure(0, weight=3)
        result_area.grid_columnconfigure(1, weight=2)
        result_area.grid_rowconfigure(0, weight=1)

        self.result_list = ctk.CTkScrollableFrame(
            result_area,
            fg_color=COLORS["surface_alt"],
            corner_radius=14,
        )
        self.result_list.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        self.result_list.grid_columnconfigure(0, weight=1)

        detail = ctk.CTkFrame(result_area, fg_color=COLORS["surface_alt"], corner_radius=14)
        detail.grid(row=0, column=1, sticky="nsew")
        detail.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            detail,
            textvariable=self.selection_title_var,
            text_color=COLORS["text"],
            justify="left",
            anchor="w",
            font=ctk.CTkFont(size=18, weight="bold"),
        ).grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 6))
        ctk.CTkLabel(
            detail,
            textvariable=self.selection_meta_var,
            text_color=COLORS["muted"],
            justify="left",
            anchor="w",
            wraplength=260,
        ).grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 12))

        self.selection_path_box = ctk.CTkTextbox(
            detail,
            fg_color=COLORS["surface"],
            text_color=COLORS["text"],
            corner_radius=12,
            height=110,
        )
        self.selection_path_box.grid(row=2, column=0, sticky="ew", padx=16, pady=(0, 12))

        action_box = ctk.CTkFrame(detail, fg_color="transparent")
        action_box.grid(row=3, column=0, sticky="ew", padx=16, pady=(0, 16))
        action_box.grid_columnconfigure((0, 1), weight=1)

        self.rename_button = ctk.CTkButton(
            action_box,
            text="Rename",
            command=self.callbacks["rename_result"],
            state="disabled",
        )
        self.rename_button.grid(row=0, column=0, sticky="ew", padx=(0, 8), pady=(0, 8))

        self.delete_button = ctk.CTkButton(
            action_box,
            text="Delete",
            fg_color=COLORS["danger"],
            command=self.callbacks["delete_result"],
            state="disabled",
        )
        self.delete_button.grid(row=0, column=1, sticky="ew", padx=(8, 0), pady=(0, 8))

        self.edit_button = ctk.CTkButton(
            action_box,
            text="Edit Text File",
            command=self.callbacks["edit_result"],
            state="disabled",
        )
        self.edit_button.grid(row=1, column=0, columnspan=2, sticky="ew")

    def _run_search(self) -> None:
        self.callbacks["search"](self.get_search_filters())

    def get_search_filters(self) -> dict[str, str]:
        """Return active search filters from the UI."""
        target_map = {
            "All": "all",
            "Files Only": "files",
            "Folders Only": "folders",
        }
        return {
            "query": self.search_var.get(),
            "target": target_map.get(self.search_target_var.get(), "all"),
            "category": self.category_var.get(),
            "extension": self.extension_var.get(),
        }

    def clear_search_filters(self) -> None:
        """Reset search controls to their defaults."""
        self.search_var.set("")
        self.extension_var.set("")
        self.search_target_var.set(SEARCH_TARGETS[0])
        self.category_var.set("All")

    def set_selected_path(self, path: str) -> None:
        """Display the selected path."""
        self.selected_path_var.set(path)

    def set_search_summary(self, text: str) -> None:
        """Refresh helper text above the result list."""
        self.search_summary_var.set(text)

    def update_preview(self, lines: list[str]) -> None:
        """Refresh preview list."""
        self.preview_box.delete("1.0", "end")
        self.preview_box.insert("end", "\n".join(lines) if lines else "No files found.")

    def update_activity(self, lines: list[str]) -> None:
        """Refresh recent activity feed."""
        self.activity_box.delete("1.0", "end")
        self.activity_box.insert("end", "\n".join(lines) if lines else "No recent activity.")

    def update_search_results(
        self,
        items: list[dict],
        selected_path: str | None,
        on_select,
    ) -> None:
        """Render rich search result cards."""
        for child in self.result_list.winfo_children():
            child.destroy()

        if not items:
            ctk.CTkLabel(
                self.result_list,
                text="No results yet. Try a broader name, category, or extension filter.",
                text_color=COLORS["muted"],
                justify="left",
            ).grid(row=0, column=0, sticky="w", padx=10, pady=12)
            return

        for index, item in enumerate(items):
            SearchResultCard(
                self.result_list,
                item=item,
                on_select=on_select,
                selected=item["path"] == selected_path,
            ).grid(row=index, column=0, sticky="ew", padx=8, pady=6)

    def set_selection_details(self, item: dict | None) -> None:
        """Update the selection detail card."""
        self.selection_path_box.delete("1.0", "end")
        if not item:
            self.selection_title_var.set("No item selected")
            self.selection_meta_var.set("Pick a file or folder from the results to see actions.")
            self.selection_path_box.insert("end", "Nothing selected.")
            return

        label = "Folder" if item["is_dir"] else "File"
        self.selection_title_var.set(item["name"])
        self.selection_meta_var.set(
            f"{label} | {item['relative_path']}\n"
            f"Category: {item['category'] or 'Not applicable'} | Size: {item['size'] or 'Not available'}"
        )
        self.selection_path_box.insert("end", item["path"])

    def set_action_state(self, can_rename: bool, can_delete: bool, can_edit: bool) -> None:
        """Enable or disable actions based on the current selection."""
        self.rename_button.configure(state="normal" if can_rename else "disabled")
        self.delete_button.configure(state="normal" if can_delete else "disabled")
        self.edit_button.configure(state="normal" if can_edit else "disabled")
