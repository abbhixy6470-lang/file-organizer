# File Organizer

Sorts the files in a folder into subfolders by file type (images, documents, videos, audio, archives, code, etc.).

## Features

- Groups files by type into folders like `Images/`, `Documents/`, `Videos/`
- Dry-run mode by default so you can preview before making changes
- `--copy` to copy files instead of moving them
- Handles name collisions automatically

## Usage

```bash
# preview what would happen (default, safe)
python file_organizer.py Downloads

# actually move files into folders
python file_organizer.py Downloads --apply

# copy into folders instead of moving
python file_organizer.py Downloads --apply --copy
```

## Requirements

Python 3.9+ (standard library only — no pip install needed).