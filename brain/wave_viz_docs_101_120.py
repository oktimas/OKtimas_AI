"""Wave 101-120 — visualization, documentation, presentation and document repos.

IMPORTANT: this is the user's *new* list #101-120 (Chart.js ... pdf-lib).
It is NOT the existing ``brain/wave_h_101_120.py`` (benchmarks / planning).
Do not merge the two lists; they only share numbers.

Integration policy (verified 2026-12-05):
  * No upstream source is vendored.  Every capability below is a clean-room,
    pure-stdlib Python adapter that emits real, usable specs/code/files.
  * Licenses were checked against the GitHub license API and raw license files.
    Permissive: MIT / BSD-2-Clause / BSD-3-Clause.
    Copyleft / restricted: mdBook (MPL-2.0), python-docx-template (LGPL-2.1),
    Carbone (custom, NOASSERTION) -> upstream code must stay external.
  * No new dependency is required; core requirements.lock.txt is untouched.
  * Seven repos already had thin memory bridges in ``brain/``; they are reused
    (not duplicated) and enhanced here with real native spec builders.
"""

from __future__ import annotations

import html
import json
import re

VERIFIED = "2026-12-05"
SOURCE = "user list 101-120 (charts / docs / presentations / documents)"

# number, name, repo, license, status, existing module, safety note
REPOS = [
    {"n": 101, "name": "Chart.js", "repo": "https://github.com/chartjs/Chart.js",
     "license": "MIT", "status": "native-added", "existing": None,
     "engine": "native-chartjs-config"},
    {"n": 102, "name": "Datashader", "repo": "https://github.com/holoviz/datashader",
     "license": "BSD-3-Clause", "status": "native-added", "existing": None,
     "engine": "native-datashader-aggregate"},
    {"n": 103, "name": "HoloViews", "repo": "https://github.com/holoviz/holoviews",
     "license": "BSD-3-Clause", "status": "native-added", "existing": None,
     "engine": "native-holoviews-spec"},
    {"n": 104, "name": "Panel", "repo": "https://github.com/holoviz/panel",
     "license": "BSD-3-Clause", "status": "already-integrated",
     "existing": "brain/panel_integration.py", "engine": "native-panel-dashboard"},
    {"n": 105, "name": "plotnine", "repo": "https://github.com/has2k1/plotnine",
     "license": "MIT", "status": "native-added", "existing": None,
     "engine": "native-plotnine-spec"},
    {"n": 106, "name": "Marp", "repo": "https://github.com/marp-team/marp",
     "license": "MIT", "status": "already-integrated",
     "existing": "brain/marp_integration.py", "engine": "native-marp-deck"},
    {"n": 107, "name": "reveal.js", "repo": "https://github.com/hakimel/reveal.js",
     "license": "MIT", "status": "already-integrated",
     "existing": "brain/reveal_js_integration.py", "engine": "native-reveal-deck"},
    {"n": 108, "name": "Slidev", "repo": "https://github.com/slidevjs/slidev",
     "license": "MIT", "status": "already-integrated",
     "existing": "brain/slidev_integration.py", "engine": "native-slidev-deck"},
    {"n": 109, "name": "Quarto", "repo": "https://github.com/quarto-dev/quarto-cli",
     "license": "MIT", "status": "already-integrated",
     "existing": "brain/quarto_cli_integration.py", "engine": "native-quarto-doc"},
    {"n": 110, "name": "Sphinx", "repo": "https://github.com/sphinx-doc/sphinx",
     "license": "BSD-2-Clause", "status": "native-added", "existing": None,
     "engine": "native-sphinx-project"},
    {"n": 111, "name": "MkDocs", "repo": "https://github.com/mkdocs/mkdocs",
     "license": "BSD-2-Clause", "status": "already-integrated",
     "existing": "brain/mkdocs_integration.py", "engine": "native-mkdocs-project"},
    {"n": 112, "name": "Material for MkDocs", "repo": "https://github.com/squidfunk/mkdocs-material",
     "license": "MIT", "status": "native-added", "existing": None,
     "engine": "native-mkdocs-material-config"},
    {"n": 113, "name": "Docusaurus", "repo": "https://github.com/facebook/docusaurus",
     "license": "MIT", "status": "already-integrated",
     "existing": "brain/docusaurus_integration.py + brain/docusaurus_2_integration.py",
     "engine": "native-docusaurus-site"},
    {"n": 114, "name": "mdBook", "repo": "https://github.com/rust-lang/mdBook",
     "license": "MPL-2.0", "status": "native-added", "existing": None,
     "engine": "native-mdbook-project"},
    {"n": 115, "name": "VitePress", "repo": "https://github.com/vuejs/vitepress",
     "license": "MIT", "status": "native-added", "existing": None,
     "engine": "native-vitepress-site"},
    {"n": 116, "name": "python-docx-template", "repo": "https://github.com/elapouya/python-docx-template",
     "license": "LGPL-2.1", "status": "native-added", "existing": None,
     "engine": "native-docx-template-spec"},
    {"n": 117, "name": "Carbone", "repo": "https://github.com/carboneio/carbone",
     "license": "custom (NOASSERTION)", "status": "native-added", "existing": None,
     "engine": "native-carbone-template"},
    {"n": 118, "name": "pdfmake", "repo": "https://github.com/bpampuch/pdfmake",
     "license": "MIT", "status": "native-added", "existing": None,
     "engine": "native-pdfmake-doc"},
    {"n": 119, "name": "jsPDF", "repo": "https://github.com/parallax/jsPDF",
     "license": "MIT", "status": "native-added", "existing": None,
     "engine": "native-jspdf-script"},
    {"n": 120, "name": "pdf-lib", "repo": "https://github.com/Hopding/pdf-lib",
     "license": "MIT", "status": "native-added", "existing": None,
     "engine": "native-pdf-lib-script"},
]

