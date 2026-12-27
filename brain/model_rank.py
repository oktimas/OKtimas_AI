"""
OKTIMAS MODEL AUTO-RANK v1.0 — kaunsa model/provider kis kaam mein best?
=========================================================================
Blueprint #10: "success-rate tracker + model auto-rank (quality_engine
data se)".

Data sources:
  - brain/llm_metrics.jsonl   (per provider+model: ms, ok) — v1.1 mein
    record_llm ab model bhi likhta hai (purani rows model="" rehti hain)
  - brain/success_log.jsonl   (feature-level task outcomes, power_pack)

Outputs:
  model_rank()       → ({provider: {model: {ok, fail, p50, rate,...}}}, leaderboard text)
  provider_week()    → weekly rollup (ISO week → providers OK/fail/rate)
  weekly_rollup()    → success_log.jsonl ka iso-week summary + text
  model_rank_command("model rank|week|help")
Pura offline hai — koi network nahi, sirf existing data files parhti hai.
"""
import os
import json
import time


# --- silent-failure logging (auto-added) ---
import logging as _sf_logging
_sf_logger = _sf_logging.getLogger("oktimas.silent")
if not _sf_logger.handlers:
    _sf_handler = _sf_logging.FileHandler(
        os.path.join(os.path.dirname(os.path.abspath(__file__)),
                     "..", "logs", "silent_failures.log"), encoding="utf-8")
    _sf_handler.setFormatter(_sf_logging.Formatter(
        "%(asctime)s %(levelname)s %(message)s"))
    _sf_logger.addHandler(_sf_handler)
    _sf_logger.setLevel(_sf_logging.WARNING)


def _sf_log(file, lineno, exc):
    _sf_logger.warning("silent failure at %s:%s %s: %s",
                       file, lineno, type(exc).__name__, exc)


METRICS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "llm_metrics.jsonl")
SUCCESS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "success_log.jsonl")


def _read_rows(path):
    rows = []
    try:
        with open(path, "r", encoding="utf-8") as f:
            for ln in f:
                try:
                    rows.append(json.loads(ln))
                except Exception as _e:
                    continue
    except FileNotFoundError:
        pass
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    return rows


