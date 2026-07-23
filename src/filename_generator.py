from __future__ import annotations

from collections import Counter, defaultdict
import re

# Compound surname patterns are checked only at the END of the full name.
# This prevents a middle name such as "Dela Cruz" from being mistaken for
# the surname in a name like "Vernalyn Dela Cruz Posadas".
THREE_WORD_SURNAME_PREFIXES = {
    ("de", "la"),
    ("de", "las"),
    ("de", "los"),
}

TWO_WORD_SURNAME_PREFIXES = {
    "da",
    "de",
    "del",
    "dela",
    "di",
    "dos",
    "du",
    "la",
    "le",
    "san",
    "sta.",
    "sto.",
    "van",
    "von",
}

WINDOWS_RESERVED_NAMES = {
    "CON", "PRN", "AUX", "NUL",
    *(f"COM{i}" for i in range(1, 10)),
    *(f"LPT{i}" for i in range(1, 10)),
}


def extract_surname(full_name: str) -> str:
    """Extract the surname, preserving recognized compound surnames at the end."""
    parts = full_name.split()
    if not parts:
        raise ValueError("Cannot extract a surname from a blank name.")

    lowered = [part.casefold() for part in parts]

    if len(parts) >= 3 and tuple(lowered[-3:-1]) in THREE_WORD_SURNAME_PREFIXES:
        return " ".join(parts[-3:])

    if len(parts) >= 2 and lowered[-2] in TWO_WORD_SURNAME_PREFIXES:
        return " ".join(parts[-2:])

    return parts[-1]


def extract_first_name(full_name: str) -> str:
    """Return the first written given-name token for duplicate filenames."""
    parts = full_name.split()
    if not parts:
        raise ValueError("Cannot extract a first name from a blank name.")
    if len(parts) >= 2 and parts[0].casefold().rstrip(".") == "ma":
        return f"{parts[0]} {parts[1]}"
    return parts[0]


def sanitize_filename_component(value: str) -> str:
    """Make text safe for use as a Windows filename component."""
    value = re.sub(r'[<>:"/\\|?*]', "-", value)
    value = re.sub(r"\s+", " ", value).strip(" .")
    if not value:
        value = "Unnamed"
    if value.upper() in WINDOWS_RESERVED_NAMES:
        value = f"_{value}"
    return value


def generate_pdf_filenames(names: list[str]) -> list[str]:
    """
    Generate one PDF filename per name.

    Rules:
    - Unique surname: ``Surname.pdf``
    - Repeated surname: ``Surname - First.pdf``
    - Still duplicated: append ``(2)``, ``(3)``, etc.
    """
    surnames = [extract_surname(name) for name in names]
    surname_counts = Counter(surname.casefold() for surname in surnames)
    used: defaultdict[str, int] = defaultdict(int)
    filenames: list[str] = []

    for full_name, surname in zip(names, surnames):
        if surname_counts[surname.casefold()] > 1:
            stem = f"{surname} - {extract_first_name(full_name)}"
        else:
            stem = surname

        stem = sanitize_filename_component(stem)
        key = stem.casefold()
        used[key] += 1
        suffix = f" ({used[key]})" if used[key] > 1 else ""
        filenames.append(f"{stem}{suffix}.pdf")

    return filenames