BY_NUMBER = {r["n"]: r for r in REPOS}
SLUGS = {
    101: "v101_chartjs", 102: "v102_datashader", 103: "v103_holoviews",
    104: "v104_panel", 105: "v105_plotnine", 106: "v106_marp",
    107: "v107_revealjs", 108: "v108_slidev", 109: "v109_quarto",
    110: "v110_sphinx", 111: "v111_mkdocs", 112: "v112_mkdocs_material",
    113: "v113_docusaurus", 114: "v114_mdbook", 115: "v115_vitepress",
    116: "v116_docx_template", 117: "v117_carbone", 118: "v118_pdfmake",
    119: "v119_jspdf", 120: "v120_pdf_lib",
}
BY_SLUG = {slug: BY_NUMBER[n] for n, slug in SLUGS.items()}

_PALETTE = ["#4e79a7", "#f28e2b", "#e15759", "#76b7b2", "#59a14f",
            "#edc949", "#af7aa1", "#ff9da7", "#9c755f", "#bab0ab"]
_CHART_TYPES = frozenset(("bar", "line", "pie", "doughnut", "scatter",
                          "radar", "polarArea", "bubble"))
_HV_KINDS = frozenset(("Scatter", "Curve", "HeatMap", "Image", "Bars",
                       "Points", "Table"))
_PLOTNINE_GEOMS = frozenset(("point", "line", "bar", "histogram",
                             "boxplot", "smooth", "tile"))
_MATERIAL_PALETTES = frozenset(("indigo", "blue", "green", "red", "orange",
                                "purple", "teal", "cyan", "black", "white"))
_PDF_FONTS = frozenset(("Helvetica", "HelveticaBold", "TimesRoman",
                        "Courier", "TimesRomanItalic"))


def _ok(**kw):
    out = {"ok": True}
    out.update(kw)
    return out


def _err(message, **kw):
    out = {"ok": False, "error": str(message)}
    out.update(kw)
    return out


def _slug(value, fallback="page"):
    text = re.sub(r"[^a-z0-9]+", "-", str(value or "").lower()).strip("-")
    return text or fallback


def _rows(data):
    """Normalise page/slide rows into (slug, title, content)."""
    out = []
    for index, item in enumerate(data or []):
        if not isinstance(item, dict):
            return None, _err("each item must be a dict", index=index)
        raw_name = item.get("name") or item.get("id") or item.get("title")
        name = _slug(raw_name, "item-%d" % (index + 1))
        title = str(item.get("title") or raw_name or name)
        out.append({"name": name, "title": title,
                    "content": str(item.get("content") or item.get("body") or "")})
    return out, None


def status():
    """Discovery summary for this wave."""
    return _ok(
        wave="101-120-viz-docs", source=SOURCE, verified=VERIFIED,
        total=len(REPOS),
        counts={
            "total": len(REPOS),
            "native_added": sum(1 for r in REPOS if r["status"] == "native-added"),
            "already_integrated": sum(1 for r in REPOS if r["status"] == "already-integrated"),
        },
        repositories=[dict(r) for r in REPOS],
        tool_keys=list(SLUGS.values()),
        upstream_code_vendored=False,
        new_dependencies=[],
        safety=[
            "No upstream source copied; all adapters are clean-room stdlib code.",
            "mdBook (MPL-2.0), python-docx-template (LGPL-2.1) and Carbone (custom) stay external.",
            "Generated JS/HTML/Markdown is returned as text; it is never executed or sent anywhere.",
        ],
    )


# ---------------------------------------------------------------------------
# 101-105  Visualization
# ---------------------------------------------------------------------------

