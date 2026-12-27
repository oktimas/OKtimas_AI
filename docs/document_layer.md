# Document Intelligence Layer v1.0 — repos #61-80

`brain/document_layer.py` — ek hi coherent layer jo 20 document / PDF / office
repos ko native, working capability mein badalti hai. Ye "memory bridge" nahi
hai: har op asli engine se chalta hai, asli file likhta hai, aur jahan engine
machine par nahi hai wahan **saaf `engine_missing`** deta hai — silent fake
answer kabhi nahi.

Upstream provenance + license matrix: `external/document_stack/ORIGIN.md`.
Koi upstream source vendored nahi hua — installed Python packages import hote
hain, CLIs separate process mein chalte hain, services sirf HTTP adapter hain.

## Repos (20)

| # | Repo | License | Kind | Is layer mein |
|---|---|---|---|---|
| 61 | tiktoken | MIT | python | `count` / `encode` / `decode` |
| 62 | SentencePiece | Apache-2.0 | python | `sp` / `sp_info` (local `.model`) |
| 63 | PyMuPDF | **AGPL-3.0** | python | optional read/render — **default OFF** |
| 64 | pdfplumber | MIT | python | `text` default, `layout`, `tables` |
| 65 | pypdf | BSD-3-Clause | python | read + merge/split/rotate/crypt/meta |
| 66 | pdfminer.six | MIT | python | text fallback |
| 67 | Camelot | MIT | python | `tables` (needs ghostscript) |
| 68 | tabula-py | MIT | python | `tables` (needs Java) |
| 69 | pdf.js | Apache-2.0 | node | `pdfjs` text via `node_modules/pdfjs-dist` (+ `@napi-rs/canvas`) |
| 70 | pdfcpu | Apache-2.0 | CLI | `pdfcpu` validate/optimize/merge/split/rotate |
| 71 | QPDF | Apache-2.0 | CLI | `qpdf` check/repair/linearize/encrypt/extract/compress |
| 72 | OCRmyPDF | MPL-2.0 | CLI | `ocr` (needs tesseract + ocrmypdf CLI) |
| 73 | Stirling-PDF | MIT | service | `stirling health/merge` (HTTP, gated) |
| 74 | Gotenberg | MIT | service | `gotenberg office/html` (HTTP, gated) |
| 75 | WeasyPrint | BSD-3-Clause | python | `html2pdf` (needs GTK/Pango) |
| 76 | Pandoc | GPL-2.0-or-later | CLI | `convert` jab installed ho |
| 77 | python-docx | MIT | python | `docx_read` / `docx_write` / `docx2md` |
| 78 | python-pptx | MIT | python | `pptx_read` / `pptx_write` |
| 79 | XlsxWriter | BSD-2-Clause | python | `xlsx_write` (+ openpyxl read) |
| 80 | Mammoth | BSD-2-Clause | python | DOCX -> Markdown (native fallback) |

## Commands (`doc ...` / `document ...` / `pdf ...`)

Master brain route: `^(doc|document|pdf)\b` — `doc qa|ask|summarize|index`
pehle wale DOC QA layer ke paas rehta hai (precedence unchanged). Bare `pdf`
sirf known op + file-looking token par chalta hai, is liye "pdf merge kaise
karun" jaisi natural baat `say`/skill layer tak hi pahunchti hai.

