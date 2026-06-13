"""Application constants."""

from __future__ import annotations

from pathlib import Path


APP_NAME = "Smart File Organizer System"
APP_GEOMETRY = "1320x820"

COLORS = {
    "bg": ("#EEF4FB", "#09111F"),
    "surface": ("#FFFFFF", "#132238"),
    "surface_alt": ("#DDE8F5", "#1B2F4A"),
    "card": ("#C4D6EA", "#24405E"),
    "accent": ("#2D9CDB", "#56CCF2"),
    "accent_alt": ("#27AE60", "#9AE6B4"),
    "on_accent": ("#F8FBFF", "#09111F"),
    "text": ("#10233A", "#F5F7FB"),
    "muted": ("#58708D", "#A7B6C9"),
    "success": ("#219653", "#34D399"),
    "warning": ("#B7791F", "#FBBF24"),
    "danger": ("#C0392B", "#F87171"),
}

DEFAULT_SETTINGS = {
    "theme": "dark",
    "default_directory": "",
    "auto_organize": False,
    "organize_by_date": False,
}

DATE_FORMAT = "%Y-%m-%d %H:%M:%S"
MONTH_NAMES = [
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
]

CATEGORY_MAP = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".svg", ".tiff"},
    "Videos": {".mp4", ".mkv", ".avi", ".mov", ".wmv", ".flv", ".webm"},
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".rtf", ".md", ".odt"},
    "Audio": {".mp3", ".wav", ".aac", ".flac", ".ogg", ".m4a"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz", ".bz2"},
    "Programs": {".exe", ".msi", ".bat", ".app", ".dmg", ".apk"},
    "Code Files": {
        ".py",
        ".js",
        ".ts",
        ".html",
        ".css",
        ".java",
        ".cpp",
        ".c",
        ".cs",
        ".php",
        ".json",
        ".xml",
        ".yaml",
        ".yml",
        ".sql",
    },
    "Fonts": {".ttf", ".otf", ".woff", ".woff2"},
    "Spreadsheets": {".xls", ".xlsx", ".csv", ".ods"},
    "Presentations": {".ppt", ".pptx", ".odp"},
}

ALL_CATEGORIES = list(CATEGORY_MAP.keys()) + ["Others"]
SEARCH_TARGETS = ["All", "Files Only", "Folders Only"]
TEXT_EDITABLE_SUFFIXES = {
    ".txt",
    ".md",
    ".py",
    ".json",
    ".yaml",
    ".yml",
    ".csv",
    ".log",
    ".ini",
    ".cfg",
    ".toml",
    ".xml",
    ".html",
    ".css",
    ".js",
    ".ts",
    ".sql",
}
SKIP_DIRECTORIES = {"logs", "data", "__pycache__"}
PROJECT_DIRNAME = Path(__file__).resolve().parents[1].name
