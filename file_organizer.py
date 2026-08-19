#!/usr/bin/env python3
"""File Organizer - sorts files in a folder into subfolders by file type."""

import argparse
import os
import shutil
from collections import defaultdict

EXTENSION_GROUPS = {
    "Images":   {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".ico", ".tiff"},
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".md", ".xls", ".xlsx", ".ppt", ".pptx", ".odt", ".rtf", ".csv"},
    "Videos":   {".mp4", ".mkv", ".avi", ".mov", ".wmv", ".flv", ".webm", ".m4v"},
    "Audio":    {".mp3", ".wav", ".ogg", ".m4a", ".aac", ".flac", ".wma"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz"},
    "Code":     {".py", ".js", ".ts", ".java", ".c", ".cpp", ".h", ".html", ".css", ".json", ".xml", ".sh", ".sql"},
    "Executables": {".exe", ".msi", ".bat", ".cmd", ".app", ".deb", ".apk"},
}


def group_for(filename: str) -> str:
    ext = os.path.splitext(filename)[1].lower()
    for group, exts in EXTENSION_GROUPS.items():
        if ext in exts:
            return group
    return "Others" if ext else "No-Extension"


def dry_run_sizes(target_dir: str) -> dict:
    counts, sizes = defaultdict(int), defaultdict(int)
    for entry in os.scandir(target_dir):
        if entry.is_dir():
            continue
        group = group_for(entry.name)
        counts[group] += 1
        sizes[group] += entry.stat().st_size
    return counts, sizes


def organize(target_dir: str, apply: bool, move: bool) -> int:
    moved = 0
    for entry in os.scandir(target_dir):
        if entry.is_dir():
            continue
        group = group_for(entry.name)
        dest_dir = os.path.join(target_dir, group)
        src = entry.path
        dest = os.path.join(dest_dir, entry.name)
        if apply:
            os.makedirs(dest_dir, exist_ok=True)
            if entry.name in os.listdir(dest_dir):
                base, ext = os.path.splitext(entry.name)
                dest = os.path.join(dest_dir, f"{base}_1{ext}")
            fn = shutil.move if move else shutil.copy2
            fn(src, dest)
            status = "moved" if move else "copied"
        else:
            status = "would move"
        print(f"  {status:>10}  {entry.name:40} -> {group}")
        moved += 1
    return moved


def main() -> None:
    parser = argparse.ArgumentParser(description="Organize files into folders by type.")
    parser.add_argument("dir", nargs="?", default=".", help="folder to organize (default: current dir)")
    parser.add_argument("--copy", action="store_true", help="copy instead of moving original files")
    parser.add_argument("--apply", action="store_true", help="actually move/copy files (default is dry-run)")
    args = parser.parse_args()

    target_dir = os.path.abspath(args.dir)
    if not os.path.isdir(target_dir):
        parser.error(f"directory not found: {args.dir}")

    print(f"Scanning: {target_dir}\n")
    counts, sizes = dry_run_sizes(target_dir)

    if not counts:
        print("No files to organize.")
        return

    width = max(len(g) for g in counts)
    print("Current breakdown:")
    for group in sorted(counts):
        print(f"  {group:<{width}}  {counts[group]:>6} files   {human_size(sizes[group])}")
    print()

    if not args.apply:
        print("DRY RUN - use --apply to actually organize files.\n")

    moved = organize(target_dir, args.apply, move=not args.copy)
    print(f"\n{summary_message(moved, args)}")


def human_size(num: float) -> str:
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if num < 1024 or unit == "TB":
            return f"{num:.1f} {unit}" if unit != "B" else f"{int(num)} B"
        num /= 1024
    return f"{num:.1f} B"


def summary_message(moved: int, args: argparse.Namespace) -> str:
    if moved == 0:
        return "Nothing to do."
    verb = "copied" if args.copy else "moved"
    return f"Done: {moved} files {verb}. Folders created in {args.dir}."


if __name__ == "__main__":
    main()