| Command | Kya karta hai |
|---|---|
| `doc check` | layer view: engines ready, out dir, caps, gates |
| `doc engines` | 20-repo engine matrix (installed / off / gated) |
| `doc repos` / `doc repo <slug>` | integration matrix + per-repo detail |
| `doc count <text>` | tiktoken tokens/chars/words/bytes + chars/token |
| `doc encode <text>` / `doc decode <ids>` | token ids <-> text |
| `doc sp <model> <text>` / `doc sp_info <model>` | SentencePiece pieces/vocab |
| `doc text <pdf> [pages]` | text extraction (pypdfium2 -> pdfplumber -> pdfminer -> pypdf) |
| `doc layout <pdf> [pages]` | layout-preserving text (pdfplumber) |
| `doc meta <pdf>` | pages, bytes, encryption, metadata, page sizes |
| `doc pages <pdf>` | per-page chars/words + blank page count |
| `doc outline <pdf>` | bookmarks/outline with page numbers |
| `doc search <pdf> <query> [--regex] [--pages N]` | case-insensitive / regex search + context |
| `doc tables <pdf> [pages] [--engine ...]` | tables (pdfplumber -> Camelot -> tabula) |
| `doc tablecsv <pdf>` | tables -> CSV (Excel formula guard) |
| `doc render <pdf> [page] [dpi]` | page -> PNG (pypdfium2; PyMuPDF gated) |
| `doc merge <a.pdf> <b.pdf> ... [-o out.pdf]` | PDF merge |
| `doc split <pdf> <ranges> [--prefix name]` | groups e.g. `1-2,3-4` |
| `doc extract <pdf> <ranges>` | selected pages -> new PDF |
| `doc rotate <pdf> <deg> [pages]` | 90/180/270 rotation |
| `doc encrypt <pdf> <password>` | AES-256 (pypdf) |
| `doc decrypt <pdf> <password>` | decrypt to clean PDF |
| `doc setmeta <pdf> "k=v,k=v"` | title/author/subject/keywords etc. |
| `doc repair <pdf>` / `doc linearize <pdf>` | qpdf structural repair, else pypdf rewrite |
| `doc ocr <pdf> [lang]` | OCRmyPDF + tesseract text layer |
| `doc html2pdf <file.html>` | WeasyPrint, warna native ReportLab fallback |
| `doc md2pdf <file.md>` / `doc txt2pdf <file.txt>` | markdown/text -> PDF |
| `doc convert <file> <fmt>` | conversion graph (table neeche) |
| `doc docx read\|write\|to-md <file> [json]` | Word read/write/->Markdown |
| `doc pptx read\|write <file> [json]` | PowerPoint read/write |
| `doc xlsx read\|write <file> [json]` | Excel read/write |
| `doc pdfjs <pdf> [pages]` / `doc pdfjs_info` | Mozilla pdf.js node adapter |
| `doc qpdf <op> <pdf>` | check/repair/linearize/encrypt/decrypt/extract/compress |
| `doc pdfcpu <op> <pdf> [pdf2]` | validate/optimize/merge/split/rotate |
| `doc gotenberg office\|html <file>` | HTTP conversion (network gated) |
| `doc stirling health\|merge <file> ...` | Stirling-PDF HTTP (network gated) |

Registry tools: `doc` (same ops, structured params) aur `doc_repos`
(`matrix | engines | info <slug> | json`).

## Conversion graph (native + optional Pandoc)

| Source | Target | Engine |
|---|---|---|
| PDF | txt / md / json | pypdfium2/pdfplumber + native |
| DOCX | pdf / md / html / txt / json | python-docx (+ Mammoth for md) |
| PPTX | txt / md / json / pdf | python-pptx |
| XLSX | csv / json / md | pandas (ya openpyxl fallback) |
| CSV / JSON | xlsx / csv | XlsxWriter |
| MD | html / pdf / docx | markdown/mistune + WeasyPrint/ReportLab |
| TXT | pdf / docx | ReportLab + python-docx |
| DOCX/ODT/RTF/EPUB/HTML/MD/TXT/RST/TEX | docx/odt/rtf/epub/html/md/txt/rst/latex | Pandoc jab installed ho |

## Measured engine matrix (2026-12-08, is machine par)

`doc engines` ne **17/20 READY** dikhaya; 3 jaan-boojh kar gated hain:

| State | Engines |
|---|---|
| READY (17) | tiktoken, SentencePiece, pdfplumber, pypdf, pdfminer.six, Camelot, tabula, pdf.js, pdfcpu, QPDF, OCRmyPDF, Pandoc, WeasyPrint, python-docx, python-pptx, XlsxWriter, Mammoth |
| Gated: AGPL (1) | PyMuPDF — `OKTIMAS_DOC_ALLOW_AGPL=1` ke bagair OFF |
| Gated: network (2) | Stirling-PDF, Gotenberg — URL + `OKTIMAS_DOC_ALLOW_NETWORK=1` ke bagair OFF |