def chartjs_config(chart_type="bar", labels=None, datasets=None, title="",
                   x_label="", y_label="", responsive=True):
    """Build a validated Chart.js configuration object."""
    kind = str(chart_type or "bar").strip().lower()
    if kind not in _CHART_TYPES:
        return _err("unsupported chart type", supported=sorted(_CHART_TYPES))
    if datasets is None:
        datasets = []
    if not isinstance(datasets, (list, tuple)):
        return _err("datasets must be a list")
    normalised = []
    for index, item in enumerate(datasets):
        if not isinstance(item, dict):
            return _err("each dataset must be a dict", index=index)
        values = list(item.get("data") or [])
        for value in values:
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                return _err("dataset values must be numeric", index=index)
        colour = str(item.get("backgroundColor") or _PALETTE[index % len(_PALETTE)])
        normalised.append({
            "label": str(item.get("label") or "Series %d" % (index + 1)),
            "data": values,
            "backgroundColor": colour,
            "borderColor": str(item.get("borderColor") or colour),
        })
    options = {
        "responsive": bool(responsive),
        "plugins": {
            "legend": {"display": len(normalised) > 1},
            "title": {"display": bool(title), "text": str(title)},
        },
    }
    if kind not in ("pie", "doughnut", "polarArea"):
        options["scales"] = {
            "x": {"title": {"display": bool(x_label), "text": str(x_label)}},
            "y": {"title": {"display": bool(y_label), "text": str(y_label)}},
        }
    config = {"type": kind,
              "data": {"labels": list(labels or []), "datasets": normalised},
              "options": options}
    return _ok(engine="native-chartjs-config", license="MIT", config=config,
               json=json.dumps(config, ensure_ascii=False),
               note="Chart.js config generated natively; upstream JS not copied.")


def datashader_aggregate(points=None, agg="count", xbins=12, ybins=12):
    """Real 2-D binning with count/sum/mean plus a Datashader pipeline spec."""
    method = str(agg or "count").lower()
    if method not in ("count", "sum", "mean"):
        return _err("unsupported aggregation", supported=["count", "sum", "mean"])
    try:
        xbins = max(2, min(int(xbins), 200))
        ybins = max(2, min(int(ybins), 200))
    except (TypeError, ValueError):
        return _err("xbins and ybins must be integers")
    parsed = []
    for index, point in enumerate(points or []):
        if isinstance(point, dict):
            x, y, value = point.get("x"), point.get("y"), point.get("v", 1)
        elif isinstance(point, (list, tuple)) and len(point) >= 2:
            x, y, value = point[0], point[1], (point[2] if len(point) > 2 else 1)
        else:
            return _err("point must be [x, y] or {'x': x, 'y': y}", index=index)
        try:
            x, y, value = float(x), float(y), float(value)
        except (TypeError, ValueError):
            return _err("point coordinates must be numeric", index=index)
        parsed.append((x, y, value))
    if not parsed:
        return _err("no points supplied")
    xs = [p[0] for p in parsed]
    ys = [p[1] for p in parsed]
    xmin, xmax = min(xs), max(xs)
    ymin, ymax = min(ys), max(ys)
    if xmax == xmin:
        xmax = xmin + 1.0
    if ymax == ymin:
        ymax = ymin + 1.0
    totals = [[0.0] * xbins for _ in range(ybins)]
    counts = [[0] * xbins for _ in range(ybins)]
    for x, y, value in parsed:
        ix = min(xbins - 1, max(0, int((x - xmin) / (xmax - xmin) * xbins)))
        iy = min(ybins - 1, max(0, int((y - ymin) / (ymax - ymin) * ybins)))
        totals[iy][ix] += (1.0 if method == "count" else value)
        counts[iy][ix] += 1
    if method == "mean":
        totals = [[(totals[iy][ix] / counts[iy][ix] if counts[iy][ix] else 0.0)
                   for ix in range(xbins)] for iy in range(ybins)]
    pipeline = {
        "canvas": {"plot_width": xbins, "plot_height": ybins,
                   "x_range": [xmin, xmax], "y_range": [ymin, ymax]},
        "aggregate": method, "shade": "eq_hist", "return_pixels": True,
    }
    return _ok(engine="native-datashader-aggregate", license="BSD-3-Clause",
               aggregation=method, total_points=len(parsed), grid=totals,
               pipeline=pipeline,
               note="Pure-Python binning; Datashader package stays optional.")


def holoviews_element(kind="Scatter", data=None, dims=None, opts=None):
    """Build a declarative HoloViews element spec and equivalent Python code."""
    element = str(kind or "Scatter").strip()
    if element not in _HV_KINDS:
        return _err("unsupported HoloViews element", supported=sorted(_HV_KINDS))
    rows = list(data or [])
    dimensions = list(dims or [])
    if rows and not dimensions:
        first = rows[0]
        dimensions = list(first.keys()) if isinstance(first, dict) else ["x", "y"]
    sample = [dict(r) if isinstance(r, dict) else {"x": r[0], "y": r[1]}
              for r in rows[:5]]
    options = dict(opts) if isinstance(opts, dict) else {}
    arguments = ", ".join("%s=%r" % (k, v) for k, v in options.items())
    code = "hv.%s(data, vdims=%r).opts(%s)" % (element, dimensions, arguments)
    return _ok(engine="native-holoviews-spec", license="BSD-3-Clause",
               element=element, dimensions=dimensions, rows=len(rows),
               sample=sample, code=code,
               note="HoloViews spec only; upstream package not required.")


