# Task 3: Automated File Organizer & Cleanup Utility

A Python script that cleans up a cluttered folder (like Downloads) by
sorting files into category subfolders based on their extension.

## Features
- Extension mapping dictionary (Documents, Images, Videos, Archives, Code, Others)
- Uses `os.scandir()` and `shutil.move()` to relocate files
- Creates category folders automatically
- Handles naming collisions (`report.pdf` becomes `report (1).pdf`)
- Handles `PermissionError` and `FileExistsError` with try-except
- Logging output and a formatted execution summary
- `--dry-run` mode to preview changes without moving anything

## Files
- `organizer.py` - the main script
- `make_test_files.py` - creates dummy files for testing

## How to run
python organizer.py "folder_path"
python organizer.py "folder_path" --dry-run

## How to test
1. Run `python make_test_files.py` (creates a `practice2` folder)
2. Run `python organizer.py practice2`
3. Check `practice2` for the sorted subfolders

## Tools used
Python 3, os, shutil, pathlib, logging
