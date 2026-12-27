# -*- coding: utf-8 -*-
"""Probe 4: candidate rows for array-storage and proptech ops."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main() -> int:
    rows = json.loads((ROOT / "brain" / "data" / "empire_specs.json").read_text(encoding="utf-8"))

    def show(label, filt):
        hits = [r for r in rows if filt(r)]
        print("\n%s: %d" % (label, len(hits)))
        for r in hits[:25]:
            print("   %-40s domain=%-18s list=%s" % (r.get("slug"), r.get("domain"), r.get("list_id")))

    kw_array = ("zarr", "h5py", "hdf5", "tiledb", "tensorstore", "arrow", "parquet",
                "n5", "pyarrow", "blosc", "numcodecs", "array", "memmap", "ndarray",
                "polars", "vaex", "modin", "dask")
    show("list 905 rows matching array-storage keywords",
         lambda r: str(r.get("list_id", "")) == "905"
         and any(k in str(r.get("slug", "")).lower() for k in kw_array))

    kw_prop = ("rent", "propert", "estate", "listing", "realty", "housing",
               "zillow", "airbnb", "land", "mortgage", "mls")
    show("list 948 rows matching proptech keywords",
         lambda r: str(r.get("list_id", "")) == "948"
         and any(k in str(r.get("slug", "")).lower() for k in kw_prop))
    show("all rows matching proptech keywords (any list)",
         lambda r: any(k in str(r.get("slug", "")).lower() for k in kw_prop))

    # check tests mentioning domains
    for name in ("test_empire_batch_905.py", "test_empire_batch_948.py",
                 "test_empire_batch_sec1000.py", "test_empire_550.py"):
        p = ROOT / "tests" / name
        if not p.exists():
            continue
        t = p.read_text(encoding="utf-8", errors="replace")
        for key in ("array-storage", "proptech", "c2-framework", "post-training-rl",
                    "rl-library"):
            if key in t:
                print("  %s mentions %s" % (name, key))

    # where is grpo_group defined
    import subprocess
    return 0


if __name__ == "__main__":
    sys.exit(main())
