# Smart File Organizer - Deployment Guide

## System Requirements

- **Python**: 3.8 or higher
- **OS**: Windows, macOS, or Linux
- **RAM**: Minimum 512MB (1GB+ recommended)
- **Disk Space**: 100MB for installation

## Installation Methods

### Method 1: Direct Python Execution (Recommended for Development)

1. **Install Dependencies**

   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Application**
   ```bash
   python main.py
   ```

### Method 2: Virtual Environment Setup (Recommended for Production)

#### On Windows (PowerShell):

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Run the application
python main.py

# Deactivate when done
deactivate
```

#### On macOS/Linux:

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the application
python main.py

# Deactivate when done
deactivate
```

### Method 3: Docker Containerization

Create a `Dockerfile` in the project root:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    python3-tk \
    && rm -rf /var/lib/apt/lists/*

# Copy project files
COPY . .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Run the application
CMD ["python", "main.py"]
```

Build and run:

```bash
docker build -t smart-file-organizer .
docker run -it --rm -e DISPLAY=$DISPLAY -v /tmp/.X11-unix:/tmp/.X11-unix smart-file-organizer
```

### Method 4: Standalone Executable (Windows)

1. **Install PyInstaller**

   ```bash
   pip install pyinstaller
   ```

2. **Build Executable**

   ```bash
   pyinstaller --onefile --windowed --icon=assets/icons/app.ico --name="SmartFileOrganizer" main.py
   ```

3. **Run the Executable**
   - Navigate to `dist/` folder
   - Double-click `SmartFileOrganizer.exe`

### Method 5: Python Package Installation

1. **Create `setup.py`**

   ```python
   from setuptools import setup, find_packages

   setup(
       name="smart-file-organizer",
       version="1.0.0",
       description="Desktop application for organizing files and managing duplicates",
       author="Your Name",
       packages=find_packages(),
       install_requires=[
           "customtkinter==5.2.2",
           "tkinterdnd2==0.4.2",
       ],
       entry_points={
           "console_scripts": [
               "smart-file-organizer=main:main",
           ],
       },
   )
   ```

2. **Install Package**

   ```bash
   pip install -e .
   ```

3. **Run Application**
   ```bash
   smart-file-organizer
   ```

## Troubleshooting

### Issue: "Can't find a usable init.tcl"

**Solution**: The app now includes a fallback mechanism. If you still encounter this error:

1. Ensure `assets/themes/tcl8.6/` and `assets/themes/tk8.6/` exist
2. On Windows, verify Python was installed with Tcl/Tk support
3. Try reinstalling: `pip install --upgrade customtkinter`

### Issue: No data showing in Dashboard

**Solution**:

1. Click "Browse Folder" in the Organizer page to select a directory
2. Click "Refresh Dashboard" to load data
3. Wait for scanning to complete (check status bar)
4. Verify the folder contains files

### Issue: Permission Denied Errors

**Solution**:

1. Run as Administrator (Windows)
2. Check folder permissions
3. Ensure you have read/write access to the target directories

### Issue: High Memory Usage

**Solution**:

1. Reduce the target directory size
2. Close other applications
3. Try organizing a smaller folder first

## Data Persistence

- **Settings**: Stored in `data/settings.json`
- **Undo History**: Stored in `data/undo_history.json`
- **Logs**: Stored in `logs/app.log`
- **Theme Assets**: Stored in `assets/themes/`

All user data is stored locally. No cloud synchronization is performed.

## Uninstallation

### Virtual Environment

```bash
# Simply delete the venv folder or deactivate and remove
deactivate
rm -r venv  # On Windows: Remove-Item -Recurse venv
```

### Python Package

```bash
pip uninstall smart-file-organizer
```

### Standalone Executable

- Delete the `.exe` file from the `dist/` folder

## Performance Optimization

For large directories (100,000+ files):

1. **Limit Recursion**: Check "Organize into year and month folders" to reduce nesting
2. **Exclude Folders**: Add system folders to `SKIP_DIRECTORIES` in `utils/constants.py`
3. **Batch Operations**: Process directories in smaller chunks

## Development Setup

For contributing or modifying the project:

```bash
# Create virtual environment
python -m venv venv

# Activate it
.\venv\Scripts\Activate.ps1  # Windows
# or
source venv/bin/activate  # macOS/Linux

# Install with dev dependencies
pip install -r requirements.txt

# Run tests
pytest

# Format code
black .

# Lint code
ruff check .
```

## Support & Issues

- Check `logs/app.log` for detailed error messages
- Review the README.md for feature documentation
- Ensure all folders in `data/` and `logs/` exist and are writable