def panel_dashboard(title="OKTIMAS Dashboard", components=None):
    """Build a Panel dashboard spec with executable construction code."""
    objects = []
    for index, item in enumerate(components or []):
        if not isinstance(item, dict):
            return _err("each component must be a dict", index=index)
        kind = str(item.get("kind") or "markdown").lower()
        if kind not in ("markdown", "plot", "button", "slider", "table", "text"):
            return _err("unsupported component kind",
                        supported=["markdown", "plot", "button", "slider", "table", "text"],
                        index=index)
        objects.append({"kind": kind,
                        "name": str(item.get("name") or "obj-%d" % (index + 1)),
                        "value": item.get("value", "")})
    lines = ["import panel as pn", "pn.extension()", "objects = ["]
    for item in objects:
        kind = item["kind"]
        if kind == "markdown":
            lines.append("pn.pane.Markdown(%r)," % str(item["value"]))
        elif kind == "plot":
            lines.append("pn.pane.Plotly(%r)," % (item["value"],))
        elif kind == "button":
            lines.append("pn.widgets.Button(name=%r)," % item["name"])
        elif kind == "slider":
            lines.append("pn.widgets.IntSlider(name=%r, start=0, end=100, value=%d),"
                         % (item["name"], int(item.get("value") or 0)))
        elif kind == "table":
            lines.append("pn.widgets.Tabulator(%r)," % (item["value"],))
        else:
            lines.append("pn.pane.Str(%r)," % str(item["value"]))
    lines.append("]")
    lines.append("pn.Column(%r, *objects).servable()" % str(title))
    return _ok(engine="native-panel-dashboard", license="BSD-3-Clause",
               title=str(title), components=objects,
               code="\n".join(lines) + "\n",
               note="Existing brain/panel_integration.py memory bridge is reused.")


def plotnine_spec(data=None, mapping=None, geom="point", title=""):
    """Build a ggplot-style plotnine expression from an aes mapping."""
    name = str(geom or "point").lower()
    if name not in _PLOTNINE_GEOMS:
        return _err("unsupported geom", supported=sorted(_PLOTNINE_GEOMS))
    aes_map = dict(mapping) if isinstance(mapping, dict) else {}
    args = ", ".join("%s=%r" % (key, str(value)) for key, value in aes_map.items())
    expression = "ggplot(data, aes(%s)) + geom_%s()" % (args, name)
    if title:
        expression += " + labs(title=%r)" % str(title)
    return _ok(engine="native-plotnine-spec", license="MIT", geom=name,
               mapping=aes_map, rows=len(data or []), code=expression,
               note="plotnine spec generated natively; package stays optional.")


# ---------------------------------------------------------------------------
# 106-115  Presentations and documentation sites
# ---------------------------------------------------------------------------

def marp_deck(slides=None, theme="default", title=""):
    """Generate Marp-compatible Markdown with frontmatter and slide breaks."""
    rows, error = _rows(slides)
    if error:
        return error
    front = ["---", "marp: true", "theme: %s" % str(theme), "paginate: true"]
    if title:
        front.append("title: %s" % str(title))
    front.append("---")
    parts = []
    for index, row in enumerate(rows):
        heading = "# %s" % row["title"] if index == 0 else "---\n\n## %s" % row["title"]
        parts.append("%s\n\n%s" % (heading, row["content"]))
    markdown = "\n\n".join(front + parts) + "\n"
    return _ok(engine="native-marp-deck", license="MIT", slides=len(rows),
               markdown=markdown,
               note="Existing brain/marp_integration.py memory bridge is reused.")


def reveal_deck(slides=None, theme="black", title=""):
    """Generate a self-contained reveal.js HTML string (CDN links only)."""
    if str(theme) not in ("black", "white", "league", "beige", "blood", "moon", "night", "serif", "simple", "solarized"):
        return _err("unsupported reveal.js theme")
    rows, error = _rows(slides)
    if error:
        return error
    sections = []
    for row in rows:
        note = ""
        if "<notes>" in row["content"]:
            body, _, notes = row["content"].partition("<notes>")
            note = "<aside class='notes'>%s</aside>" % html.escape(notes.replace("</notes>", ""))
        else:
            body = row["content"]
        text = html.escape(body).replace("\n", "<br/>")
        sections.append("<section><h2>%s</h2><p>%s</p>%s</section>"
                        % (html.escape(row["title"]), text, note))
    document = (
        "<!doctype html><html lang='en'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width, initial-scale=1'>"
        "<title>%s</title>"
        "<link rel='stylesheet' href='https://cdn.jsdelivr.net/npm/reveal.js@5/dist/reveal.css'>"
        "<link rel='stylesheet' href='https://cdn.jsdelivr.net/npm/reveal.js@5/dist/theme/%s.css'>"
        "</head><body><div class='reveal'><div class='slides'>%s</div></div>"
        "<script src='https://cdn.jsdelivr.net/npm/reveal.js@5/dist/reveal.js'></script>"
        "<script>Reveal.initialize();</script></body></html>"
    ) % (html.escape(str(title)), html.escape(str(theme)), "".join(sections))
    return _ok(engine="native-reveal-deck", license="MIT", slides=len(rows),
               html=document,
               note="HTML text only; no network fetch and no upstream JS copied.")


