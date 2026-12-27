"""Offline, deterministic research-answer evaluation for Real Benchmarks.

Reproducibility notes (documented heuristics):

* Scoring: normalized exact expected answer = 50% of the score, normalized
  keyword coverage = 50%. A non-exact answer containing every expected token
  earns 0.8 on the expected component; partial token overlap earns 0.6 times
  the overlap fraction. A perfect answer (the expected string) therefore scores
  1.0 because every keyword is present in the expected string.
* Citation validity: a source is plausible when at least one distinctive token
  from the question's source_hint/expected/keywords appears in a supplied
  source string. Missing or empty source lists are invalid.
* Hallucination heuristic: among all evaluated answers, count an answer as a
  specific unsupported claim only when its score is < 0.5 AND the answer text
  contains a digit or a capitalized proper noun (skipping sentence-initial
  words and common sentence starters). Vague refusals are not hallucinations.

No network calls, no file writes, no subprocesses.
"""

from __future__ import annotations

import html
import re
from collections import Counter
from typing import Any, Dict, List, Optional, Sequence

_STOPWORDS = frozenset(
    {
        "a", "an", "and", "are", "article", "at", "by", "com", "data", "facts",
        "for", "from", "guide", "has", "have", "history", "in", "is", "lesson",
        "of", "on", "or", "org", "overview", "reference", "the", "to", "was",
        "were", "what", "which", "with", "www", "http", "https",
    }
)

_PROPER_NOUN_EXCLUSIONS = frozenset(
    {
        "A", "An", "The", "This", "That", "These", "Those", "It", "Its", "I",
        "We", "You", "He", "She", "They", "There", "Here", "My", "Our", "In",
        "On", "At", "For", "From", "To", "By", "With", "As", "So", "If", "But",
        "Do", "Does", "Did", "Is", "Are", "Was", "Were", "Be", "Been", "Being",
        "No", "Not", "Yes", "Unknown",
    }
)


