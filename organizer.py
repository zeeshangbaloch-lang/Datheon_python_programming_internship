"""
organizer.py - Automated File Organizer & Cleanup Utility

Sorts the files in a folder (default: your Downloads folder) into category
subfolders: Documents, Images, Videos, Archives, Code (and Others).

Usage:
    python organizer.py                  # organizes ~/Downloads
    python organizer.py "C:/some/folder" # organizes a folder you choose
    python organizer.py --dry-run        # shows what WOULD happen, moves nothing
"""

import logging
import os
import shutil
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# 1. Extension -> category mapping
# ---------------------------------------------------------------------------
EXTENSION_MAP = {
    # Documents
    ".pdf": "Documents", ".doc": "Documents", ".docx": "Documents",
    ".txt": "Documents", ".xls": "Documents", ".xlsx": "Documents",
    ".ppt": "Documents", ".pptx": "Documents", ".odt": "Documents",
    ".csv": "Documents", ".rtf": "Documents",
    # Images
    ".jpg": "Images", ".jpeg": "Images", ".png": "Images", ".gif": "Images",
    ".bmp": "Images", ".svg": "Images", ".webp": "Images",
    # Videos
    ".mp4": "Videos", ".mkv": "Videos", ".avi": "Videos",
    ".mov": "Videos", ".wmv": "Videos", ".flv": "Videos",
    # Archives
    ".zip": "Archives", ".rar": "Archives", ".7z": "Archives",
    ".tar": "Archives", ".gz": "Archives",
    # Code
    ".py": "Code", ".js": "Code", ".html": "Code", ".css": "Code",
    ".java": "Code", ".c": "Code", ".cpp": "Code", ".json": "Code",
    ".sql": "Code", ".ts": "Code",
}
DEFAULT_CATEGORY = "Others"  # for extensions not in the map

# ---------------------------------------------------------------------------
# 2. Logging setup (prints to screen AND saves to organizer.log)
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(message)s",
    datefmt="%H:%M:%S",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("organizer.log", encoding="utf-8"),
    ],
)
log = logging.getLogger("organizer")


def get_unique_path(destination: Path) -> Path:
    """If 'report.pdf' already exists, return 'report (1).pdf', 'report (2).pdf'...
    This is how we handle naming collisions without overwriting anything."""
    if not destination.exists():
        return destination
    counter = 1
    while True:
        candidate = destination.with_name(f"{destination.stem} ({counter}){destination.suffix}")
        if not candidate.exists():
            return candidate
        counter += 1


def organize_directory(target: Path, dry_run: bool = False) -> dict:
    """Move every file in `target` into its category subfolder.
    Returns a dict of counts: {'moved': {category: n}, 'skipped': n, 'errors': n}"""
    summary = {"moved": {}, "skipped": 0, "errors": 0}

    # os.scandir is fast and lets us check file/folder type cheaply
    with os.scandir(target) as entries:
        files = [e for e in entries if e.is_file()]  # ignore folders

    for entry in files:
        source = Path(entry.path)

        # Don't move the script itself or its log file
        if source.name in {Path(__file__).name, "organizer.log"}:
            continue

        # Skip hidden files (like .DS_Store) and files with no extension info
        if source.name.startswith("."):
            summary["skipped"] += 1
            continue

        category = EXTENSION_MAP.get(source.suffix.lower(), DEFAULT_CATEGORY)
        category_dir = target / category

        try:
            destination = get_unique_path(category_dir / source.name)

            if dry_run:
                log.info("[DRY RUN] %s -> %s/%s", source.name, category, destination.name)
            else:
                category_dir.mkdir(exist_ok=True)           # create folder if needed
                shutil.move(str(source), str(destination))  # move the file
                log.info("Moved: %s -> %s/%s", source.name, category, destination.name)

            summary["moved"][category] = summary["moved"].get(category, 0) + 1

        except PermissionError:
            log.warning("Permission denied (file in use or protected): %s", source.name)
            summary["errors"] += 1
        except FileExistsError:
            log.warning("File already exists, skipped: %s", source.name)
            summary["skipped"] += 1
        except OSError as err:  # any other filesystem problem
            log.error("Could not move %s: %s", source.name, err)
            summary["errors"] += 1

    return summary


def print_summary(summary: dict, dry_run: bool) -> None:
    """Print a formatted execution summary."""
    total = sum(summary["moved"].values())
    label = "would be moved" if dry_run else "moved"
    line = "=" * 40
    print(f"\n{line}\n  EXECUTION SUMMARY\n{line}")
    for category, count in sorted(summary["moved"].items()):
        print(f"  {category:<12} : {count} file(s)")
    print("-" * 40)
    print(f"  Total files {label:<9}: {total}")
    print(f"  Skipped              : {summary['skipped']}")
    print(f"  Errors               : {summary['errors']}")
    print(line)


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    dry_run = "--dry-run" in sys.argv

    target = Path(args[0]).expanduser() if args else Path.home() / "Downloads"

    if not target.is_dir():
        log.error("Folder not found: %s", target)
        sys.exit(1)

    log.info("Organizing: %s%s", target, "  (dry run)" if dry_run else "")
    summary = organize_directory(target, dry_run)
    print_summary(summary, dry_run)


if __name__ == "__main__":
    main()