def model_rank(rows=None, min_calls=1):
    """(provider, model)-level scorecard.

    Returns dict: {(provider, model): {ok, fail, rate, p50_ms, n}}
    Sorted leaderboard by rate, phir p50 speed (fast-success upar).
    Offline pure function — rows inject ho to test easy.
    """
    agg = {}
    for r in (rows if rows is not None else _read_rows(METRICS_FILE)):
        if not isinstance(r, dict):
            continue
        key = (str(r.get("provider", "?")) or "?",
               str(r.get("model", "")) or "(unknown)")
        d = agg.setdefault(key, {"ok": 0, "fail": 0, "ms": []})
        if r.get("ok"):
            d["ok"] += 1
        else:
            d["fail"] += 1
        try:
            d["ms"].append(int(r.get("ms", 0)))
        except (TypeError, ValueError):
            d["ms"].append(0)
    out = {}
    for (p, m), d in agg.items():
        n = d["ok"] + d["fail"]
        if n < min_calls:
            continue
        ms = sorted(d["ms"])
        out[(p, m)] = {
            "ok": d["ok"], "fail": d["fail"], "n": n,
            "rate": round(100 * d["ok"] / n) if n else 0,
            "p50_ms": ms[n // 2] if n else 0,
            "p95_ms": ms[min(n - 1, int(n * 0.95))] if n else 0,
        }
    return out


def rank_text(min_calls=3, top=10):
    """Human leaderboard — sirf kaam ka data, koi jhoot."""
    mr = model_rank(min_calls=min_calls)
    pairs = sorted(mr.items(),
                   key=lambda kv: (-kv[1]["rate"], kv[1]["p50_ms"]))[:top]
    if not pairs:
        return ("📊 Abhi model-rank data kam hai (min %d calls per combo).\n"
                "   Normal use karte raho — data jama hote hi ranking banegi."
                % min_calls)
    lines = [f"📊 MODEL AUTO-RANK (sab se reliable+fast upar) — top {len(pairs)}"]
    for (p, m), d in pairs:
        tag = "🥇" if d["rate"] >= 95 and d["p50_ms"] < 3000 else ("🟢" if d["rate"] >= 80 else "🟡" if d["rate"] >= 60 else "🔴")
        lines.append(f"  {tag} {p} :: {m or '(purana data, model nahi likha)'}"
                     f" — {d['rate']}% ({d['ok']}/{d['n']}) p50 {d['p50_ms']}ms")
    return "\n".join(lines)


def provider_week(rows=None):
    """Weekly rollup per-provider (ISO week '2026-W43')."""
    out = {}
    for r in (rows if rows is not None else _read_rows(METRICS_FILE)):
        ts = str(r.get("ts", ""))
        if len(ts) < 10:
            continue
        try:
            wk = time.strftime("%G-W%V", time.strptime(ts[:10], "%Y-%m-%d"))
        except Exception as _e:
            continue
        d = out.setdefault(wk, {}).setdefault(str(r.get("provider", "?")),
                                              {"ok": 0, "fail": 0})
        if r.get("ok"):
            d["ok"] += 1
        else:
            d["fail"] += 1
    return out


def weekly_rollup(path=None):
    """success_log.jsonl ka iso-week summary + text (blueprint: weekly
    report). Feature-level outcomes (power_pack.track)."""
    rows = _read_rows(path or SUCCESS_FILE)
    if not rows:
        return ("📈 Success log khali — 'success report'/"
                "power_pack functions use karte raho, weekly rollup jama "
                "hoga.")
    by = {}
    for r in rows:
        ts = str(r.get("ts", ""))
        if len(ts) < 10:
            continue
        try:
            wk = time.strftime("%G-W%V", time.strptime(ts[:10], "%Y-%m-%d"))
        except Exception as _e:
            continue
        d = by.setdefault(wk, {"ok": 0, "fail": 0})
        if r.get("ok", bool(r.get("success"))):
            d["ok"] += 1
        else:
            d["fail"] += 1
    lines = ["📈 WEEKLY ROLLUP (task outcomes)"]
    for wk in sorted(by)[-8:]:
        d = by[wk]
        total = d["ok"] + d["fail"]
        rate = round(100 * d["ok"] / total) if total else 0
        bar = "🟩" * (rate // 10) + "⬜" * (10 - rate // 10)
        lines.append(f"  {wk}: {bar} {rate}% ({d['ok']}✅/{d['fail']}❌)")
    return "\n".join(lines)


def model_rank_command(text=""):
    """Router: 'model rank' | 'model week' | model help"""
    t = str(text or "").strip().lower()
    if t in ("", "rank", "ranking", "model rank"):
        return rank_text()
    if t in ("week", "weekly", "model week"):
        pw = provider_week()
        wr = weekly_rollup()
        if not pw:
            return wr
        lines = ["📉 PROVIDER WEEKLY (llm_metrics):"]
        for wk in sorted(pw)[-4:]:
            provs = [(p, d) for p, d in pw[wk].items()]
            provs.sort(key=lambda x: -(x[1]["ok"] + x[1]["fail"]))
            top = ", ".join(f"{p} {d['ok']}✅/{d['fail']}❌"
                            for p, d in provs[:5])
            lines.append(f"  {wk}: {top}")
        return "\n".join(lines) + "\n\n" + wr
    return ("🚀 MODEL RANK v1.0\n"
            "   model rank  — (provider, model) leaderboard\n"
            "   model week  — provider weekly rollup + task outcomes")


if __name__ == "__main__":
    print(model_rank_command("model rank"))
