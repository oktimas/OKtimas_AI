# -*- coding: utf-8 -*-
"""Write a tiny, valid PDF fixture for the pdfplumber bridge tests.

No external library is used: the file is assembled byte by byte with a correct
xref table, so `pdfplumber`/`pdfminer.six` can parse it like any other PDF.

    python scripts/make_pdf_fixture.py [--out tests/data/minimal.pdf]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = ROOT / "tests" / "data" / "minimal.pdf"

LINES = ("OKTIMAS PDF probe works",
         "Table  Item      Qty   Price",
         "1      Cement     10   $42.50",
         "2      Steel       3  $120.00")


def build() -> bytes:
    content = ["BT", "/F1 16 Tf", "72 720 Td"]
    for index, line in enumerate(LINES):
        text = line.replace("\\", r"\\").replace("(", r"\(").replace(")", r"\)")
        content.append("(%s) Tj" % text)
        if index != len(LINES) - 1:
            content.append("0 -24 Td")
    content.append("ET")
    stream = "\n".join(content).encode("latin-1")

    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
        b"/Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
        b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    out = bytearray(b"%PDF-1.4\n")
    offsets = []
    for number, body in enumerate(objects, 1):
        offsets.append(len(out))
        out += ("%d 0 obj\n" % number).encode() + body + b"\nendobj\n"
    xref_at = len(out)
    out += ("xref\n0 %d\n" % (len(objects) + 1)).encode()
    out += b"0000000000 65535 f \n"
    for offset in offsets:
        out += ("%010d 00000 n \n" % offset).encode()
    out += ("trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n"
            % (len(objects) + 1, xref_at)).encode()
    return bytes(out)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(DEFAULT))
    args = ap.parse_args()
    path = Path(args.out)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(build())
    print("written: %s (%d bytes)" % (path, path.stat().st_size))
    return 0


if __name__ == "__main__":
    sys.exit(main())
