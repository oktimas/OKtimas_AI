# cc-pyspark Adapter (OKTIMAS)

- **Source repo:** https://github.com/commoncrawl/cc-pyspark
- **License:** MIT (verified). Compatible. No upstream code copied.
- **Integrated:** 2026-12-05 (batch #21-40, repo #26)

## Purpose
Common Crawl PySpark job catalog + spark-submit plan builder. Helps OKTIMAS plan/run CC extraction jobs from a local clone.

## Files
- `brain/cc_pyspark_layer.py`, `tests/test_cc_pyspark_layer.py`, `docs/cc_pyspark_layer.md`
- Wiring: `brain/tool_registry.py` (`ccpyspark`), `brain/master_brain.py` (`^ccpyspark\b`)

## Commands
`ccpyspark check|jobs|job <name>|plan <name> [input] [output]|audit [n]`

## Notes
- No upstream code copied. Plans point to local clone (`OKTIMAS_CC_PYSPARK_DIR`).
- Actual execution needs Spark/Java + deps; adapter only catalogs/builds plans.