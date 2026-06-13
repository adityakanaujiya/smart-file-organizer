"""Main application window and orchestration."""

from __future__ import annotations

import shutil
import threading
from pathlib import Path
from tkinter import filedialog
from tkinter import TclError

import customtkinter as ctk

from core.duplicate_finder import DuplicateFinder
from core.file_scanner import FileScanner
from core.logger import setup_logger
from core.organizer import FileOrganizer
from core.statistics import StatisticsManager
from core.undo_manager import UndoManager
from ui.dashboard import DashboardPage
from ui.dialogs import AboutDialog, TextEditorDialog, ask_confirmation, ask_text, show_error, show_info
from ui.organizer_page import OrganizerPage
from ui.settings_page import SettingsPage
from ui.sidebar import Sidebar
from ui.widgets import SectionFrame, ToastNotification
from utils.constants import (
    APP_GEOMETRY,
    APP_NAME,
    COLORS,
    DEFAULT_SETTINGS,
    TEXT_EDITABLE_SUFFIXES,
)
from utils.helpers import format_bytes, load_json, save_json
from utils.validators import validate_directory


try:
    from tkinterdnd2 import DND_FILES
except ImportError:  # pragma: no cover - optional dependency path
    DND_FILES = None


class SmartFileOrganizerApp(ctk.CTk):
    """Desktop application for organizing files and managing duplicates."""

    def __init__(self, project_root: Path) -> None:
        super().__init__()
        self.project_root = project_root
        self.settings_path = project_root / "data" / "settings.json"
        self.undo_path = project_root / "data" / "undo_history.json"
        self.log_path = project_root / "logs" / "app.log"

        self.settings = {**DEFAULT_SETTINGS, **load_json(self.settings_path, DEFAULT_SETTINGS)}
        self.selected_directory = Path(self.settings.get("default_directory") or project_root)

        self.logger = setup_logger(self.log_path)
        self.scanner = FileScanner()
        self.undo_manager = UndoManager(self.undo_path)
        self.organizer = FileOrganizer(scanner=self.scanner, undo_manager=self.undo_manager)
        self.duplicate_finder = DuplicateFinder(self.scanner)
        self.statistics = StatisticsManager(self.scanner, self.duplicate_finder)
        self.search_results: list[dict] = []
        self.selected_search_path: Path | None = None
        self.last_search_filters = {
            "query": "",
            "target": "all",
            "category": "All",
            "extension": "",
        }

        self.title(APP_NAME)
        self.geometry(APP_GEOMETRY)
        self.minsize(1180, 740)
        ctk.set_appearance_mode(self.settings.get("theme", "dark"))
        ctk.set_default_color_theme("blue")
        self.configure(fg_color=COLORS["bg"])
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.status_var = ctk.StringVar(value="Ready")
        self.current_page = ""

        self.sidebar = Sidebar(self, self.show_page)
        self.sidebar.grid(row=0, column=0, sticky="nsw")

        self.content = ctk.CTkFrame(self, fg_color=COLORS["bg"], corner_radius=0)
        self.content.grid(row=0, column=1, sticky="nsew")
        self.content.grid_rowconfigure(1, weight=1)
        self.content.grid_columnconfigure(0, weight=1)

        self._build_header()
        self._build_pages()
        self._build_status_bar()
        self._configure_drag_and_drop()

        self.settings_page.load_settings(self.settings)
        self.organizer_page.set_selected_path(str(self.selected_directory))
        self.organizer_page.organize_by_date_var.set(self.settings.get("organize_by_date", False))
        self.organizer_page.set_action_state(False, False, False)
        self.organizer_page.set_selection_details(None)
        self.show_page("dashboard")
        self.refresh_dashboard()

        if self.settings.get("auto_organize") and self.selected_directory.exists():
            self.start_organize_task(self.settings.get("organize_by_date", False))

    def _build_header(self) -> None:
        header = ctk.CTkFrame(self.content, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=24, pady=(18, 10))
        header.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(
            header,
            text="Smart File Organizer",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color=COLORS["text"],
        ).grid(row=0, column=0, sticky="w")
        self.header_subtitle = ctk.CTkLabel(
            header,
            text="Organize files, detect duplicates, and track activity from one workspace.",
            text_color=COLORS["muted"],
        )
        self.header_subtitle.grid(row=1, column=0, sticky="w")

    def _build_pages(self) -> None:
        self.page_container = ctk.CTkFrame(self.content, fg_color="transparent")
        self.page_container.grid(row=1, column=0, sticky="nsew", padx=24, pady=(0, 8))
        self.page_container.grid_rowconfigure(0, weight=1)
        self.page_container.grid_columnconfigure(0, weight=1)

        callbacks = {
            "browse": self.select_directory,
            "preview": self.preview_files,
            "organize": self.start_organize_task,
            "undo": self.undo_last_operation,
            "refresh": self.refresh_dashboard,
            "search": self.search_files,
            "clear_search": self.clear_search,
            "rename_result": self.rename_selected_result,
            "delete_result": self.delete_selected_result,
            "edit_result": self.edit_selected_result,
        }
        self.dashboard_page = DashboardPage(self.page_container, on_refresh=self.refresh_dashboard)
        self.organizer_page = OrganizerPage(self.page_container, callbacks=callbacks)
        self.settings_page = SettingsPage(self.page_container, on_save=self.save_settings)
        self.duplicates_page = self._build_duplicates_page(self.page_container)
        self.logs_page = self._build_logs_page(self.page_container)
        self.about_page = self._build_about_page(self.page_container)

        self.pages = {
            "dashboard": self.dashboard_page,
            "organize": self.organizer_page,
            "duplicates": self.duplicates_page,
            "settings": self.settings_page,
            "logs": self.logs_page,
            "about": self.about_page,
        }

    def _build_duplicates_page(self, master) -> ctk.CTkFrame:
        page = ctk.CTkFrame(master, fg_color="transparent")
        page.grid_columnconfigure(0, weight=1)

        section = SectionFrame(
            page,
            "Duplicate Finder",
            "Scan the selected folder using MD5 and remove extra copies safely.",
        )
        section.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)
        section.grid_columnconfigure(0, weight=1)

        self.duplicate_progress = ctk.CTkProgressBar(section, progress_color=COLORS["accent"])
        self.duplicate_progress.set(0)
        self.duplicate_progress.grid(row=2, column=0, sticky="ew", padx=18, pady=(4, 12))

        action_row = ctk.CTkFrame(section, fg_color="transparent")
        action_row.grid(row=3, column=0, sticky="ew", padx=18, pady=(0, 12))
        ctk.CTkButton(action_row, text="Scan Duplicates", command=self.start_duplicate_scan).pack(
            side="left", padx=(0, 10)
        )
        ctk.CTkButton(
            action_row,
            text="Remove Duplicates",
            fg_color=COLORS["danger"],
            command=self.remove_duplicates,
        ).pack(side="left")

        self.duplicate_summary = ctk.CTkLabel(
            section,
            text="No scan has been run yet.",
            text_color=COLORS["muted"],
        )
        self.duplicate_summary.grid(row=4, column=0, sticky="w", padx=18)

        self.duplicate_box = ctk.CTkTextbox(
            section,
            fg_color=COLORS["surface_alt"],
            text_color=COLORS["text"],
            corner_radius=12,
            height=400,
        )
        self.duplicate_box.grid(row=5, column=0, sticky="nsew", padx=18, pady=(10, 18))
        self.last_duplicates: dict[str, list[Path]] = {}
        return page

    def _build_logs_page(self, master) -> ctk.CTkFrame:
        page = ctk.CTkFrame(master, fg_color="transparent")
        page.grid_columnconfigure(0, weight=1)
        section = SectionFrame(page, "Logs", "Review application actions and export the log file.")
        section.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)
        self.log_box = ctk.CTkTextbox(
            section,
            fg_color=COLORS["surface_alt"],
            text_color=COLORS["text"],
            corner_radius=12,
            height=520,
        )
        self.log_box.grid(row=2, column=0, sticky="nsew", padx=18, pady=(4, 12))
        ctk.CTkButton(section, text="Refresh Logs", command=self.refresh_logs).grid(
            row=3, column=0, sticky="w", padx=18, pady=(0, 10)
        )
        ctk.CTkButton(section, text="Export Logs", command=self.export_logs).grid(
            row=4, column=0, sticky="w", padx=18, pady=(0, 18)
        )
        return page

    def _build_about_page(self, master) -> ctk.CTkFrame:
        page = ctk.CTkFrame(master, fg_color="transparent")
        section = SectionFrame(
            page,
            "About",
            "A polished portfolio project for smart file management on desktop.",
        )
        section.pack(fill="both", expand=True, padx=8, pady=8)
        ctk.CTkLabel(
            section,
            text=(
                "This app demonstrates modular Python architecture, a modern dark UI,\n"
                "threaded file processing, duplicate detection, undo support, and settings persistence."
            ),
            justify="left",
            text_color=COLORS["text"],
        ).grid(row=2, column=0, sticky="w", padx=18, pady=(6, 18))
        ctk.CTkButton(section, text="Open About Dialog", command=lambda: AboutDialog(self)).grid(
            row=3, column=0, sticky="w", padx=18
        )
        return page

    def _build_status_bar(self) -> None:
        status_bar = ctk.CTkFrame(self.content, height=38, fg_color=COLORS["surface"])
        status_bar.grid(row=2, column=0, sticky="ew", padx=24, pady=(0, 18))
        ctk.CTkLabel(
            status_bar,
            textvariable=self.status_var,
            text_color=COLORS["muted"],
        ).pack(side="left", padx=14, pady=8)

    def _configure_drag_and_drop(self) -> None:
        if DND_FILES is None or not hasattr(self.organizer_page.drop_label, "drop_target_register"):
            self.organizer_page.drop_label.configure(
                text="Drag-and-drop is unavailable in this environment. Folder browsing remains fully supported."
            )
            return
        try:
            self.organizer_page.drop_label.drop_target_register(DND_FILES)
            self.organizer_page.drop_label.dnd_bind("<<Drop>>", self._on_drop)
        except TclError:
            self.organizer_page.drop_label.configure(
                text="Drag-and-drop is unavailable in this environment. Folder browsing remains fully supported."
            )

    def _on_drop(self, event) -> None:
        path = event.data.strip().strip("{}")
        self._set_directory(path)

    def show_page(self, page_name: str) -> None:
        """Display a page in the content area."""
        if self.current_page == page_name:
            return
        for page in self.pages.values():
            page.grid_forget()
            page.pack_forget()

        target = self.pages[page_name]
        if page_name == "about":
            target.pack(fill="both", expand=True)
        else:
            target.grid(row=0, column=0, sticky="nsew")

        self.current_page = page_name
        self.sidebar.set_active(page_name)
        if page_name == "logs":
            self.refresh_logs()

    def run(self) -> None:
        """Start the Tk event loop."""
        self.mainloop()

    def _dispatch_ui(self, callback) -> None:
        """Schedule a UI update if the window is still alive."""
        try:
            self.after(0, callback)
        except (RuntimeError, TclError):
            pass

    def select_directory(self) -> None:
        """Prompt the user to choose a folder."""
        selected = filedialog.askdirectory(
            title="Select Folder",
            initialdir=str(self.selected_directory if self.selected_directory.exists() else self.project_root),
        )
        if selected:
            self._set_directory(selected)

    def _set_directory(self, path: str) -> None:
        valid, message = validate_directory(path)
        if not valid:
            show_error("Invalid Folder", message)
            return

        self.selected_directory = Path(path)
        self.selected_search_path = None
        self.organizer_page.set_selected_path(path)
        self.settings["default_directory"] = path
        save_json(self.settings_path, self.settings)
        self.status_var.set(f"Selected folder: {path}")
        self.logger.info("Selected directory: %s", path)
        self.preview_files()
        self.search_files(self.last_search_filters)
        self.refresh_dashboard()
        if self.settings.get("auto_organize"):
            self.start_organize_task(self.settings.get("organize_by_date", False))

    def preview_files(self) -> None:
        """Preview files from the selected directory."""
        valid, message = validate_directory(self.selected_directory)
        if not valid:
            show_error("Preview Error", message)
            return

        items = self.scanner.iter_items(self.selected_directory, recursive=False)
        lines = []
        for item in items[:80]:
            if item.is_dir():
                lines.append(f"[Folder] {item.name}")
            else:
                try:
                    size = format_bytes(item.stat().st_size)
                except OSError:
                    size = "Unavailable"
                lines.append(
                    f"[File] {item.name}  |  {item.suffix or 'No extension'}  |  {size}"
                )
        self.organizer_page.update_preview(lines)
        self.organizer_page.update_activity(self._recent_activity_lines())
        self.status_var.set(f"Previewed {len(items)} item(s)")

    def search_files(self, filters: dict | str) -> None:
        """Search within the selected folder using filters."""
        valid_dir, message = validate_directory(self.selected_directory)
        if not valid_dir:
            show_error("Search Error", message)
            return

        normalized = (
            filters
            if isinstance(filters, dict)
            else {
                "query": filters,
                "target": "all",
                "category": "All",
                "extension": "",
            }
        )
        self.last_search_filters = normalized

        results = self.scanner.search_items(
            self.selected_directory,
            query=normalized.get("query", ""),
            target=normalized.get("target", "all"),
            category=normalized.get("category", "All"),
            extension=normalized.get("extension", ""),
        )
        display_results = results[:200]
        self.search_results = [self._build_search_result(path) for path in display_results]

        if self.selected_search_path not in {Path(item["path"]) for item in self.search_results}:
            self.selected_search_path = None

        self.organizer_page.update_search_results(
            self.search_results,
            str(self.selected_search_path) if self.selected_search_path else None,
            self.select_search_result,
        )
        self._refresh_selection_details()

        summary = f"Found {len(results)} result(s)"
        if len(results) > len(display_results):
            summary += f". Showing the first {len(display_results)}."
        self.organizer_page.set_search_summary(summary)
        self.status_var.set(summary)
        self.logger.info("Search returned %s results with filters %s", len(results), normalized)

    def clear_search(self) -> None:
        """Reset the search UI and clear the current selection."""
        self.organizer_page.clear_search_filters()
        self.last_search_filters = {
            "query": "",
            "target": "all",
            "category": "All",
            "extension": "",
        }
        self.selected_search_path = None
        self.search_files(self.last_search_filters)

    def select_search_result(self, path: str) -> None:
        """Select a search result and update the action panel."""
        self.selected_search_path = Path(path)
        self.organizer_page.update_search_results(
            self.search_results,
            path,
            self.select_search_result,
        )
        self._refresh_selection_details()

    def rename_selected_result(self) -> None:
        """Rename the selected file or folder."""
        item_path = self.selected_search_path
        if item_path is None or not item_path.exists():
            show_info("Rename", "Select a file or folder first.")
            return

        new_name = ask_text("Rename Item", "Enter the new name:", initial_value=item_path.name)
        if new_name is None:
            return
        new_name = new_name.strip()
        if not new_name:
            show_error("Rename Error", "The new name cannot be empty.")
            return

        destination = item_path.with_name(new_name)
        if destination.exists():
            show_error("Rename Error", "An item with that name already exists.")
            return

        try:
            item_path.rename(destination)
            self.selected_search_path = destination
            self.logger.info("Renamed item | from=%s to=%s", item_path, destination)
            self._toast("Item renamed successfully.", success=True)
            self._refresh_after_item_change()
        except OSError as exc:
            self.logger.exception("Rename failed: %s", exc)
            show_error("Rename Error", str(exc))

    def delete_selected_result(self) -> None:
        """Delete the selected file or folder."""
        item_path = self.selected_search_path
        if item_path is None or not item_path.exists():
            show_info("Delete", "Select a file or folder first.")
            return

        item_label = "folder" if item_path.is_dir() else "file"
        if not ask_confirmation(
            "Delete Item",
            f"Delete this {item_label} permanently?\n\n{item_path}",
        ):
            return

        try:
            if item_path.is_dir():
                shutil.rmtree(item_path)
            else:
                item_path.unlink()
            self.logger.info("Deleted item | path=%s", item_path)
            self.selected_search_path = None
            self._toast("Item deleted successfully.", success=True)
            self._refresh_after_item_change()
        except OSError as exc:
            self.logger.exception("Delete failed: %s", exc)
            show_error("Delete Error", str(exc))

    def edit_selected_result(self) -> None:
        """Open a simple editor for supported text files."""
        item_path = self.selected_search_path
        if item_path is None or not item_path.exists():
            show_info("Edit File", "Select a text file first.")
            return
        if item_path.is_dir():
            show_info("Edit File", "Folders cannot be edited as text.")
            return
        if item_path.suffix.lower() not in TEXT_EDITABLE_SUFFIXES:
            show_info("Edit File", "Only common text-based files can be edited in-app.")
            return

        try:
            content = item_path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            show_error("Edit File", "This file is not UTF-8 text, so it cannot be edited here.")
            return
        except OSError as exc:
            show_error("Edit File", str(exc))
            return

        TextEditorDialog(
            self,
            title=f"Edit {item_path.name}",
            content=content,
            on_save=lambda updated: self._save_text_file(item_path, updated),
        )

    def _save_text_file(self, path: Path, content: str) -> None:
        """Persist edited file content."""
        try:
            path.write_text(content, encoding="utf-8")
            self.logger.info("Updated text file | path=%s", path)
            self._toast("File updated successfully.", success=True)
            self._refresh_after_item_change()
        except OSError as exc:
            self.logger.exception("File update failed: %s", exc)
            show_error("Save Error", str(exc))

    def _refresh_after_item_change(self) -> None:
        """Refresh dependent UI after a rename, delete, or edit action."""
        self.preview_files()
        self.refresh_dashboard()
        self.search_files(self.last_search_filters)

    def _refresh_selection_details(self) -> None:
        """Update selection details and button states."""
        selected_item = next(
            (item for item in self.search_results if Path(item["path"]) == self.selected_search_path),
            None,
        )
        self.organizer_page.set_selection_details(selected_item)
        can_edit = bool(
            selected_item
            and not selected_item["is_dir"]
            and Path(selected_item["path"]).suffix.lower() in TEXT_EDITABLE_SUFFIXES
        )
        self.organizer_page.set_action_state(
            can_rename=selected_item is not None,
            can_delete=selected_item is not None,
            can_edit=can_edit,
        )

    def _build_search_result(self, path: Path) -> dict:
        """Convert a path into UI-ready search result data."""
        relative_path = (
            str(path.relative_to(self.selected_directory))
            if path != self.selected_directory
            else path.name
        )
        category = ""
        size = ""
        if path.is_file():
            category = self.organizer.category_manager.get_category(path)
            try:
                size = format_bytes(path.stat().st_size)
            except OSError:
                size = "Unavailable"

        return {
            "name": path.name,
            "path": str(path),
            "relative_path": relative_path,
            "category": category,
            "size": size,
            "is_dir": path.is_dir(),
        }

    def start_organize_task(self, organize_by_date: bool) -> None:
        """Run the organize operation in a background thread."""
        valid, message = validate_directory(self.selected_directory)
        if not valid:
            show_error("Organize Error", message)
            return

        self.settings["organize_by_date"] = organize_by_date
        save_json(self.settings_path, self.settings)
        self.status_var.set("Organizing files...")
        self.organizer_page.progress.update_progress(0, "Starting organization")

        thread = threading.Thread(
            target=self._organize_worker,
            args=(organize_by_date,),
            daemon=True,
        )
        thread.start()

    def _organize_worker(self, organize_by_date: bool) -> None:
        try:
            result = self.organizer.organize(
                self.selected_directory,
                organize_by_date=organize_by_date,
                progress_callback=lambda value: self._dispatch_ui(
                    lambda: self.organizer_page.progress.update_progress(value)
                ),
                status_callback=lambda text: self._dispatch_ui(
                    lambda: self.organizer_page.progress.update_progress(
                        self.organizer_page.progress.progress.get(), text
                    )
                ),
            )
            self.logger.info(
                "Organization complete | moved=%s skipped=%s directory=%s",
                result["moved"],
                result["skipped"],
                self.selected_directory,
            )
            self._dispatch_ui(lambda: self._finish_organize(result))
        except Exception as exc:  # pragma: no cover - defensive UI handling
            self.logger.exception("Organization failed: %s", exc)
            self._dispatch_ui(lambda: show_error("Organize Error", str(exc)))

    def _finish_organize(self, result: dict) -> None:
        self.organizer_page.progress.update_progress(
            1, f"Completed. Moved {result['moved']} file(s), skipped {result['skipped']}."
        )
        self.status_var.set("Organization complete")
        self.preview_files()
        self.search_files(self.last_search_filters)
        self.refresh_dashboard()
        self._toast(
            f"Organization complete. Moved {result['moved']} file(s).",
            success=True,
        )

    def undo_last_operation(self) -> None:
        """Restore the last move batch."""
        restored, errors = self.undo_manager.undo_last_operation()
        if restored == 0 and not errors:
            show_info("Undo", "There is no organization history to undo.")
            return

        self.logger.info("Undo executed | restored=%s", restored)
        self.preview_files()
        self.search_files(self.last_search_filters)
        self.refresh_dashboard()
        if errors:
            show_error("Undo Completed With Warnings", "\n".join(errors[:10]))
        else:
            self._toast(f"Undo complete. Restored {restored} file(s).", success=True)

    def refresh_dashboard(self) -> None:
        """Update the dashboard using the current folder."""
        valid, message = validate_directory(self.selected_directory)
        if not valid:
            self.dashboard_page.update_stats({}, [])
            self.status_var.set(message)
            return

        thread = threading.Thread(target=self._dashboard_worker, daemon=True)
        thread.start()

    def _dashboard_worker(self) -> None:
        try:
            stats = self.statistics.build_dashboard_stats(self.selected_directory)
            activity = self.undo_manager.get_recent_operations()
            self._dispatch_ui(lambda: self.dashboard_page.update_stats(stats, activity))
            self._dispatch_ui(
                lambda: self.status_var.set(
                    f"Dashboard refreshed for {self.selected_directory}"
                ),
            )
        except Exception as exc:  # pragma: no cover - defensive UI handling
            self.logger.exception("Dashboard refresh failed: %s", exc)

    def start_duplicate_scan(self) -> None:
        """Scan for duplicate files in the background."""
        valid, message = validate_directory(self.selected_directory)
        if not valid:
            show_error("Duplicate Scan Error", message)
            return

        self.status_var.set("Scanning for duplicates...")
        self.duplicate_progress.set(0)
        self.duplicate_box.delete("1.0", "end")

        thread = threading.Thread(target=self._duplicate_worker, daemon=True)
        thread.start()

    def _duplicate_worker(self) -> None:
        try:
            duplicates = self.duplicate_finder.find_duplicates(
                self.selected_directory,
                progress_callback=lambda value: self._dispatch_ui(lambda: self.duplicate_progress.set(value)),
                status_callback=lambda text: self._dispatch_ui(lambda: self.status_var.set(text)),
            )
            self.last_duplicates = duplicates
            self._dispatch_ui(self._render_duplicates)
        except Exception as exc:  # pragma: no cover - defensive UI handling
            self.logger.exception("Duplicate scan failed: %s", exc)
            self._dispatch_ui(lambda: show_error("Duplicate Scan Error", str(exc)))

    def _render_duplicates(self) -> None:
        groups = len(self.last_duplicates)
        duplicate_files = sum(len(group) - 1 for group in self.last_duplicates.values())
        self.duplicate_summary.configure(
            text=f"Found {groups} duplicate group(s) and {duplicate_files} removable file(s)."
        )
        self.duplicate_box.delete("1.0", "end")

        if not self.last_duplicates:
            self.duplicate_box.insert("end", "No duplicate files found.")
        else:
            for file_hash, group in self.last_duplicates.items():
                self.duplicate_box.insert("end", f"Hash: {file_hash[:12]}\n")
                for item in group:
                    self.duplicate_box.insert("end", f"  {item}\n")
                self.duplicate_box.insert("end", "\n")

        self.status_var.set("Duplicate scan complete")
        self.logger.info(
            "Duplicate scan complete | groups=%s removable=%s",
            groups,
            duplicate_files,
        )
        self.refresh_dashboard()

    def remove_duplicates(self) -> None:
        """Delete duplicate files after confirmation."""
        if not self.last_duplicates:
            show_info("Remove Duplicates", "Run a duplicate scan first.")
            return
        if not ask_confirmation(
            "Remove Duplicates",
            "This will delete extra copies and keep the first file in each group. Continue?",
        ):
            return

        removed, bytes_recovered = self.duplicate_finder.remove_duplicates(self.last_duplicates)
        self.logger.info(
            "Removed duplicate files | removed=%s bytes_recovered=%s",
            removed,
            bytes_recovered,
        )
        self._toast(
            f"Removed {removed} duplicate file(s) and saved {format_bytes(bytes_recovered)}.",
            success=True,
        )
        self.last_duplicates = {}
        self.refresh_dashboard()
        self.start_duplicate_scan()

    def save_settings(self, settings: dict) -> None:
        """Persist user settings and apply theme changes immediately."""
        self.settings.update(settings)
        save_json(self.settings_path, self.settings)
        ctk.set_appearance_mode(self.settings.get("theme", "dark"))
        self.organizer_page.organize_by_date_var.set(self.settings.get("organize_by_date", False))
        self.logger.info("Settings saved")
        self.status_var.set("Settings saved")
        self._toast("Settings saved successfully.", success=True)

    def refresh_logs(self) -> None:
        """Load the log file into the logs page."""
        try:
            content = self.log_path.read_text(encoding="utf-8") if self.log_path.exists() else ""
        except OSError as exc:
            content = f"Failed to read log file: {exc}"
        self.log_box.delete("1.0", "end")
        self.log_box.insert("end", content or "No log entries yet.")

    def export_logs(self) -> None:
        """Export the current log file to a location selected by the user."""
        destination = filedialog.asksaveasfilename(
            title="Export Logs",
            defaultextension=".log",
            filetypes=[("Log Files", "*.log"), ("Text Files", "*.txt"), ("All Files", "*.*")],
        )
        if not destination:
            return
        try:
            shutil.copy2(self.log_path, destination)
            self.logger.info("Logs exported to %s", destination)
            self._toast("Logs exported successfully.", success=True)
        except OSError as exc:
            self.logger.exception("Log export failed: %s", exc)
            show_error("Export Error", str(exc))

    def _recent_activity_lines(self) -> list[str]:
        activity = self.undo_manager.get_recent_operations()
        return [
            f"{item.get('timestamp', 'Unknown time')} | {len(item.get('moves', []))} files moved"
            for item in activity
        ]

    def _toast(self, message: str, success: bool) -> None:
        ToastNotification(self, message=message, success=success)