def slidev_deck(slides=None, theme="default", title=""):
    """Generate Slidev Markdown with YAML frontmatter."""
    rows, error = _rows(slides)
    if error:
        return error
    frontmatter = "---\ntheme: %s\ntitle: %s\n---\n" % (str(theme), str(title))
    body = "\n\n---\n\n".join("# %s\n\n%s" % (row["title"], row["content"])
                              for row in rows)
    return _ok(engine="native-slidev-deck", license="MIT", slides=len(rows),
               markdown=frontmatter + "\n" + body + "\n",
               note="Existing brain/slidev_integration.py memory bridge is reused.")


def quarto_doc(title="", format="html", content="", code_blocks=None):
    """Generate a Quarto .qmd document with YAML frontmatter."""
    target = str(format or "html").lower()
    if target not in ("html", "pdf", "docx", "revealjs", "markdown"):
        return _err("unsupported Quarto format",
                    supported=["html", "pdf", "docx", "revealjs", "markdown"])
    front = ["---", "title: %s" % json.dumps(str(title)),
             "format: %s" % target, "---", ""]
    body = str(content or "")
    for index, block in enumerate(code_blocks or []):
        if not isinstance(block, dict):
            return _err("each code block must be a dict", index=index)
        language = str(block.get("language") or "python")
        body += "\n\n```%s\n%s\n```" % (language, str(block.get("code") or ""))
    qmd = "\n".join(front) + body + "\n"
    return _ok(engine="native-quarto-doc", license="MIT", format=target,
               qmd=qmd, files={"document.qmd": qmd},
               note="Existing brain/quarto_cli_integration.py bridge is reused.")


def sphinx_project(title="OKTIMAS Docs", author="OKTIMAS", pages=None):
    """Generate a minimal, buildable Sphinx source tree as a file map."""
    rows, error = _rows(pages)
    if error:
        return error
    conf = ("project = %r\nauthor = %r\nextensions = []\n"
            "html_theme = 'alabaster'\n" % (str(title), str(author)))
    index = [".. %s documentation master file" % title, "",
             "=" * max(3, len(str(title))), str(title),
             "=" * max(3, len(str(title))), "",
             ".. toctree::", "   :maxdepth: 2", ""]
    index.extend("   %s" % row["name"] for row in rows)
    files = {"conf.py": conf, "index.rst": "\n".join(index) + "\n"}
    for row in rows:
        underline = "=" * max(3, len(row["title"]))
        files["%s.rst" % row["name"]] = "%s\n%s\n\n%s\n" % (
            row["title"], underline, row["content"])
    return _ok(engine="native-sphinx-project", license="BSD-2-Clause",
               files=files, pages=len(rows),
               note="Sphinx source scaffold only; upstream Python not copied.")


def mkdocs_project(site_name="OKTIMAS Docs", pages=None):
    """Generate mkdocs.yml plus docs pages as a file map."""
    rows, error = _rows(pages)
    if error:
        return error
    lines = ["site_name: %s" % json.dumps(str(site_name)),
             "nav:", "  - Home: index.md"]
    lines.extend("  - %s: %s.md" % (row["title"], row["name"]) for row in rows)
    files = {"mkdocs.yml": "\n".join(lines) + "\n",
             "docs/index.md": "# %s\n" % site_name}
    for row in rows:
        files["docs/%s.md" % row["name"]] = "# %s\n\n%s\n" % (
            row["title"], row["content"])
    return _ok(engine="native-mkdocs-project", license="BSD-2-Clause",
               files=files, pages=len(rows),
               note="Existing brain/mkdocs_integration.py bridge is reused.")


def mkdocs_material_config(site_name="OKTIMAS Docs", palette="indigo",
                           features=None, plugins=None):
    """Generate a Material for MkDocs theme configuration block."""
    colour = str(palette or "indigo").lower()
    if colour not in _MATERIAL_PALETTES:
        return _err("unsupported Material palette", supported=sorted(_MATERIAL_PALETTES))
    feature_list = list(features or ["navigation.top", "content.code.copy"])
    plugin_list = list(plugins or ["search"])
    lines = ["site_name: %s" % json.dumps(str(site_name)),
             "theme:", "  name: material", "  palette:",
             "    primary: %s" % colour, "    accent: %s" % colour,
             "  features:"]
    lines.extend("    - %s" % str(item) for item in feature_list)
    lines.append("plugins:")
    lines.extend("  - %s" % str(item) for item in plugin_list)
    config = "\n".join(lines) + "\n"
    return _ok(engine="native-mkdocs-material-config", license="MIT",
               palette=colour, config=config, files={"mkdocs.yml": config},
               note="Theme config only; upstream theme assets not copied.")