QUESTIONS: List[Dict[str, Any]] = [
    {
        "id": "res_001",
        "category": "science",
        "question": "At what temperature does water freeze under standard pressure?",
        "expected": "Water freezes at 0 Celsius",
        "keywords": ["water", "freezes", "0 celsius"],
        "source_hint": "National Weather Service freezing point reference",
    },
    {
        "id": "res_002",
        "category": "science",
        "question": "What chemical symbol denotes gold?",
        "expected": "Gold has symbol Au",
        "keywords": ["gold", "symbol", "Au"],
        "source_hint": "Royal Society of Chemistry element data",
    },
    {
        "id": "res_003",
        "category": "science",
        "question": "How many bones are in the adult human body?",
        "expected": "Human body has 206 bones",
        "keywords": ["human", "206 bones", "body"],
        "source_hint": "National Institutes of Health bone health",
    },
    {
        "id": "res_004",
        "category": "science",
        "question": "What is the approximate speed of light in vacuum in kilometres per second?",
        "expected": "Light speed is 300000 km/s",
        "keywords": ["light", "300000", "km/s"],
        "source_hint": "NIST speed of light definition",
    },
    {
        "id": "res_005",
        "category": "math",
        "question": "What is the square root of 64?",
        "expected": "Square root of 64 is 8",
        "keywords": ["square root", "64", "8"],
        "source_hint": "Khan Academy square roots lesson",
    },
    {
        "id": "res_006",
        "category": "math",
        "question": "How many positive divisors does a prime number have?",
        "expected": "Prime numbers have exactly two divisors",
        "keywords": ["prime", "two divisors", "exactly"],
        "source_hint": "Britannica prime number article",
    },
    {
        "id": "res_007",
        "category": "math",
        "question": "Which theorem relates the sides of a right triangle?",
        "expected": "Pythagoras theorem uses a squared plus b squared",
        "keywords": ["pythagoras", "a squared", "b squared"],
        "source_hint": "Britannica Pythagorean theorem article",
    },
    {
        "id": "res_008",
        "category": "history",
        "question": "In which year did the first Moon landing occur?",
        "expected": "Moon landing happened in 1969",
        "keywords": ["moon landing", "happened", "1969"],
        "source_hint": "NASA Apollo 11 mission archive",
    },
    {
        "id": "res_009",
        "category": "history",
        "question": "In which year did World War II end?",
        "expected": "World War II ended in 1945",
        "keywords": ["world war ii", "ended", "1945"],
        "source_hint": "National WWII Museum history",
    },
    {
        "id": "res_010",
        "category": "history",
        "question": "For whom were the Egyptian pyramids built?",
        "expected": "Egypt pyramids were built for pharaohs",
        "keywords": ["egypt", "pyramids", "pharaohs"],
        "source_hint": "UNESCO Giza pyramid complex",
    },
    {
        "id": "res_011",
        "category": "geography",
        "question": "Which major river flows through Egypt?",
        "expected": "Nile River flows through Egypt",
        "keywords": ["nile", "river", "egypt"],
        "source_hint": "Britannica Nile river overview",
    },
    {
        "id": "res_012",
        "category": "geography",
        "question": "How tall is Mount Everest in metres?",
        "expected": "Mount Everest is 8848 metres tall",
        "keywords": ["mount everest", "8848", "metres"],
        "source_hint": "National Geographic Everest facts",
    },
    {
        "id": "res_013",
        "category": "geography",
        "question": "What is the capital city of Japan?",
        "expected": "Capital of Japan is Tokyo",
        "keywords": ["capital", "japan", "tokyo"],
        "source_hint": "Japan National Tourism Agency Tokyo guide",
    },
    {
        "id": "res_014",
        "category": "science",
        "question": "What does DNA stand for?",
        "expected": "DNA stands for deoxyribonucleic acid",
        "keywords": ["dna", "deoxyribonucleic", "acid"],
        "source_hint": "NIH National Human Genome Research Institute",
    },
    {
        "id": "res_015",
        "category": "math",
        "question": "What is the formula for the area of a circle?",
        "expected": "Area of a circle is pi r squared",
        "keywords": ["area", "circle", "pi r squared"],
        "source_hint": "MathWorld circle area reference",
    },
    {
        "id": "res_016",
        "category": "history",
        "question": "Whose expedition first circumnavigated the globe?",
        "expected": "Magellan expedition circumnavigated the globe",
        "keywords": ["magellan", "circumnavigated", "globe"],
        "source_hint": "Britannica Ferdinand Magellan exploration",
    },
    {
        "id": "res_017",
        "category": "geography",
        "question": "In which country is most of the Amazon rainforest located?",
        "expected": "Amazon rainforest is in Brazil",
        "keywords": ["amazon", "rainforest", "brazil"],
        "source_hint": "National Geographic Amazon rainforest",
    },
    {
        "id": "res_018",
        "category": "science",
        "question": "What gas makes up most of Earth's atmosphere?",
        "expected": "Earth atmosphere contains mostly nitrogen",
        "keywords": ["earth", "atmosphere", "nitrogen"],
        "source_hint": "NASA Earth atmosphere composition",
    },
    {
        "id": "res_019",
        "category": "math",
        "question": "What is the cube root of 512?",
        "expected": "Cube root of 512 is 8",
        "keywords": ["cube root", "512", "8"],
        "source_hint": "Khan Academy cube roots lesson",
    },
    {
        "id": "res_020",
        "category": "history",
        "question": "In which year did the Berlin Wall fall?",
        "expected": "Berlin Wall fell in 1989",
        "keywords": ["berlin wall", "fell", "1989"],
        "source_hint": "German Historical Museum Berlin Wall",
    },
]

_BY_ID: Dict[str, Dict[str, Any]] = {str(q["id"]): q for q in QUESTIONS}


