"""
Intelligent file categorization.

Primary: OpenAI API uses the file name to pick the best category.
Fallback: keyword rules, then extension mapping if the API is unavailable,
returns an invalid label, or raises an error.
"""

from __future__ import annotations

from pathlib import Path

from smart_file_intelligence.config import (
    CLASSIFICATION_CATEGORIES,
    DEFAULT_CATEGORY,
    EXTENSION_CATEGORIES,
    KEYWORD_RULES,
    OPENAI_API_KEY,
    OPENAI_MODEL,
)
from smart_file_intelligence.logger import get_logger

logger = get_logger()


def _classify_rule_based(path: Path) -> str:
    """
    Legacy logic: keywords on filename, then extension, then default.

    Used when OpenAI is not configured or fails.
    """
    name_lower = path.name.lower()

    for keywords, category in KEYWORD_RULES:
        if any(kw in name_lower for kw in keywords):
            return category

    ext = path.suffix.lower()
    return EXTENSION_CATEGORIES.get(ext, DEFAULT_CATEGORY)


def _normalize_ai_category(raw: str) -> str | None:
    """Map model output to one of CLASSIFICATION_CATEGORIES (case-insensitive)."""
    cleaned = raw.strip().strip('"').strip("'").strip()
    if not cleaned:
        return None
    for label in CLASSIFICATION_CATEGORIES:
        if label.lower() == cleaned.lower():
            return label
    return None


def _classify_openai_filename(filename: str) -> str | None:
    """
    Ask OpenAI to choose exactly one category from CLASSIFICATION_CATEGORIES.

    Returns None on missing key, network/API errors, or invalid responses.
    """
    if not OPENAI_API_KEY:
        return None

    try:
        from openai import OpenAI
    except ImportError:
        logger.warning("openai package not installed; using rule-based classification.")
        return None

    labels = ", ".join(CLASSIFICATION_CATEGORIES)
    system = (
        "You classify files by filename only. "
        "Reply with exactly one category from the allowed list, no punctuation or explanation."
    )
    user = (
        f"Allowed categories: {labels}.\n"
        f"Filename: {filename}\n"
        "Best category:"
    )

    try:
        client = OpenAI(api_key=OPENAI_API_KEY)
        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            temperature=0,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        )
        text = (response.choices[0].message.content or "").strip()
    except Exception as e:
        logger.warning("OpenAI classification failed for %r: %s", filename, e)
        return None

    normalized = _normalize_ai_category(text)
    if normalized is None:
        logger.warning(
            "OpenAI returned unrecognized category %r for %r; using rule-based fallback.",
            text,
            filename,
        )
        return None

    return normalized


def classify_file(path: Path) -> str:
    """
    Decide which category folder a file belongs in.

    1. Try OpenAI using the file name (basename only).
    2. On failure or missing API key, use keyword rules, then extensions.
    """
    name = path.name

    ai_category = _classify_openai_filename(name)
    if ai_category is not None:
        logger.debug("OpenAI category for %r: %s", name, ai_category)
        return ai_category

    return _classify_rule_based(path)