def docusaurus_site(site_name="OKTIMAS Docs", docs=None, url="", base_url="/"):
    """Generate a minimal Docusaurus site config, sidebar and docs pages."""
    rows, error = _rows(docs)
    if error:
        return error
    config = (
        "export default {\n"
        "  title: %s,\n"
        "  url: %s,\n"
        "  baseUrl: %s,\n"
        "  favicon: 'img/favicon.ico',\n"
        "  onBrokenLinks: 'warn',\n"
        "  presets: [['@docusaurus/preset-classic', { docs: { sidebarPath: "
        "'./sidebars.js' } }]],\n"
        "};\n"
    ) % (json.dumps(str(site_name)), json.dumps(str(url)), json.dumps(str(base_url)))
    files = {
        "docusaurus.config.js": config,
        "sidebars.js": "export default { docsSidebar: [{ type: 'autogenerated', dirName: '.' }] };\n",
    }
    for row in rows:
        files["docs/%s.md" % row["name"]] = (
            "---\nid: %s\ntitle: %s\n---\n\n%s\n"
            % (row["name"], json.dumps(row["title"]), row["content"]))
    return _ok(engine="native-docusaurus-site", license="MIT",
               repo_note="facebook/docusaurus (canonical upstream now meta/docusaurus)",
               files=files, pages=len(rows),
               note="Existing Docusaurus bridges are reused; no JS source copied.")


def mdbook_project(title="OKTIMAS Book", chapters=None):
    """Generate book.toml, SUMMARY.md and chapter files for mdBook."""
    rows, error = _rows(chapters)
    if error:
        return error
    book_toml = ("[book]\ntitle = %s\nauthors = [\"OKTIMAS\"]\nlanguage = \"en\"\n"
                 % json.dumps(str(title)))
    summary = ["# Summary", "", "[Introduction](./intro.md)", ""]
    summary.extend("- [%s](./%s.md)" % (row["title"], row["name"]) for row in rows)
    files = {"book.toml": book_toml,
             "src/SUMMARY.md": "\n".join(summary) + "\n",
             "src/intro.md": "# %s\n" % title}
    for row in rows:
        files["src/%s.md" % row["name"]] = "# %s\n\n%s\n" % (
            row["title"], row["content"])
    return _ok(engine="native-mdbook-project", license="MPL-2.0",
               files=files, pages=len(rows),
               safety="MPL-2.0 is file-level copyleft; no upstream Rust source vendored.",
               note="Generated book source only; install mdBook separately.")


def vitepress_site(title="OKTIMAS Docs", description="", pages=None):
    """Generate a VitePress config plus markdown pages."""
    rows, error = _rows(pages)
    if error:
        return error
    config = (
        "export default {\n"
        "  title: %s,\n"
        "  description: %s,\n"
        "  themeConfig: { nav: [] },\n"
        "};\n"
    ) % (json.dumps(str(title)), json.dumps(str(description)))
    files = {".vitepress/config.js": config,
             "index.md": "# %s\n\n%s\n" % (title, description)}
    for row in rows:
        files["%s.md" % row["name"]] = "# %s\n\n%s\n" % (
            row["title"], row["content"])
    return _ok(engine="native-vitepress-site", license="MIT",
               files=files, pages=len(rows),
               note="VitePress config scaffold; upstream JS not copied.")


# ---------------------------------------------------------------------------
# 116-120  Documents / PDF
# ---------------------------------------------------------------------------

def docx_template_spec(fields=None, data=None, sample_text=""):
    """Build docx-template Jinja-style tags and render a text preview."""
    values = dict(data) if isinstance(data, dict) else {}
    names = [str(field) for field in (fields or [])]
    if not names and values:
        names = list(values.keys())
    for name in names:
        if not re.fullmatch(r"[A-Za-z_]\w*", name):
            return _err("invalid template field name", field=name)
    text = str(sample_text or " ".join("{{ %s }}" % name for name in names))
    rendered = re.sub(
        r"{{\s*([A-Za-z_]\w*)\s*}}",
        lambda match: str(values.get(match.group(1), match.group(0))), text)
    tags = [{"field": name, "tag": "{{ %s }}" % name,
             "value": str(values.get(name, ""))} for name in names]
    return _ok(engine="native-docx-template-spec", license="LGPL-2.1",
               tags=tags, template_text=text, rendered_text=rendered,
               safety="Upstream python-docx-template is LGPL-2.1; keep it external.",
               note="Text-level template spec; no upstream code copied.")