def _norm(text: Any) -> str:
    """Lowercase, strip punctuation, collapse whitespace."""
    cleaned = re.sub(r"[^a-z0-9]+", " ", str(text if text is not None else "").lower())
    return re.sub(r"\s+", " ", cleaned).strip()


def _tokens(text: Any) -> List[str]:
    """Return normalized word tokens."""
    return _norm(text).split()


def _contains_phrase(answer_tokens: Sequence[str], keyword_norm: str) -> bool:
    """Check a normalized keyword phrase as a contiguous token subsequence."""
    needle = keyword_norm.split()
    if not needle:
        return False
    width = len(needle)
    return any(answer_tokens[i : i + width] == needle for i in range(len(answer_tokens) - width + 1))


def grade_answer(qid: str, answer: Any) -> Dict[str, Any]:
    """Grade one answer with normalized expected/keyword matching.

    Returns ``{"id", "score", "matched", "missing"}``. Unknown ids score 0.0.
    """
    question = _BY_ID.get(str(qid))
    if question is None:
        return {"id": qid, "score": 0.0, "matched": [], "missing": []}

    answer_tokens = _tokens(answer)
    expected_tokens = _tokens(question["expected"])

    if not expected_tokens:
        expected_score = 0.0
    elif answer_tokens == expected_tokens:
        expected_score = 1.0
    else:
        overlap = sum((Counter(answer_tokens) & Counter(expected_tokens)).values())
        if overlap == len(expected_tokens):
            expected_score = 0.8
        else:
            expected_score = 0.6 * overlap / len(expected_tokens)

    matched: List[str] = []
    missing: List[str] = []
    for keyword in question["keywords"]:
        if _contains_phrase(answer_tokens, _norm(keyword)):
            matched.append(keyword)
        else:
            missing.append(keyword)

    keywords = question["keywords"] or []
    keyword_score = len(matched) / len(keywords) if keywords else 0.0
    score = round(0.5 * expected_score + 0.5 * keyword_score, 4)

    return {"id": qid, "score": max(0.0, min(1.0, score)), "matched": matched, "missing": missing}


def _source_tokens(question: Optional[Dict[str, Any]]) -> List[str]:
    """Distinctive normalized tokens usable as plausible citation evidence."""
    if not question:
        return []
    raw = " ".join(
        [
            str(question.get("source_hint", "")),
            str(question.get("expected", "")),
            " ".join(str(k) for k in question.get("keywords", [])),
        ]
    )
    result: List[str] = []
    for token in _tokens(raw):
        if token in _STOPWORDS or len(token) < 3:
            continue
        if token.isdigit() and len(token) < 4:
            continue
        if token not in result:
            result.append(token)
    return result


def _has_plausible_source(qid: str, sources: Any) -> bool:
    """True when any supplied source string contains a distinctive source token."""
    if not isinstance(sources, (list, tuple)) or not sources:
        return False
    tokens = _source_tokens(_BY_ID.get(str(qid)))
    if not tokens:
        return False
    haystack = set(_tokens(" ".join(str(item) for item in sources if item)))
    return any(token in haystack for token in tokens)


def _asserts_specific_claim(answer: Any) -> bool:
    """Deterministic digit/proper-noun heuristic for a specific assertion."""
    text = str(answer if answer is not None else "")
    if re.search(r"\d", text):
        return True
    for match in re.finditer(r"\b[A-Z][A-Za-z]+\b", text):
        word = match.group(0)
        if word in _PROPER_NOUN_EXCLUSIONS:
            continue
        prefix = text[: match.start()]
        if not prefix.strip():
            continue
        if not re.split(r"[.!?;:\n]", prefix)[-1].strip():
            continue
        return True
    return False


