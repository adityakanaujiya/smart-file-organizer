# Quick Start Guide

## Getting the Application Running in 5 Minutes

### Prerequisites

- Python 3.8 or higher installed on your computer
- Internet connection (to download dependencies)

### Step 1: Install Dependencies (1 minute)

Open terminal/command prompt in the project folder and run:

```bash
pip install -r requirements.txt
```

### Step 2: Run the Application (30 seconds)

```bash
python main.py
```

The Smart File Organizer window should appear!

### Step 3: Using the Application (3.5 minutes)

1. **On the "Organizer" Page:**
   - Click "Browse Folder" to select a folder to organize
   - Click "Refresh Dashboard" to see file statistics
   - Click "Preview Content" to see what's in the folder

2. **On the "Dashboard" Page:**
   - View statistics about your files
   - See category breakdown (Documents, Images, Videos, etc.)
   - View recent activity

3. **Organize Files:**
   - Click "Organize Files" to automatically sort files into categories
   - Enable "Organize into year and month folders" if desired
   - Click "Undo Last Operation" to revert changes

4. **Find Duplicates:**
   - Go to "Duplicates" page
   - Click "Start Scan" to find duplicate files
   - Select files to remove

## Features Overview

✨ **Smart Organization**

- Automatically categorizes files (Documents, Images, Videos, Audio, etc.)
- Organize by category or by date (Year/Month structure)
- Safe file operations with undo capability

🔍 **Duplicate Detection**

- Finds duplicate files using hash comparison
- Shows file size and path information
- Remove duplicates with one click

📊 **Dashboard**

- Real-time statistics
- Category breakdown
- Recent activity log

⚙️ **Settings**

- Change themes (Dark/Light)
- Set default organization folder
- Toggle auto-organization on startup

## Common Tasks

### Organize a folder

1. Go to "Organizer" page
2. Click "Browse Folder" and select your folder
3. Review "Quick Preview" to see what's there
4. Click "Organize Files"
5. Files are now organized by category!

### Find and remove duplicates

1. Go to "Duplicates" page
2. Click "Start Scan" (this may take a few minutes for large folders)
3. Review the duplicates found
4. Select files you want to remove
5. Click "Remove Selected"

### Undo changes

1. Go to "Organizer" page or "Duplicates" page
2. Click "Undo Last Operation"
3. All files are restored to their previous location

## File Categories

The app automatically classifies files into these categories:

| Category        | Extensions                                       |
| --------------- | ------------------------------------------------ |
| **Documents**   | .pdf, .docx, .txt, .xlsx, .pptx, .doc, etc.      |
| **Images**      | .jpg, .png, .gif, .bmp, .svg, .ico, .webp, etc.  |
| **Videos**      | .mp4, .avi, .mkv, .mov, .flv, .wmv, .m4v, etc.   |
| **Audio**       | .mp3, .wav, .flac, .aac, .wma, .m4a, .opus, etc. |
| **Archives**    | .zip, .rar, .7z, .tar, .gz, .bz2, etc.           |
| **Code**        | .py, .js, .html, .css, .java, .cpp, .json, etc.  |
| **Executables** | .exe, .msi, .app, .sh, .bat, .dll, etc.          |
| **Other**       | Everything else                                  |

## Troubleshooting

### "No files showing in Dashboard"

- Make sure you've clicked "Browse Folder" to select a directory
- Click "Refresh Dashboard" to load the data
- Wait a few seconds for the scan to complete

### "Application won't start"

- Delete the `logs/app.log` file and try again
- Make sure Python 3.8+ is installed: `python --version`
- Reinstall dependencies: `pip install --upgrade -r requirements.txt`

### "Permission denied" errors

- Run the application as Administrator (right-click and select "Run as administrator")
- Check that you have read/write permissions to the folders

### "Out of memory" error

- Try organizing a smaller folder first
- Close other applications to free up RAM
- If folder has 100,000+ files, split it into smaller chunks

## Need Help?

1. Check the logs: Open `logs/app.log` to see detailed error messages
2. Run the test: `python test_core.py` to verify core functionality
3. Review settings: Open `data/settings.json` to check configuration

## Next Steps

- [Read the full DEPLOYMENT guide](DEPLOYMENT.md) for advanced installation options
- [Review README.md](README.md) for complete feature documentation
- [Check logs](logs/app.log) if you encounter any issues

Enjoy organizing your files! 🎉
