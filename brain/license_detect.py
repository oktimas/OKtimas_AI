# -*- coding: utf-8 -*-
"""One honest licence classifier for the whole repo (single source of truth).

Why this module exists
    Licence text ko naive regex se classify karna do bar ghalat hua (2026-12-10):
      * MPL-2.0 -> GPL-3.0, kyunki MPL ka §3.3 "GNU General Public License,
        Version 3" ka zikr karta hai.
      * BSD-3-Clause -> BSD-2-Clause, kyunki "Neither the name" clause pehle
        400 characters ke bahar aata hai.
    Ab ek hi jagah logic hai: **title area** (file ka shuru) me licence ka naam
    dekha jata hai, uske baad hi body rules chalti hain. Koi guess nahi: jo
    pehchana na jaye wo `""` return hota hai (caller "unrecognised" likhta hai).

Used by
    * `scripts/batch14_license_check.py` (600-list audit)
    * `scripts/batch14_license_recheck.py` (suspect rows dobara)
    * `scripts/integrate_repo.py` (clone ke LICENSE se card banana)
    * `scripts/fix_card_licenses_from_clones.py` (purane cards sudharna)
"""
from __future__ import annotations

import re

TITLE_CHARS = 700

# License ka naam file ke shuru me hota hai -> sirf title area par match.
TITLE_PATTERNS = [
    ("AGPL-3.0", r"GNU AFFERO GENERAL PUBLIC LICENSE"),
    ("LGPL-3.0", r"GNU LESSER GENERAL PUBLIC LICENSE[\s\S]{0,160}Version 3"),
    ("LGPL-2.1", r"GNU LESSER GENERAL PUBLIC LICENSE[\s\S]{0,160}Version 2\.1"),
    ("GPL-3.0", r"GNU GENERAL PUBLIC LICENSE[\s\S]{0,160}Version 3"),
    ("GPL-2.0", r"GNU GENERAL PUBLIC LICENSE[\s\S]{0,160}Version 2"),
    ("MPL-2.0", r"Mozilla Public License[\s\S]{0,80}(Version\s*)?2\.0"),
    ("Apache-2.0", r"Apache License[\s\S]{0,80}Version 2\.0"),
    ("EPL-2.0", r"Eclipse Public License[\s\S]{0,40}(- )?v? ?2\.0"),
    ("Artistic-2.0", r"The Artistic License 2\.0"),
]

# Title se kuch na mila to body rules (BSD family alag handle hoti hai).
BODY_RULES = [
    ("MIT", r"Permission is hereby granted, free of charge"),
    ("ISC", r"Permission to use, copy, modify, and(\s*or)? distribute this software"),
    ("Unlicense", r"This is free and unencumbered software released into the public domain"),
    ("CC0-1.0", r"CC0 1\.0 Universal"),
    ("CC-BY-4.0", r"Creative Commons Attribution 4\.0"),
]

# Compatibility alias (purane scripts `PATTERNS` import karte the).
PATTERNS = TITLE_PATTERNS + BODY_RULES


def classify(text: str) -> str:
    """SPDX id from licence text, or "" when unknown. Never guesses."""
    if not text:
        return ""
    head = text[:6000]
    title = text[:TITLE_CHARS]
    for spdx, pattern in TITLE_PATTERNS:
        if re.search(pattern, title, re.IGNORECASE):
            return spdx
    if re.search(r"Redistribution and use in source and binary forms", head,
                 re.IGNORECASE):
        return ("BSD-3-Clause" if re.search(r"Neither the name", head, re.IGNORECASE)
                else "BSD-2-Clause")
    for spdx, pattern in BODY_RULES:
        if re.search(pattern, head, re.IGNORECASE):
            return spdx
    return ""


def classify_file(path: str) -> str:
    """Read a licence file (utf-8, errors ignored) and classify it."""
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            return classify(fh.read(12000))
    except OSError:
        return ""


def evidence(text: str, chars: int = 120) -> str:
    """Short, log-safe proof of what the classifier saw."""
    return " ".join((text or "")[:chars].split())
