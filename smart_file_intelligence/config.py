"""
Configuration for Smart File Intelligence System.

All paths, file-type mappings, and keyword rules live here so behavior
can be changed without editing business logic.
"""

import os
from pathlib import Path

# Project root (directory containing the repo)
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Folder to scan for files (relative to project root)
SOURCE_FOLDER_NAME = "test_folder"
SOURCE_FOLDER = PROJECT_ROOT / SOURCE_FOLDER_NAME

# Logging
LOG_DIR = PROJECT_ROOT / "logs"
LOG_FILE = LOG_DIR / "app.log"

# Web app: temporary upload + organized output per job (Flask)
WEB_UPLOAD_ROOT = PROJECT_ROOT / "web_uploads"

# Map file extensions (lowercase, with dot) to category folder names
EXTENSION_CATEGORIES: dict[str, str] = {
    # Images
    ".png": "Images",
    ".jpg": "Images",
    ".jpeg": "Images",
    ".gif": "Images",
    ".webp": "Images",
    ".bmp": "Images",
    ".svg": "Images",
    # Documents
    ".pdf": "Documents",
    ".doc": "Documents",
    ".docx": "Documents",
    ".txt": "Documents",
    ".rtf": "Documents",
    ".odt": "Documents",
    ".md": "Documents",
    # Spreadsheets
    ".xls": "Spreadsheets",
    ".xlsx": "Spreadsheets",
    ".csv": "Spreadsheets",
    # Presentations
    ".ppt": "Presentations",
    ".pptx": "Presentations",
    # Video
    ".mp4": "Videos",
    ".mkv": "Videos",
    ".avi": "Videos",
    ".mov": "Videos",
    ".webm": "Videos",
    # Audio
    ".mp3": "Audio",
    ".wav": "Audio",
    ".flac": "Audio",
    ".ogg": "Audio",
    # Archives
    ".zip": "Archives",
    ".rar": "Archives",
    ".7z": "Archives",
    ".tar": "Archives",
    ".gz": "Archives",
}

# When no extension rule matches
DEFAULT_CATEGORY = "Misc"

# Keyword-based rules: if any keyword appears in the filename (case-insensitive),
# the file goes to that category. Checked before extension-based classification.
# Format: tuple of (tuple of keywords, category_folder_name)
KEYWORD_RULES: tuple[tuple[tuple[str, ...], str], ...] = (
    (("resume", "cv"), "Career"),
    (("invoice", "bill"), "Finance"),
    (("notes",), "Study"),
)

# Timestamp format used when renaming files (avoids collisions)
TIMESTAMP_FORMAT = "%Y%m%d_%H%M%S"

# --- OpenAI (optional; rule-based fallback if key missing or API errors) ---
# Set OPENAI_API_KEY in your environment. Example (PowerShell): $env:OPENAI_API_KEY="sk-..."
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "").strip()
OPENAI_MODEL = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")

# Exact folder names the model must return (used for validation after API response)
CLASSIFICATION_CATEGORIES: tuple[str, ...] = (
    "Career",
    "Finance",
    "Study",
    "Images",
    "Documents",
    "Spreadsheets",
    "Presentations",
    "Videos",
    "Audio",
    "Archives",
    "Misc",
)

