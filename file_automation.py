import argparse
import json
import shutil
from datetime import datetime
from pathlib import Path

CATEGORIES = {
    "Contracts": {".doc", ".docx"},
    "Evidence": {".jpg", ".jpeg", ".png"},
    "Filings": {".pdf"},
    "Correspondence": {".txt", ".eml"},
}
LOG_NAME = "sort_log.txt"


def category_for(path: Path) -> str:
    extension = path.suffix.lower()
    for category, extensions in CATEGORIES.items():
        if extension in extensions:
            return category
    return "Other"


def available_destination(folder: Path, filename: str) -> Path:
    destination = folder / filename
    if not destination.exists():
        return destination

    source = Path(filename)
    counter = 1
    while True:
        destination = folder / f"{source.stem}_{counter}{source.suffix}"
        if not destination.exists():
            return destination
        counter += 1


def organize_folder(folder: Path, *, dry_run: bool = True) -> list[tuple[Path, Path]]:
    source_folder = Path(folder).expanduser().resolve()
    if not source_folder.is_dir():
        raise ValueError(f"Target folder does not exist or is not a directory: {source_folder}")

    log_path = source_folder / LOG_NAME
    if not dry_run and log_path.exists() and not log_path.is_file():
        raise ValueError(f"The log path is not a file: {log_path}")

    actions = []
    files = sorted(source_folder.iterdir(), key=lambda path: path.name.casefold())
    for file_path in files:
        if not file_path.is_file() or file_path.name == LOG_NAME:
            continue

        category_folder = source_folder / category_for(file_path)
        destination = available_destination(category_folder, file_path.name)
        if not dry_run:
            category_folder.mkdir(exist_ok=True)
            shutil.move(str(file_path), str(destination))
            record = {
                "timestamp": datetime.now().astimezone().isoformat(timespec="seconds"),
                "original_path": str(file_path),
                "destination_path": str(destination),
            }
            with log_path.open("a", encoding="utf-8") as log_file:
                log_file.write(json.dumps(record) + "\n")
        actions.append((file_path, destination))

    return actions


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Sort a folder of law-firm documents by file type."
    )
    parser.add_argument("folder", type=Path, help="Folder containing documents to sort")
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Move files and append each successful move to sort_log.txt",
    )
    args = parser.parse_args()

    try:
        actions = organize_folder(args.folder, dry_run=not args.apply)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Error: {error}\n")

    for original, destination in actions:
        verb = "Moved" if args.apply else "Would move"
        print(f"{verb}: {original} -> {destination}")

    if args.apply:
        print(f"Sorted {len(actions)} file(s). Log: {args.folder.expanduser().resolve() / LOG_NAME}")
    else:
        print(f"Dry run complete: {len(actions)} file(s) would be moved. Use --apply to sort them.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
