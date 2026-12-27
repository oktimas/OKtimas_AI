"""Education platforms catalog for OKTIMAS.
Catalog/knowledge integration for the largest open education platforms:
Khan Academy org, H5P, Adapt Learning, Moodle, Canvas LMS, Open edX,
Scratch GUI, Blockly, Code.org, OATutor, Khan Perseus, Free Programming Books.

Integrated capabilities:
  - list_platforms — catalog with role + license + URL
  - find_platform — fuzzy search by name or keyword
  - recommend_stack — suggest platform set for a learning goal
  - register_capability — register in OKTIMAS registry
  - get_info — discovery metadata

License: catalog of references only (originals keep their own licenses).
"""

from __future__ import annotations

import difflib
import logging
from typing import Any, Dict, List, Optional

_logger = logging.getLogger("oktimas.edu_catalog")

PLATFORMS: Dict[str, Dict[str, str]] = {
    "khan-academy-org": {"role": "Nonprofit education org (content, exercises)", "license": "Various (CC where noted)", "url": "https://github.com/Khan"},
    "khan-perseus": {"role": "Khan Academy exercise/question framework", "license": "MIT", "url": "https://github.com/Khan/perseus"},
    "oatutor": {"role": "Open adaptive tutor with hint generation", "license": "MIT", "url": "https://github.com/CAHLR/OATutor"},
    "h5p": {"role": "Interactive HTML5 content authoring", "license": "MIT / GPL", "url": "https://github.com/h5p/h5p-php-library"},
    "adapt-learning": {"role": "Responsive eLearning authoring framework", "license": "GPL", "url": "https://github.com/adaptlearning/adapt_framework"},
    "moodle": {"role": "Full open-source LMS", "license": "GPL", "url": "https://github.com/moodle/moodle"},
    "canvas-lms": {"role": "Enterprise open LMS", "license": "AGPL", "url": "https://github.com/instructure/canvas-lms"},
    "open-edx": {"role": "MOOC platform (edx-platform)", "license": "AGPL", "url": "https://github.com/openedx/edx-platform"},
    "scratch-gui": {"role": "Visual block programming for kids", "license": "BSD-3", "url": "https://github.com/scratchfoundation/scratch-gui"},
    "blockly": {"role": "Google block-based programming library", "license": "Apache-2.0", "url": "https://github.com/google/blockly"},
    "code-dot-org": {"role": "CS curriculum platform (Code.org)", "license": "MIT (portions)", "url": "https://github.com/code-dot-org/code-dot-org"},
    "free-programming-books": {"role": "Curated free learning resources", "license": "CC-BY", "url": "https://github.com/EbookFoundation/free-programming-books"},
}

# learning goal -> recommended platform keys
STACKS = {
    "k12-math": ["khan-academy-org", "khan-perseus", "oatutor"],
    "interactive-content": ["h5p", "adapt-learning", "blockly"],
    "full-lms": ["moodle", "canvas-lms", "open-edx"],
    "kids-coding": ["scratch-gui", "blockly", "code-dot-org"],
    "self-study": ["free-programming-books", "oatutor"],
}


def list_platforms() -> Dict[str, Dict[str, str]]:
    return {k: dict(v) for k, v in PLATFORMS.items()}


def find_platform(query: str) -> List[Dict[str, Any]]:
    """Fuzzy-match a platform by name or role keyword."""
    q = (query or "").lower()
    names = list(PLATFORMS)
    close = difflib.get_close_matches(q, names, n=3, cutoff=0.4)
    matches = []
    for name in close:
        p = dict(PLATFORMS[name])
        p["key"] = name
        matches.append(p)
    if not matches:
        for name, p in PLATFORMS.items():
            if q in name or q in p["role"].lower():
                m = dict(p)
                m["key"] = name
                matches.append(m)
    return matches


def recommend_stack(goal: str) -> List[Dict[str, str]]:
    keys = STACKS.get(goal, [])
    return [{"key": k, **PLATFORMS[k]} for k in keys if k in PLATFORMS]


def register_capability() -> Dict[str, Any]:
    return {
        "name": "education_platforms",
        "capabilities": ["list_platforms", "find_platform", "recommend_stack"],
        "available": True,
        "platforms": len(PLATFORMS),
        "license": "references only",
    }


def get_info() -> Dict[str, Any]:
    return {"module": "brain.edu_catalog", "available": True}
