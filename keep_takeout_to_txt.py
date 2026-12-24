"""Merge all Google Keep notes from a Google Takeout zip into one text file.

Usage: python keep_takeout_to_txt.py takeout.zip [more_takeout_parts.zip ...]
"""
import json
import sys
import zipfile


def format_note(note):
    lines = [f"=== {note.get('title') or '(no title)'} ==="]
    if note.get("isArchived"):
        lines.append("[archived]")
    if note.get("textContent"):
        lines.append(note["textContent"])
    for item in note.get("listContent", []):
        mark = "x" if item.get("isChecked") else " "
        lines.append(f"[{mark}] {item.get('text', '')}")
    return "\n".join(lines)


def main(paths):
    notes = []
    for path in paths:
        with zipfile.ZipFile(path) as archive:
            for name in archive.namelist():
                if "Keep/" not in name or not name.endswith(".json"):
                    continue
                note = json.loads(archive.read(name).decode("utf-8"))
                if not note.get("isTrashed"):
                    notes.append(note)

    if not notes:
        sys.exit("No Keep notes found. Check that the zip is a Takeout export with Keep selected.")

    notes.sort(key=lambda n: n.get("userEditedTimestampUsec", 0), reverse=True)
    with open("keep_notes.txt", "w", encoding="utf-8") as out:
        out.write("\n\n".join(format_note(n) for n in notes) + "\n")
    print(f"Saved {len(notes)} notes to keep_notes.txt")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])