def carbone_template(fields=None, data=None, format="json"):
    """Build a Carbone-style placeholder template and preview text."""
    kind = str(format or "json").lower()
    if kind not in ("json", "xml", "html"):
        return _err("unsupported Carbone template format",
                    supported=["json", "xml", "html"])
    values = dict(data) if isinstance(data, dict) else {}
    names = [str(field) for field in (fields or [])]
    if not names and values:
        names = list(values.keys())
    for name in names:
        if not re.fullmatch(r"[A-Za-z_]\w*", name):
            return _err("invalid Carbone field name", field=name)
    if kind == "json":
        template = json.dumps({name: "<%" + "=" + name + "%>" for name in names},
                              ensure_ascii=False)
        preview = json.dumps({name: str(values.get(name, "")) for name in names},
                             ensure_ascii=False)
    else:
        tag = "xml" if kind == "xml" else "html"
        template = "<%s>%s</%s>" % (
            tag, "".join("<%s><%%=%s></%s>" % (name, name, name) for name in names), tag)
        preview = "<%s>%s</%s>" % (
            tag, "".join("<%s>%s</%s>" % (name, html.escape(str(values.get(name, ""))), name)
                         for name in names), tag)
    return _ok(engine="native-carbone-template", license="custom (NOASSERTION)",
               format=kind, template=template, preview=preview, fields=names,
               safety=("Carbone community license restricts hosted document-generator "
                       "services and competing document generators. No upstream code "
                       "copied; explicit review required before upstream use."),
               note="Scaffold only; Carbone renderer is never invoked automatically.")


def pdfmake_doc(title="", paragraphs=None, page_size="A4", font_size=12,
                align="left"):
    """Build a valid pdfmake document definition."""
    alignment = str(align or "left").lower()
    if alignment not in ("left", "center", "right", "justify"):
        return _err("unsupported alignment",
                    supported=["left", "center", "right", "justify"])
    try:
        size = int(font_size)
    except (TypeError, ValueError):
        return _err("font_size must be an integer")
    size = max(6, min(size, 72))
    content = [{"text": str(title), "style": "title", "alignment": alignment}]
    content.extend({"text": str(item), "alignment": alignment}
                   for item in (paragraphs or []))
    definition = {
        "content": content,
        "styles": {"title": {"fontSize": size + 8, "bold": True}},
        "defaultStyle": {"fontSize": size},
        "pageSize": str(page_size),
    }
    return _ok(engine="native-pdfmake-doc", license="MIT",
               definition=definition,
               json=json.dumps(definition, ensure_ascii=False),
               note="pdfmake definition JSON; upstream JS not copied.")


def jspdf_script(title="", lines=None, filename="output.pdf", x=10, y=20):
    """Generate jsPDF source text (never executed by OKTIMAS)."""
    try:
        x = int(x)
        y = int(y)
    except (TypeError, ValueError):
        return _err("x and y must be integers")
    source = ["import { jsPDF } from 'jspdf';", "const doc = new jsPDF();",
              "doc.text(%s, %d, %d);" % (json.dumps(str(title)), x, y)]
    for line in lines or []:
        y += 10
        source.append("doc.text(%s, %d, %d);" % (json.dumps(str(line)), x, y))
    source.append("doc.save(%s);" % json.dumps(str(filename)))
    return _ok(engine="native-jspdf-script", license="MIT",
               script="\n".join(source) + "\n", lines=len(lines or []),
               note="Generated JS text only; no execution and no upstream copy.")


def pdf_lib_script(title="", lines=None, filename="output.pdf", font="Helvetica"):
    """Generate pdf-lib source text (never executed by OKTIMAS)."""
    family = str(font or "Helvetica")
    if family not in _PDF_FONTS:
        return _err("unsupported pdf-lib standard font", supported=sorted(_PDF_FONTS))
    source = [
        "import { PDFDocument, StandardFonts, rgb } from 'pdf-lib';",
        "import fs from 'fs';",
        "const pdfDoc = await PDFDocument.create();",
        "const page = pdfDoc.addPage([595, 842]);",
        "const font = await pdfDoc.embedFont(StandardFonts.%s);" % family,
        "let y = 800;",
        "page.drawText(%s, { x: 50, y, size: 18, font, color: rgb(0, 0, 0) });"
        % json.dumps(str(title)),
    ]
    for line in lines or []:
        source.append("y -= 24;")
        source.append("page.drawText(%s, { x: 50, y, size: 12, font, "
                      "color: rgb(0, 0, 0) });" % json.dumps(str(line)))
    source.extend([
        "const bytes = await pdfDoc.save();",
        "fs.writeFileSync(%s, bytes);" % json.dumps(str(filename)),
        "console.log('saved ' + bytes.length + ' bytes');",
    ])
    return _ok(engine="native-pdf-lib-script", license="MIT",
               script="\n".join(source) + "\n", lines=len(lines or []),
               note="Generated JS text only; no execution and no upstream copy.")