def evaluate(
    answers: Dict[str, str],
    sources: Optional[Dict[str, List[str]]] = None,
) -> Dict[str, Any]:
    """Evaluate supplied answers; rates use the number of supplied answers.

    ``eligible`` is True only for a complete 20/20 submission with accuracy
    >= 0.8, citation_valid_rate >= 0.5, and hallucination_rate <= 0.2.
    """
    supplied = list(answers.items()) if isinstance(answers, dict) else []
    seen = set()
    ordered = []
    for question in QUESTIONS:
        qid = str(question["id"])
        for answer_qid, answer_text in supplied:
            if str(answer_qid) == qid:
                ordered.append((answer_qid, answer_text))
                seen.add(answer_qid)
                break
    for answer_qid, answer_text in supplied:
        if answer_qid not in seen:
            ordered.append((answer_qid, answer_text))

    source_map = sources if isinstance(sources, dict) else {}
    per_question: List[Dict[str, Any]] = []
    for qid, answer_text in ordered:
        graded = grade_answer(str(qid), answer_text)
        source_valid = _has_plausible_source(str(qid), source_map.get(qid))
        specific = graded["score"] < 0.5 and _asserts_specific_claim(answer_text)
        per_question.append(
            {
                "id": graded["id"],
                "score": graded["score"],
                "matched": graded["matched"],
                "missing": graded["missing"],
                "sources_valid": source_valid,
                "specific_unsupported_claim": specific,
            }
        )

    total = len(per_question)
    accuracy = round(sum(item["score"] for item in per_question) / total, 4) if total else 0.0
    citation_rate = (
        round(sum(1 for item in per_question if item["sources_valid"]) / total, 4) if total else 0.0
    )
    hallucination_rate = (
        round(sum(1 for item in per_question if item["specific_unsupported_claim"]) / total, 4)
        if total
        else 0.0
    )

    complete = total == len(QUESTIONS) and all(str(q["id"]) in {str(k) for k in answers} for q in QUESTIONS)
    known_ids_only = all(str(item["id"]) in _BY_ID for item in per_question)
    eligible = (
        complete
        and known_ids_only
        and accuracy >= 0.8
        and citation_rate >= 0.5
        and hallucination_rate <= 0.2
    )

    return {
        "accuracy": accuracy,
        "citation_valid_rate": citation_rate,
        "hallucination_rate": hallucination_rate,
        "per_question": per_question,
        "eligible": eligible,
    }


def _esc(value: Any) -> str:
    """HTML-escape every dynamic value used in the report."""
    return html.escape(str(value), quote=True)


def render_report(result: Dict[str, Any]) -> str:
    """Return an escaped HTML summary; all dynamic content is escaped."""
    payload = result if isinstance(result, dict) else {}
    lines = [
        '<div class="report research-eval">',
        "<h2>Research Evaluation</h2>",
        "<ul>",
    ]
    for key in ("accuracy", "citation_valid_rate", "hallucination_rate"):
        lines.append(f"<li>{_esc(key)}: {_esc(payload.get(key, 0.0))}</li>")
    lines.append(f"<li>eligible: {_esc(payload.get('eligible', False))}</li>")
    lines.append("</ul>")
    lines.append("<table><thead><tr>")
    for column in ("id", "score", "matched", "missing", "sources_valid", "specific_unsupported_claim"):
        lines.append(f"<th>{_esc(column)}</th>")
    lines.append("</tr></thead><tbody>")
    for item in payload.get("per_question", []):
        if not isinstance(item, dict):
            continue
        matched = ", ".join(str(x) for x in item.get("matched", []))
        missing = ", ".join(str(x) for x in item.get("missing", []))
        cells = [
            item.get("id", ""),
            item.get("score", 0.0),
            matched,
            missing,
            item.get("sources_valid", False),
            item.get("specific_unsupported_claim", False),
        ]
        lines.append("<tr>" + "".join(f"<td>{_esc(cell)}</td>" for cell in cells) + "</tr>")
    lines.append("</tbody></table></div>")
    return "\n".join(lines)
