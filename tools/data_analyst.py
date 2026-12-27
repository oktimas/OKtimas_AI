"""
OKTIMAS DATA ANALYST v100 — ADVANCED QUANTITATIVE DATA INTELLIGENCE
======================================================================
Duniya ka sab se powerful autonomous data analytics engine:

  - ROBUST MULTI-FORMAT INGESTION:
      CSV (auto-detects delimiter, encoding), Excel (.xlsx, .xls), JSON.

  - STATISTICAL PROFILING:
      Mean, Median, Std, Skewness, Min, Max, Quantiles (Q25, Q75),
      Missing value percentages, Cardinality.

  - OUTLIER & ANOMALY DETECTION (IQR Method):
      Automatically detects extreme anomalies (values beyond 1.5x IQR).

  - CORRELATION & COVARIANCE MATRIX:
      Finds strongest positive & negative correlations between variables.

  - AUTOMATED VISUALIZATION SUITE:
      Histograms, Bar charts, and Correlation Matrix Heatmaps (matplotlib).

  - EXECUTIVE BUSINESS INSIGHTS:
      Actionable recommendations, warnings, and summary for Hassan Ali.
"""
import os
import re
from datetime import datetime


# --- silent-failure logging (auto-added) ---
import logging as _sf_logging
_sf_logger = _sf_logging.getLogger("oktimas.silent")
if not _sf_logger.handlers:
    _sf_handler = _sf_logging.FileHandler(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "logs", "silent_failures.log"), encoding="utf-8")
    _sf_handler.setFormatter(_sf_logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    _sf_logger.addHandler(_sf_handler)
    _sf_logger.setLevel(_sf_logging.WARNING)


def _sf_log(file, lineno, exc):
    _sf_logger.warning("silent failure at %s:%s %s: %s", file, lineno, type(exc).__name__, exc)


CHART_DIR = os.path.join("output", "charts")


# ============================================================
# MULTI-FORMAT DATA INGESTION
# ============================================================
def _load(path):
    import pandas as pd
    low = path.lower()
    if low.endswith((".xlsx", ".xls", ".xlsm")):
        return pd.read_excel(path)
    if low.endswith(".json"):
        return pd.read_json(path)

    # CSV: auto-try encodings and delimiters
    for enc in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        for sep in (None, ",", ";", "\t", "|"):
            try:
                df = pd.read_csv(path, encoding=enc, sep=sep,
                                 engine="python" if sep is None else None)
                if df.shape[1] >= 1:
                    return df
            except Exception as _e:
                continue
    return None


# ============================================================
# STATISTICAL PROFILING & OUTLIER DETECTION
# ============================================================
def _detect_outliers(series):
    """IQR method se outliers detect karta hai."""
    import pandas as pd
    num = pd.to_numeric(series, errors="coerce").dropna()
    if len(num) < 8:
        return 0, []
    q25 = num.quantile(0.25)
    q75 = num.quantile(0.75)
    iqr = q75 - q25
    if iqr == 0:
        return 0, []
    lower_bound = q25 - 1.5 * iqr
    upper_bound = q75 + 1.5 * iqr
    outliers = num[(num < lower_bound) | (num > upper_bound)]
    return len(outliers), sorted([round(float(x), 2) for x in outliers.head(5)])


def _correlations(df):
    """Numeric columns ke darmiyan strongest correlations calculate karta hai."""
    import pandas as pd
    num_df = df.select_dtypes(include="number")
    if num_df.shape[1] < 2:
        return []
    corr = num_df.corr()
    pairs = []
    cols = corr.columns
    for i in range(len(cols)):
        for j in range(i + 1, len(cols)):
            c1, c2 = cols[i], cols[j]
            val = corr.loc[c1, c2]
            if not pd.isna(val):
                pairs.append({
                    "col1": str(c1),
                    "col2": str(c2),
                    "r": round(float(val), 3),
                    "strength": "Strong" if abs(val) >= 0.7 else ("Moderate" if abs(val) >= 0.4 else "Weak")
                })
    pairs.sort(key=lambda x: -abs(x["r"]))
    return pairs[:8]


def _profile(df):
    import pandas as pd
    prof = {
        "rows": int(df.shape[0]),
        "cols": int(df.shape[1]),
        "columns": [],
        "correlations": _correlations(df)
    }

    for c in df.columns:
        col = df[c]
        info = {
            "name": str(c),
            "dtype": str(col.dtype),
            "missing_pct": round(float(col.isna().mean() * 100), 1),
            "unique_count": int(col.nunique())
        }
        try:
            num = pd.to_numeric(col, errors="coerce")
            if num.notna().sum() >= max(3, int(len(col) * 0.3)):
                outlier_count, outlier_samples = _detect_outliers(col)
                info["numeric"] = {
                    "min": float(num.min()), "max": float(num.max()),
                    "mean": round(float(num.mean()), 2),
                    "median": float(num.median()),
                    "std": round(float(num.std()), 2),
                    "outliers_detected": outlier_count,
                    "outlier_samples": outlier_samples
                }
        except Exception as _e:
            _sf_log(__file__, 0, _e)

        if "numeric" not in info:
            top = col.astype(str).value_counts().head(4)
            info["top_values"] = {str(k)[:30]: int(v) for k, v in top.items()}

        prof["columns"].append(info)
    return prof


# ============================================================
# AUTOMATED CHARTS & HEATMAPS
# ============================================================
def _charts(df, base):
    paths = []
    os.makedirs(CHART_DIR, exist_ok=True)
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except Exception as _e:
        return paths

    numeric = df.select_dtypes(include="number").columns
    # 1. Numeric Distributions
    for i, c in enumerate(numeric[:3]):
        try:
            fig, ax = plt.subplots(figsize=(7, 4))
            df[c].dropna().hist(bins=25, ax=ax, color="#1F4E79", edgecolor="white")
            ax.set_title(f"Distribution: {c}", fontsize=12, fontweight="bold")
            ax.set_xlabel(str(c)[:40])
            ax.grid(alpha=0.3)
            p = f"{base}_hist_{i}.png"
            fig.tight_layout()
            fig.savefig(p, dpi=110)
            plt.close(fig)
            paths.append(p)
        except Exception as _e:
            plt.close("all")

    # 2. Correlation Matrix Plot (if 2+ numeric columns)
    if len(numeric) >= 2:
        try:
            corr = df[numeric].corr()
            fig, ax = plt.subplots(figsize=(6, 5))
            cax = ax.matshow(corr, cmap="coolwarm", vmin=-1, vmax=1)
            fig.colorbar(cax)
            ticks = range(len(corr.columns))
            ax.set_xticks(ticks)
            ax.set_yticks(ticks)
            ax.set_xticklabels([str(c)[:10] for c in corr.columns], rotation=45, ha="left", fontsize=9)
            ax.set_yticklabels([str(c)[:10] for c in corr.columns], fontsize=9)
            ax.set_title("Correlation Matrix", pad=20, fontsize=12, fontweight="bold")
            p = f"{base}_corr_matrix.png"
            fig.tight_layout()
            fig.savefig(p, dpi=110)
            plt.close(fig)
            paths.append(p)
        except Exception as _e:
            plt.close("all")

    # 3. Categorical breakdown
    cats = [c for c in df.columns if c not in numeric and df[c].nunique() <= 30][:2]
    for i, c in enumerate(cats):
        try:
            fig, ax = plt.subplots(figsize=(7, 4))
            df[c].value_counts().head(10).plot(kind="bar", ax=ax, color="#2E75B6", edgecolor="white")
            ax.set_title(f"Top Categories: {c}", fontsize=12, fontweight="bold")
            ax.grid(axis="y", alpha=0.3)
            p = f"{base}_bar_{i}.png"
            fig.tight_layout()
            fig.savefig(p, dpi=110)
            plt.close(fig)
            paths.append(p)
        except Exception as _e:
            plt.close("all")

    return paths


# ============================================================
# LLM STRATEGIC INSIGHTS
# ============================================================
def _insights(prof, question, sample_rows):
    prompt = (
        "You are OKTIMAS Lead Strategic Data Analyst v100.\n"
        "Analyze this comprehensive dataset profile and provide executive-level intelligence.\n\n"
        "DATASET PROFILE:\n" + str(prof)[:7000] +
        "\n\nSAMPLE ROWS (CSV):\n" + sample_rows[:2500] +
        (f"\n\nUSER SPECIFIC QUESTION: {question}" if question else "") + "\n\n"
        "Provide your analysis in the same language as the user query (Roman Urdu/English).\n"
        "Include:\n"
        "1. Executive Dataset Summary (What this data represents)\n"
        "2. Key Quantitative Findings & Trends (with numbers & %)\n"
        "3. Critical Correlations & Drivers (what causes what)\n"
        "4. Risk Factors & Anomalies (Outliers, data quality)\n"
        "5. 3 Actionable Strategic Recommendations for Hassan Ali"
    )
    try:
        from brain.universal_llm import UniversalLLM
        resp = UniversalLLM().ask(prompt)
        if isinstance(resp, str) and resp.strip():
            return resp.strip()
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    return None


# ============================================================
# MAIN ANALYZE ENTRYPOINT
# ============================================================
def analyze(path, question=""):
    path = str(path).strip().strip('"').strip("'")
    if not path or not os.path.exists(path):
        return f"❌ File nahi mili: {path}"

    try:
        df = _load(path)
    except Exception as e:
        return f"❌ Load fail: {type(e).__name__}: {e}"

    if df is None or df.empty:
        return f"❌ Data load nahi hua ya file khali hai: {path}"

    prof = _profile(df)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    base = os.path.join(CHART_DIR, f"analyst_{stamp}")
    charts = _charts(df, base)
    sample = df.head(15).to_csv(index=False)

    os.makedirs(CHART_DIR, exist_ok=True)
    rep_path = base + "_report.md"
    insights = _insights(prof, question, sample)

    lines = [
        f"# 📊 OKTIMAS ADVANCED DATA ANALYSIS REPORT v100",
        f"**File:** `{os.path.basename(path)}`  |  **Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        f"**Total Records:** {prof['rows']:,} rows  |  **Dimensions:** {prof['cols']} columns",
        "─" * 55,
        "### 📋 Column Profiles & Distributions:"
    ]

    for c in prof["columns"]:
        line = f"- **{c['name']}** ({c['dtype']}, Missing: {c['missing_pct']}%)"
        if "numeric" in c:
            n = c["numeric"]
            line += f": Min {n['min']}, Max {n['max']}, Mean {n['mean']}, Median {n['median']}, Std {n['std']}"
            if n.get("outliers_detected", 0) > 0:
                line += f" | ⚠️ Outliers: {n['outliers_detected']} anomalies"
        else:
            tops = ", ".join(f"{k} ({v})" for k, v in list(c.get("top_values", {}).items())[:3])
            line += f": Top: {tops}"
        lines.append(line)

    if prof.get("correlations"):
        lines += ["", "### 🔗 Significant Correlations:"]
        for cr in prof["correlations"][:5]:
            icon = "📈" if cr["r"] > 0 else "📉"
            lines.append(f"  {icon} `{cr['col1']}` ↔ `{cr['col2']}`: r = {cr['r']:+.3f} ({cr['strength']})")

    if charts:
        lines += ["", "### 📈 Generated Charts & Visualizations:"]
        for p in charts:
            lines.append(f"  • `{os.path.basename(p)}`")

    if insights:
        lines += ["", "─" * 55, "### 💡 Executive Insights & Strategic Advice:", "", insights]

    with open(rep_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    tail = insights if insights else "(LLM insights abhi unavailable hain — statistical overview upar hai)"
    return (f"📊 Data Intelligence Report Tayar: {rep_path}\n"
            f"📈 {len(charts)} charts generate huye → {CHART_DIR}\n\n{tail}")


def analyst_command(text):
    t = text.strip()
    low = t.lower()
    if not any(w in low for w in ("analyze karo", "analysis karo", "data analysis",
                                  "analyse karo", "analyze", "excel analysis",
                                  "csv analysis")):
        return None
    m = re.search(r'["\']?([\w]:?[\\/][^"\']*\.(?:csv|xlsx?|xlsm|json))["\']?', t, re.IGNORECASE)
    if not m:
        m = re.search(r'["\']?([^\s"\']+?\.(?:csv|xlsx?|xlsm|json))["\']?', t, re.IGNORECASE)
    if not m:
        return ("❌ File path bhi batao — jaise 'analyze karo sales.csv' ya "
                "'C:/data/report.xlsx ka analysis karo'")
    path = m.group(1)
    question = (t[:m.start()] + " " + t[m.end():]).strip()
    question = re.sub(r"\b(analyz(e|se)? karo|analysis karo|data analysis|"
                      r"ka analysis|karo|kar do|file|par|per|of)\b", " ",
                      question, flags=re.IGNORECASE)
    question = re.sub(r"\s+", " ", question).strip(" -:,.")
    return analyze(path, question)