Runtime dependencies is machine par installed + verified: **Ghostscript
10.08.0** (Camelot), **Java 21 JRE** (tabula), **Tesseract 5.4.0**
(OCRmyPDF), **GTK3/Pango** (WeasyPrint), **qpdf 12.4.3**, **pdfcpu 0.16.4**,
**Pandoc 3.14**, **pdf.js 5.4.296 + @napi-rs/canvas**.

Status honest hai: Python package import hona kaafi nahi — `engine_status`
runtime CLI bhi check karta hai aur missing ho to `runtime_missing` field +
`[ghostscript missing]` jaisa note deta hai, jhoota READY nahi.

## Safety model

- **Read:** sirf local files. `scheme://` (http/https/file/ftp) reject.
  Extension allow-list per op. Per-file cap `OKTIMAS_DOC_MAX_MB` (default 200).
  Page cap 2000/op, row cap 2000.
- **Write:** sab output sirf `OKTIMAS_DOC_OUT` ke andar (default
  `brain/data/doc_out`). `..`/absolute paths strip + resolve check; duplicate
  naam `_1` suffix. Source folder kabhi modify nahi hota.
- **AGPL:** PyMuPDF default OFF. `OKTIMAS_DOC_ALLOW_AGPL=1` ke bagair
  `engine=pymupdf` saaf `agpl_gated` deta hai; default renderer pypdfium2.
- **Network:** Gotenberg/Stirling adapters OFF. `OKTIMAS_DOC_ALLOW_NETWORK=1`
  + `OKTIMAS_GOTENBERG_URL` / `OKTIMAS_STIRLING_URL` chahiye. Warna
  `network_blocked` / `engine_missing`.
- **CLI:** `shell=False`, list argv, koi string interpolation nahi. Pandoc
  (GPL) aur OCRmyPDF (MPL) separate process — vendored/linked nahi.
- **Audit:** har write + har error ka redacted row
  (`brain/data/doc_audit.jsonl`, `super_guard.AuditLog`). Password/token
  fields `***` mask hote hain.
- **Tool contract:** `tool_doc` kabhi raise nahi karta — har failure
  `ERROR <code>: <message>` string.
- **CSV export:** `= + - @` se shuru hone wale non-numeric cells par `'`
  prefix (Excel formula injection guard), numbers intact rehte hain.

## Env knobs

| Env | Default | Kya |
|---|---|---|
| `OKTIMAS_DOC_OUT` | `brain/data/doc_out` | sab generated files |
| `OKTIMAS_DOC_MAX_MB` | `200` | per-file size cap |
| `OKTIMAS_DOC_AUDIT_LOG` | `brain/data/doc_audit.jsonl` | audit rows |
| `OKTIMAS_DOC_ALLOW_AGPL` | off | PyMuPDF engine allow |
| `OKTIMAS_DOC_ALLOW_NETWORK` | off | HTTP adapters allow |
| `OKTIMAS_GOTENBERG_URL` | — | e.g. `http://localhost:3000` |
| `OKTIMAS_STIRLING_URL` | — | e.g. `http://localhost:8080` |
| `TIKTOKEN_CACHE_DIR` | library default | BPE cache dir |

## Optional engine install (jab chahiye)

```powershell
pip install pypdfium2 pdfplumber pypdf pdfminer.six reportlab `
            python-docx python-pptx xlsxwriter openpyxl mammoth `
            camelot-py tabula-py ocrmypdf ghostscript
# portable CLIs (user-level, no admin):
# qpdf 12.4.3 / pdfcpu 0.16.4 / Pandoc 3.14
# OCRmyPDF runtime: Tesseract 5.4 installer
# Camelot runtime: Ghostscript 10.08.0 installer
# tabula runtime: Temurin Java 21 JRE
# pdf.js: npm install pdfjs-dist @napi-rs/canvas
# WeasyPrint (Windows): GTK3-Runtime install (Pango/libgobject DLLs)
# Gotenberg / Stirling-PDF: Docker containers, URL env se wire
```

## Python API (selected)

