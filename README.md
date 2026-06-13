# Smart File Organizer System

A production-style desktop application built with Python and CustomTkinter that helps organize files intelligently, detect duplicates, undo recent operations, and present useful file statistics in a polished dark-themed interface.

## Features

- Organize files by category using file extensions
- Optional year/month date-based organization
- Duplicate detection using MD5 hashing
- Safe duplicate removal with activity logging
- Undo last organization batch from saved JSON history
- Responsive multithreaded UI with progress updates
- Search files by name or extension
- Dashboard cards for file statistics
- Settings persistence in `data/settings.json`
- Exportable logs from `logs/app.log`
- Recent activity feed, status bar, and toast notifications
- Optional drag-and-drop folder selection when `tkinterdnd2` is available

## Quick Start (5 minutes)

### For Windows Users (Easiest)

```bash
# Simply run this batch file - no command line needed!
run.bat
```

### For All Users

```bash
# Install dependencies
pip install -r requirements.txt

# Run the application
python main.py
```

**First Time?** Follow these steps:

1. Click "Organizer" tab
2. Click "Browse Folder" and select a folder
3. Click "Preview Content" to see files
4. Click "Refresh Dashboard" to see statistics
5. Click "Organize Files" to start organizing

**New to deployment?** See [QUICKSTART.md](QUICKSTART.md) for the 5-minute guide or [DEPLOYMENT.md](DEPLOYMENT.md) for all installation options.

## Folder Structure

```text
smart_file_organizer/
├── main.py
├── requirements.txt
├── README.md
├── .gitignore
├── assets/
│   ├── icons/
│   ├── images/
│   └── themes/
├── core/
│   ├── organizer.py
│   ├── file_scanner.py
│   ├── duplicate_finder.py
│   ├── undo_manager.py
│   ├── category_manager.py
│   ├── statistics.py
│   └── logger.py
├── ui/
│   ├── app.py
│   ├── sidebar.py
│   ├── dashboard.py
│   ├── organizer_page.py
│   ├── settings_page.py
│   ├── widgets.py
│   └── dialogs.py
├── utils/
│   ├── helpers.py
│   ├── constants.py
│   └── validators.py
├── logs/
└── data/
    ├── undo_history.json
    └── settings.json
```

## Installation

1. Create and activate a Python 3.11+ virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Run the app:

```bash
python main.py
```

## Usage

1. Launch the application.
2. Choose a folder from the organizer page or drop a folder into the drop area if drag-and-drop is available.
3. Optionally enable date-based organization or auto organize from settings.
4. Preview files, search by name/extension, and review dashboard stats.
5. Click `Organize Files` to start moving files into categorized folders.
6. Use `Duplicate Finder` to scan for duplicate files and remove extras safely.
7. Click `Undo Last Operation` when needed.
8. Visit `Logs` to review or export application activity.

## Screenshots

Add screenshots here after running the app:

- `assets/images/dashboard.png`
- `assets/images/organizer.png`
- `assets/images/duplicates.png`

## Technologies Used

- Python 3.11+
- CustomTkinter
- tkinter
- pathlib
- threading
- hashlib
- logging
- JSON persistence

## Future Improvements

- Real-time folder watching
- Advanced filtering rules
- Bulk rename tools
- File preview thumbnails for media
- Multiple undo levels with selective restore
- Configurable category templates
- Packaging with PyInstaller
