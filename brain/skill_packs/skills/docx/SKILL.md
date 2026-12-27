---
name: docx
description: "Professional Word documents: create from structured blocks, extract text, find/replace preserving runs, add tables, headers, page numbers, and comments. Use for resumes, reports, contracts, and any .docx deliverable."
keywords: [docx, word, resume, report, contract, document, letter, cv, table, heading, comment, track]
allowed-tools: [docx, documents, files]
---

# DOCX Playbook

## Creating
1. Collect facts first; never invent dates, employers, or metrics.
2. Build with a block list: heading / paragraph / bullet / table / pagebreak.
3. One page for resumes: name (18pt bold), contact line, sections in this order — Summary, Experience, Education, Skills, Projects.
4. Body text 10.5-11pt, headings 13-14pt, margins 0.7-1 inch, bullet lists for achievements.

## Editing
- Use `docx op=replace` for text swaps; it rewrites runs in place so formatting survives.
- For third-party contracts use redline discipline: preserve original wording, add a clearly labelled revision list instead of silent edits.
- Add comments with `docx op=comment` when reviewing someone else's document.

## Quality gates
1. After writing, `docx op=text` the output and confirm every required section exists.
2. No placeholder text like TODO, [Company], or lorem ipsum in a delivered file.
3. Numbers must be internally consistent (dates ascending, totals match).
4. Report output path and paragraph/table count.