```python
from brain.document_layer import (pdf_text, pdf_meta, pdf_search, pdf_tables,
                                  pdf_merge, pdf_split, pdf_encrypt,
                                  md_to_pdf, docx_write, xlsx_read,
                                  convert_file, tool_doc)

pdf_text("report.pdf", pages="1-3")          # dict: pages/engine/chars
pdf_tables("report.pdf")                     # pdfplumber -> Camelot -> tabula
pdf_merge(["a.pdf", "b.pdf"])                # -> {"out": "...", "pages": 3}
md_to_pdf("notes.md")                        # WeasyPrint ya ReportLab fallback
convert_file("data.xlsx", "csv")             # native graph
tool_doc(op="text", path="report.pdf")       # human string, kabhi raise nahi
```

Failures `DocError(code, message)` raise karte hain (direct API); tool aur
command surface inhe `ERROR <code>: ...` string mein badal dete hain.

## Known limitations (honest)

- **WeasyPrint** ab READY hai (GTK3/Pango installed); GTK hat jaye to
  `html2pdf` native ReportLab fallback deta hai aur note field mein reason
  likhta hai.
- **PDF -> DOCX/PPTX** complex layout native graph mein nahi hai (Pandoc PDF
  read nahi karta). Text extraction + regenerate recommended.
- **DOCX -> PDF** native path HTML ke through jata hai: styling basic hai,
  complex Word layout (columns, floating images) preserve nahi hota. Isi
  kaam ke liye Gotenberg (LibreOffice) best hai — network gated.
- **Camelot/tabula/OCRmyPDF** ke runtime CLI is machine par installed hain;
  kisi doosri machine par missing ho to `engine_status` `runtime_missing`
  report karta hai aur auto chain agla engine try karti hai.
- **OCRmyPDF tessdata:** Windows installer ka `eng.traineddata` corrupt ho
  sakta hai (Program Files non-elevated se replace nahi hota). Layer portable
  `%LOCALAPPDATA%\oktimas_doc_engines\tessdata` prefer karti hai aur
  `TESSDATA_PREFIX` sirf OCR subprocess ko deti hai; `configs/hocr` bhi
  required hai (runtime check `tesseract-data` report karta hai).
- **tabula** borderless text par 0 tables de sakta hai (Java stream mode);
  lined/grid tables par reliably kaam karta hai. Borderless ke liye Camelot
  stream pehle try hota hai.
- **Table false positives:** 1x1 / 1-column text lines ko table nahi maana
  jata (`_table_usable`: >=2 rows + >=2 cols + >=2 filled cells). Is liye
  plain text PDF par honest `count=0` aata hai.
- **Urdu/Arabic shaping** ReportLab fallback mein limited hai (TTF font
  register hota hai, bi-directional shaping full nahi). WeasyPrint/Gotenberg
  behtar result dete hain.
- **PyMuPDF** AGPL hone ki wajah se default off hai — permissive stack
  (pypdfium2/pdfplumber/pypdf) default hai.

## Tests

`tests/test_document_layer.py` — **236 offline deterministic tests**
(tmp-generated PDFs/DOCX/PPTX/XLSX, koi network call nahi). Optional engines
ke liye test dono honest branches verify karta hai (installed ya
`engine_missing` / `runtime_missing`), skip nahi karta.

Coverage: repo/license matrix, safety (URL/size/extension/traversal/CSV
injection), tokenizers, PDF read/search/outline/render, edit + crypto
roundtrip, tables (+ 1x1 false-positive rejection), PDF generation,
DOCX/PPTX/XLSX roundtrips, conversion graph, all adapters' gating, runtime
dependency honesty (ghostscript/Java/tesseract/GTK), tool + dispatcher
surface, audit masking, aur registry/master_brain wiring.

## Files

| File | Kya |
|---|---|
| `brain/document_layer.py` | poora layer (~3,500 lines) |
| `tests/test_document_layer.py` | 236 offline tests |
| `external/document_stack/ORIGIN.md` | 20-license provenance matrix |
| `docs/document_layer.md` | ye doc |
| `brain/tool_registry.py` | `doc` + `doc_repos` entries |
| `brain/master_brain.py` | `doc|document|pdf` route |
