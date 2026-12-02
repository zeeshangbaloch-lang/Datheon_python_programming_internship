"""
make_test_files.py - creates a 'practice2' folder with empty dummy files
(with correct extensions) so you can test organizer.py.

Run:  python make_test_files.py
Then: python organizer.py practice2
"""

from pathlib import Path

folder = Path("practice2")
folder.mkdir(exist_ok=True)

names = [
    "app.py", "backup.zip", "holiday.png", "image.jpg",
    "movie.mp4", "Resume.pdf", "notes.txt", "mystery.xyz",
]

for name in names:
    (folder / name).touch()  # creates an empty file

print(f"Created {len(names)} test files in: {folder.resolve()}")
