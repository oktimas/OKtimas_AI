"""Router regression benchmark for the 550-repo programme.

30 real task descriptions, each with the repo+op a human would pick.  Measures
precision@1, op accuracy and top-3 recall so a routing change cannot silently
degrade the agent's tool selection.

Run: python scripts/empire_router_bench.py [--quiet] [--strict]
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "docs" / "EMPIRE_ROUTER_BENCH.json"

# task, expected repo slug (lowercase, None = any repo with the right op), expected op
CASES: tuple[tuple[str, str | None, str], ...] = (
    ("grade a math answer numerically and report accuracy", "huggingface/math-verify", "grade"),
    ("find contaminated benchmark items in my eval set", None, "contamination"),
    ("aggregate per-category accuracy with a confidence interval", None, "report"),
    ("prune a 7b model with wanda sparsity", "locuslab/wanda", "sparsity"),
    ("quantize a 7b model to 4 bit and estimate weight bytes", None, "quant_plan"),
    ("merge two lora adapters with ties", "adapter-hub/adapters", "adapter_merge"),
    ("evict kv cache entries with h2o policy", "fminference/h2o", "kv_evict"),
    ("use speculative decoding to speed up inference", "fasterdecoding/medusa", "speculative"),
    ("plan kv cache memory for an 8k context", None, "kv_plan"),
    ("estimate training memory and flops for 70b on 64 gpus", None, "train_plan"),
    ("choose tensor parallel and pipeline parallel degrees", None, "parallel_plan"),
    ("route a multi-hop question to the right retrieval depth", None, "route"),
    ("rerank retrieved candidates before answering", "answerdotai/rerankers", "cross_encode"),
    ("build a raptor tree over documents", "parthsarthi03/raptor", "raptor"),
    ("compute personalised pagerank over a knowledge graph", "osu-nlp-group/hipporag", "ppr"),
    ("score a triple with distmult embeddings", None, "distmult"),
    ("validate a sparql query against wikidata prefixes", "wikidata/wikidata-toolkit", "sparql"),
    ("simulate spiking neurons with lif dynamics", None, "lif"),
    ("encode inputs into spike trains", None, "spike_encode"),
    ("apply spike timing dependent plasticity", None, "stdp"),
    ("measure semantic uncertainty across sampled answers", "jlko/semantic_uncertainty", "sem_entropy"),
    ("check sparse autoencoder dead features", None, "sae"),
    ("probe a concept direction in activations", None, "probe"),
    ("compute how early the answer forms across layers", None, "logit_lens"),
    ("compute continual learning forgetting and bwt", None, "forgetting"),
    ("audit preference pairs for length bias", None, "preference_audit"),
    ("compute dpo loss between chosen and rejected", "huggingface/trl", "loss"),
    ("detect reward hacking in rl traces", None, "reward_hack"),
    ("filter too-easy prompts for grpo training", None, "difficulty_filter"),
    ("check my dataset for duplicates and short records", None, "dataset_audit"),
)


# Held-out cases: written AFTER the tuning run above and never used to tune hints,
# so they give an unbiased estimate of routing quality.
HOLDOUT: tuple[tuple[str, str | None, str], ...] = (
    ("what is the brier score and calibration of these forecasts", None, "compare"),
    ("check k-anonymity of this table before sharing", None, "privacy_check"),
    ("validate that my shacl shapes reject the bad records", None, "shacl_check"),
    ("convert 500 megabytes into gigabytes", None, "units_check"),
    ("find the outlier rows with the iqr rule", None, "outlier_scan"),
    ("produce a dataset card with all required sections", None, "dataset_card"),
    ("detect leaked aws keys in this log text", None, "secret_scan"),
    ("triage these findings by severity for the api asset", None, "finding_triage"),
    ("match my dependencies against cve advisories", None, "vuln_match"),
    ("plan an slo of 99.95 percent for 30 days", None, "slo_plan"),
    ("compute the throughput ceiling for 30 ms rtt", None, "throughput_plan"),
    ("decide whether the kv cache fits before serving", None, "capacity"),
)


# Written after the alias work above and never consulted while tuning: the honest
# generalisation estimate. Worded like a user, not like the alias table.
FRESH_HOLDOUT: tuple[tuple[str, str | None, str], ...] = (
    ("is my table safe to publish given age and postcode columns", None, "privacy_check"),
    ("how much budget do I lose if the service is down 1 percent", None, "slo_plan"),
    ("can my gpu hold the cache for 32k context at batch four", None, "kv_plan"),
    ("which layer already knows the next token", None, "logit_lens"),
    ("turn this paragraph into fewer long sentences", None, "prose_lint"),
    ("how many days of history should I keep for backups", None, "retention_policy"),
    ("does my manifest have libraries nobody imports", None, "unused_dep"),
    ("will my change break the cluster scheduling order", None, "cycle_check"),
    ("what is the marginal rate on the next 10000", None, "tax_calc"),
    ("flag the risky shell calls before merge", None, "sast_scan"),
)

# FINAL holdout: written once, measured once, never used to tune. This is the
# number to quote when someone asks "how good is the router really?".
FINAL_HOLDOUT: tuple[tuple[str, str | None, str], ...] = (
    ("my eval scores look too good, is the test set leaked", None, "contamination"),
    ("shrink the model to half the weights without retraining much", None, "sparsity"),
    ("how many tokens per second can this link carry", None, "throughput_plan"),
    ("my answers disagree with each other, how unsure am I", None, "sem_entropy"),
    ("which sentences in this draft are passive", None, "prose_lint"),
    ("check that the invoice debits equal the credits", None, "ledger_balance"),
    ("make the log lines machine readable", None, "log_plan"),
    ("is this 4 bit checkpoint smaller than fp16", None, "quant_plan"),
    ("how many restarts before giving up on this call", None, "retry_policy"),
    ("who can read this secret and should they", None, "secret_plan"),
)

def bench() -> dict:
    from brain import empire_repos as er
    def _run(cases):
        rows, failures = [], []
        for task, want_slug, want_op in cases:
            got = er.route_task(task, 3)
            best = (got.get("best") or {})
            slug_ok = bool(want_slug is None or str(best.get("slug", "")).lower() == want_slug)
            op_ok = str(best.get("op", "")).lower() == want_op
            top3 = [str(r.get("slug", "")).lower() for r in (got.get("routes") or [])]
            recall3 = (want_slug is None and any(
            str(r.get("op", "")).lower() == want_op for r in (got.get("routes") or []))
            ) or (want_slug is not None and want_slug in top3)
            if not (slug_ok and op_ok):
                failures.append({"task": task, "want": [want_slug, want_op],
                                 "got": [best.get("slug"), best.get("op")]})
            rows.append({"task": task, "want_slug": want_slug, "want_op": want_op,
                         "got_slug": best.get("slug"), "got_op": best.get("op"),
                         "score": best.get("score", 0.0),
                         "slug_ok": slug_ok, "op_ok": op_ok, "top3": recall3})
        return rows, failures

    rows, failures = _run(CASES)
    h_rows, h_failures = _run(HOLDOUT)
    f_rows, f_failures = _run(FRESH_HOLDOUT)
    fin_rows, fin_failures = _run(FINAL_HOLDOUT)
    n = len(rows) or 1
    return {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "cases": len(rows),
        "slug_precision_at_1": round(sum(1 for r in rows if r["slug_ok"]) / n, 4),
        "op_accuracy": round(sum(1 for r in rows if r["op_ok"]) / n, 4),
        "joint_precision_at_1": round(sum(1 for r in rows if r["slug_ok"] and r["op_ok"]) / n, 4),
        "recall_at_3": round(sum(1 for r in rows if r["top3"]) / n, 4),
        "failures": failures,
        "holdout_cases": len(h_rows),
        "holdout_joint_precision_at_1": round(
            sum(1 for r in h_rows if r["slug_ok"] and r["op_ok"]) / max(1, len(h_rows)), 4),
        "holdout_failures": h_failures,
        "fresh_cases": len(f_rows),
        "fresh_joint_precision_at_1": round(
            sum(1 for r in f_rows if r["slug_ok"] and r["op_ok"]) / max(1, len(f_rows)), 4),
        "fresh_failures": f_failures,
        "final_cases": len(fin_rows),
        "final_joint_precision_at_1": round(
            sum(1 for r in fin_rows if r["slug_ok"] and r["op_ok"]) / max(1, len(fin_rows)), 4),
        "final_failures": fin_failures,
        "rows": rows,
        "holdout_rows": h_rows,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quiet", action="store_true")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--min", type=float, default=0.8, help="minimum joint precision@1")
    ap.add_argument("--min-holdout", type=float, default=0.6,
                    help="minimum held-out joint precision@1")
    ap.add_argument("--min-fresh", type=float, default=0.5,
                    help="minimum fresh-holdout joint precision@1")
    args = ap.parse_args()
    data = bench()
    OUT.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    if not args.quiet:
        print("cases=%d slug@1=%.2f op=%.2f joint=%.2f recall@3=%.2f" % (
            data["cases"], data["slug_precision_at_1"], data["op_accuracy"],
            data["joint_precision_at_1"], data["recall_at_3"]))
        print("holdout: cases=%d joint=%.2f | fresh: cases=%d joint=%.2f | FINAL: cases=%d joint=%.2f" % (
            data["holdout_cases"], data["holdout_joint_precision_at_1"],
            data["fresh_cases"], data["fresh_joint_precision_at_1"],
            data["final_cases"], data["final_joint_precision_at_1"]))
        for f in data["failures"]:
            print("  MISS want=%s got=%s" % (f["want"], f["got"]))
        for f in data["holdout_failures"]:
            print("  HOLD-MISS want=%s got=%s" % (f["want"], f["got"]))
        for f in data["fresh_failures"]:
            print("  FRESH-MISS want=%s got=%s" % (f["want"], f["got"]))
        for f in data["final_failures"]:
            print("  FINAL-MISS want=%s got=%s" % (f["want"], f["got"]))
    if args.strict and (data["joint_precision_at_1"] < args.min
                        or data["holdout_joint_precision_at_1"] < args.min_holdout
                        or data["fresh_joint_precision_at_1"] < args.min_fresh):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
