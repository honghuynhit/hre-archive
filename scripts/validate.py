#!/usr/bin/env python3
"""
validate.py — Kiểm tra tính toàn vẹn của metadata trong content/

Cách dùng:
    python3 scripts/validate.py                          # Validate toàn bộ
    python3 scripts/validate.py content/songs/001-*.json # Validate file cụ thể

Exit code:
    0 = tất cả hợp lệ
    1 = có lỗi
"""

import json
import sys
import re
import os
import glob
from pathlib import Path

REPO_ROOT = Path(__file__).parent.parent
SONGS_DIR = REPO_ROOT / "content" / "songs"
BOOKS_DIR = REPO_ROOT / "content" / "books"

# Topics chuẩn — không cho phép tự bịa thêm
VALID_TOPICS = {
    "praise", "worship", "thanksgiving", "confession", "dedication",
    "christmas", "easter", "pentecost", "harvest-festival", "new-year",
    "salvation", "grace", "faith", "hope", "love", "comfort", "peace",
    "prayer", "holy-spirit", "baptism", "communion",
    "wedding", "funeral", "birthday", "baby-dedication",
    "psalms", "gospels", "parables",
}

VALID_OCCASIONS = {
    "sunday-service", "christmas", "easter", "wedding", "funeral",
    "baptism", "communion", "youth-meeting", "prayer-meeting",
}

VALID_STATUS = {"draft", "published", "archived"}

# Slug phải chỉ có chữ thường, số, gạch ngang
SLUG_PATTERN = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
ID_PATTERN = re.compile(r"^\d{3}$")


class ValidationError(Exception):
    pass


def error(msg, file=None):
    """In lỗi với màu đỏ nếu terminal hỗ trợ"""
    prefix = f"[{file}] " if file else ""
    print(f"\033[91m✗ ERROR: {prefix}{msg}\033[0m", file=sys.stderr)


def warning(msg, file=None):
    prefix = f"[{file}] " if file else ""
    print(f"\033[93m⚠ WARN: {prefix}{msg}\033[0m", file=sys.stderr)


def success(msg):
    print(f"\033[92m✓ {msg}\033[0m")


def validate_common_fields(data, filename):
    """Validate các field chung cho cả song và book"""
    errors = []

    # Required fields
    for field in ["id", "slug", "title", "status", "version"]:
        if field not in data:
            errors.append(f"Missing required field: {field}")

    # ID format
    if "id" in data and not ID_PATTERN.match(str(data["id"])):
        errors.append(f"ID must be 3 digits (e.g. '001'), got: {data['id']}")

    # Slug format
    if "slug" in data and not SLUG_PATTERN.match(data["slug"]):
        errors.append(f"Slug must be lowercase-with-dashes, got: {data['slug']}")

    # Title — phải có ít nhất tiếng Việt hoặc tiếng Anh
    if "title" in data:
        title = data["title"]
        if not isinstance(title, dict):
            errors.append("title must be an object with hre/vi/en keys")
        elif not title.get("vi") and not title.get("en"):
            errors.append("title must have at least 'vi' or 'en' field")

    # Status
    if data.get("status") not in VALID_STATUS:
        errors.append(f"status must be one of {VALID_STATUS}, got: {data.get('status')}")

    # Filename phải khớp với id và slug
    expected_prefix = f"{data.get('id', '')}-{data.get('slug', '')}"
    if not filename.startswith(expected_prefix):
        errors.append(f"Filename '{filename}' doesn't match id-slug: '{expected_prefix}'")

    return errors


def validate_song(data, filepath):
    """Validate một file song"""
    filename = filepath.stem
    errors = validate_common_fields(data, filename)

    # Topics phải nằm trong VALID_TOPICS
    for topic in data.get("topics", []):
        if topic not in VALID_TOPICS:
            errors.append(f"Unknown topic '{topic}'. Valid: {sorted(VALID_TOPICS)}")

    # Occasions
    for occ in data.get("occasions", []):
        if occ not in VALID_OCCASIONS:
            errors.append(f"Unknown occasion '{occ}'. Valid: {sorted(VALID_OCCASIONS)}")

    # Media.audio
    audio = data.get("media", {}).get("audio", {})
    if data.get("status") == "published":
        if not audio.get("url"):
            errors.append("Published song must have media.audio.url")
        if not audio.get("sha256"):
            errors.append("Published song must have media.audio.sha256")
        if not audio.get("duration_seconds"):
            errors.append("Published song must have media.audio.duration_seconds")

    # Lyrics file phải tồn tại
    lyrics_file = filepath.parent / f"{filename}.txt"
    if not lyrics_file.exists():
        errors.append(f"Lyrics file missing: {lyrics_file.name}")
    else:
        # Check lyrics file is UTF-8 and non-empty
        try:
            content = lyrics_file.read_text(encoding="utf-8")
            if len(content.strip()) < 10:
                errors.append("Lyrics file is empty or too short")
        except UnicodeDecodeError:
            errors.append("Lyrics file is not valid UTF-8")

    # Permission file phải tồn tại nếu published
    if data.get("status") == "published":
        perm = data.get("translation", {}).get("permission_file")
        if perm:
            perm_path = REPO_ROOT / perm
            if not perm_path.exists():
                errors.append(f"Permission file not found: {perm}")
        else:
            warning(f"Published song without permission_file", filename)

    return errors


def validate_book(data, filepath):
    """Validate một file book"""
    filename = filepath.stem
    errors = validate_common_fields(data, filename)

    # Media.pdf
    pdf = data.get("media", {}).get("pdf", {})
    if data.get("status") == "published":
        if not pdf.get("url"):
            errors.append("Published book must have media.pdf.url")
        if not pdf.get("pages"):
            errors.append("Published book must have media.pdf.pages")

    return errors


def validate_file(filepath):
    """Validate một file JSON. Trả về list errors."""
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        return [f"Invalid JSON: {e}"]
    except Exception as e:
        return [f"Cannot read file: {e}"]

    # Determine type by location
    if "songs" in str(filepath):
        return validate_song(data, filepath)
    elif "books" in str(filepath):
        return validate_book(data, filepath)
    else:
        return ["File not in content/songs/ or content/books/"]


def main():
    # Tìm files cần validate
    if len(sys.argv) > 1:
        files = [Path(f) for f in sys.argv[1:]]
    else:
        files = list(SONGS_DIR.glob("*.json")) + list(BOOKS_DIR.glob("*.json"))

    if not files:
        print("No JSON files to validate.")
        return 0

    print(f"Validating {len(files)} file(s)...\n")

    total_errors = 0
    for filepath in sorted(files):
        errors = validate_file(filepath)
        if errors:
            for err in errors:
                error(err, filepath.name)
            total_errors += len(errors)
        else:
            success(f"{filepath.name}")

    print()
    if total_errors == 0:
        success(f"All {len(files)} file(s) valid!")
        return 0
    else:
        error(f"Found {total_errors} error(s) in {len(files)} file(s)")
        return 1


if __name__ == "__main__":
    sys.exit(main())