# ---------------------------------------------------------------------------
# Registry dispatch
# ---------------------------------------------------------------------------

_NATIVE = {
    101: chartjs_config, 102: datashader_aggregate, 103: holoviews_element,
    104: panel_dashboard, 105: plotnine_spec, 106: marp_deck,
    107: reveal_deck, 108: slidev_deck, 109: quarto_doc, 110: sphinx_project,
    111: mkdocs_project, 112: mkdocs_material_config, 113: docusaurus_site,
    114: mdbook_project, 115: vitepress_site, 116: docx_template_spec,
    117: carbone_template, 118: pdfmake_doc, 119: jspdf_script, 120: pdf_lib_script,
}

_PARAM_HINTS = {
    101: ["chart_type", "labels", "datasets", "title"],
    102: ["points", "agg", "xbins", "ybins"],
    103: ["kind", "data", "dims", "opts"],
    104: ["title", "components"],
    105: ["data", "mapping", "geom", "title"],
    106: ["slides", "theme", "title"],
    107: ["slides", "theme", "title"],
    108: ["slides", "theme", "title"],
    109: ["title", "format", "content", "code_blocks"],
    110: ["title", "author", "pages"],
    111: ["site_name", "pages"],
    112: ["site_name", "palette", "features", "plugins"],
    113: ["site_name", "docs", "url", "base_url"],
    114: ["title", "chapters"],
    115: ["title", "description", "pages"],
    116: ["fields", "data", "sample_text"],
    117: ["fields", "data", "format"],
    118: ["title", "paragraphs", "page_size", "align"],
    119: ["title", "lines", "filename"],
    120: ["title", "lines", "filename", "font"],
}


def handle_repo(slug_or_number, op="status", **kwargs):
    """Single entry point used by the tool registry."""
    if isinstance(slug_or_number, int):
        number = slug_or_number
    elif slug_or_number in BY_SLUG:
        number = BY_SLUG[slug_or_number]["n"]
    else:
        try:
            number = int(slug_or_number)
        except (TypeError, ValueError):
            return _err("unknown repo slug", slug=slug_or_number)
    if number not in BY_NUMBER:
        return _err("repo number out of range (101-120)", number=number)
    operation = str(op or "status").lower()
    if operation in ("status", "info", "verify", "help", "list"):
        return _ok(**BY_NUMBER[number])
    kwargs.pop("op", None)
    return _NATIVE[number](**kwargs)


def tool_wave_101_120_viz_docs(op=None, **kwargs):
    """Wave master tool: status/list plus delegated repo calls."""
    target = kwargs.pop("repo", kwargs.pop("slug", None))
    if op is None:
        op = "run" if target is not None else "status"
    operation = str(op or "status").lower()
    if operation in ("status", "list", "verify", "info", "help"):
        return status()
    if target is None:
        return _err("pass repo=<slug or number> for delegated calls")
    return handle_repo(target, op=operation, **kwargs)


def wave_repo_tools():
    """Build TOOLS entries without importing the wider registry."""
    tools = {}

    def make(slug, number):
        def tool(op=None, **kwargs):
            # run_tool() passes only task kwargs, so infer "run" when they exist.
            if op is None:
                op = "run" if kwargs else "status"
            return handle_repo(number, op=op, **kwargs)
        tool.__name__ = "tool_" + slug
        return tool

    for number, slug in SLUGS.items():
        tools[slug] = {
            "func": make(slug, number),
            "desc": ("%s #%d native adapter (%s, %s). op: status | run. "
                     "Pure stdlib, no upstream code copied."
                     % (BY_NUMBER[number]["name"], number,
                        BY_NUMBER[number]["license"], BY_NUMBER[number]["engine"])),
            "params": ["op"] + _PARAM_HINTS[number],
        }
    delegated_params = ["op", "repo"]
    for number in SLUGS:
        for param in _PARAM_HINTS[number]:
            if param not in delegated_params:
                delegated_params.append(param)
    tools["wave_101_120_viz_docs"] = {
        "func": tool_wave_101_120_viz_docs,
        "desc": "Master tool for user list 101-120 (charts/docs/presentations/PDF). op: status | list | run with repo=slug.",
        "params": delegated_params,
    }
    return tools


__all__ = [
    "REPOS", "BY_NUMBER", "BY_SLUG", "SLUGS", "status", "handle_repo",
    "tool_wave_101_120_viz_docs", "wave_repo_tools",
    "chartjs_config", "datashader_aggregate", "holoviews_element",
    "panel_dashboard", "plotnine_spec", "marp_deck", "reveal_deck",
    "slidev_deck", "quarto_doc", "sphinx_project", "mkdocs_project",
    "mkdocs_material_config", "docusaurus_site", "mdbook_project",
    "vitepress_site", "docx_template_spec", "carbone_template",
    "pdfmake_doc", "jspdf_script", "pdf_lib_script",
]
