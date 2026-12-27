"""HTML preview cards for clarifying questions.

Ported from the ask-user-question-previews demo. The original relied on
DOMPurify in the browser; this module sanitizes on the server with an
allowlist so previews can be rendered in a sandboxed iframe safely.
"""
import html
import re
from html.parser import HTMLParser

MAX_PREVIEW_CHARS = 20000
MAX_OUTPUT_CHARS = 8000
MAX_NODES = 400

_DROP_TAGS = {
    "script", "style", "iframe", "object", "embed", "template", "svg", "math",
    "noscript", "form", "input", "button", "textarea", "select", "option",
    "link", "meta", "base", "video", "audio", "source", "canvas",
}
_ALLOWED_TAGS = {
    "div", "span", "p", "b", "strong", "i", "em", "u", "s", "br", "hr",
    "ul", "ol", "li", "h1", "h2", "h3", "h4", "h5", "h6", "small", "code",
    "pre", "table", "thead", "tbody", "tfoot", "tr", "td", "th", "figure",
    "figcaption", "section", "article", "header", "footer",
}
_VOID_TAGS = {"br", "hr"}
_ALLOWED_ATTRS = {"class", "style", "colspan", "rowspan", "title"}
_STYLE_PROPS = {
    "color", "background", "background-color", "background-image",
    "border", "border-top", "border-right", "border-bottom", "border-left",
    "border-color", "border-style", "border-width", "border-radius",
    "font", "font-family", "font-size", "font-style", "font-weight",
    "letter-spacing", "line-height", "text-align", "text-decoration",
    "text-transform", "white-space", "word-break",
    "padding", "padding-top", "padding-right", "padding-bottom", "padding-left",
    "margin", "margin-top", "margin-right", "margin-bottom", "margin-left",
    "width", "height", "min-width", "max-width", "min-height", "max-height",
    "display", "gap", "row-gap", "column-gap", "grid-template-columns",
    "grid-template-rows", "align-items", "align-self", "justify-content",
    "flex", "flex-direction", "flex-wrap", "flex-grow", "flex-shrink",
    "box-shadow", "opacity", "overflow", "aspect-ratio", "vertical-align",
    "list-style", "object-fit",
}
_BLOCKED_VALUE = re.compile(
    r"(?:url\s*\(|expression\s*\(|javascript:|vbscript:|@import|behavior\s*:|"
    r"-moz-binding|position\s*:\s*(?:fixed|absolute|sticky))",
    re.IGNORECASE,
)
_TAG_RE = re.compile(r"<\s*/?\s*([a-zA-Z][a-zA-Z0-9]*)")
_MAX_ATTR_CHARS = 2000


def _clean_style(raw):
    if not raw:
        return ""
    declarations = []
    for chunk in str(raw)[:_MAX_ATTR_CHARS].split(";"):
        if ":" not in chunk:
            continue
        prop, value = chunk.split(":", 1)
        prop = prop.strip().casefold()
        value = value.strip()
        if prop not in _STYLE_PROPS or not value:
            continue
        if _BLOCKED_VALUE.search(value) or "{" in value or "}" in value:
            continue
        declarations.append(f"{prop}: {value}")
    return "; ".join(declarations)


class _PreviewSanitizer(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.stack = []
        self.drop_depth = 0
        self.nodes = 0
        self.length = 0

    def handle_starttag(self, tag, attrs):
        tag = tag.casefold()
        if tag in _DROP_TAGS:
            self.drop_depth += 1
            return
        if self.drop_depth or tag not in _ALLOWED_TAGS:
            return
        if self.nodes >= MAX_NODES or self.length >= MAX_OUTPUT_CHARS:
            return
        clean_attrs = []
        for name, value in attrs:
            name = name.casefold()
            if name not in _ALLOWED_ATTRS or value is None:
                continue
            if name == "style":
                value = _clean_style(value)
                if not value:
                    continue
            elif name == "title":
                value = value[:200]
            elif name in ("colspan", "rowspan"):
                if not value.isdigit() or not 1 <= int(value) <= 50:
                    continue
            else:
                value = value[:200]
            clean_attrs.append(f'{name}="{html.escape(value, quote=True)}"')
        suffix = (" " + " ".join(clean_attrs)) if clean_attrs else ""
        self._append(f"<{tag}{suffix}>")
        self.nodes += 1
        if tag not in _VOID_TAGS:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag.casefold() not in _VOID_TAGS:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        tag = tag.casefold()
        if tag in _DROP_TAGS:
            if self.drop_depth:
                self.drop_depth -= 1
            return
        if self.drop_depth or tag not in self.stack:
            return
        while self.stack:
            open_tag = self.stack.pop()
            self._append(f"</{open_tag}>")
            if open_tag == tag:
                break

    def handle_data(self, data):
        if self.drop_depth:
            return
        if data:
            self._append(html.escape(data[:2000]))

    def _append(self, chunk):
        if self.length >= MAX_OUTPUT_CHARS:
            return
        remaining = MAX_OUTPUT_CHARS - self.length
        chunk = chunk[:remaining]
        self.parts.append(chunk)
        self.length += len(chunk)

    def result(self):
        suffix = "".join(f"</{tag}>" for tag in reversed(self.stack))
        if self.length + len(suffix) <= MAX_OUTPUT_CHARS:
            self.parts.append(suffix)
        return "".join(self.parts)


def sanitize_preview(fragment):
    """Return a safe HTML fragment, or '' when nothing usable remains."""
    text = str(fragment or "").strip()
    if not text:
        return ""
    if len(text) > MAX_PREVIEW_CHARS:
        text = text[:MAX_PREVIEW_CHARS]
    parser = _PreviewSanitizer()
    try:
        parser.feed(text)
        parser.close()
    except Exception:
        return ""
    return parser.result().strip()


def normalize_options(options, allow_previews=True):
    """Validate 2-4 answer options and sanitize optional HTML previews."""
    if not isinstance(options, list) or not 2 <= len(options) <= 4:
        raise ValueError("options must contain 2-4 items")
    clean = []
    for option in options:
        if isinstance(option, str):
            label, description, preview = option.strip(), "", ""
        elif isinstance(option, dict):
            label = str(option.get("label", "")).strip()
            description = str(option.get("description", "")).strip()
            preview = option.get("preview", "") if allow_previews else ""
        else:
            raise ValueError("each option must be text or an object")
        if not label or len(label) > 100 or len(description) > 300:
            raise ValueError("labels are 1-100 chars and descriptions 0-300")
        item = {"label": label, "description": description}
        if preview:
            safe = sanitize_preview(preview)
            if safe:
                item["preview"] = safe
        clean.append(item)

    labels = [item["label"].casefold() for item in clean]
    if len(set(labels)) != len(labels):
        raise ValueError("option labels must be unique")
    return clean


def question_payload(question, options):
    """Validate a full question and return the dashboard payload."""
    text = str(question or "").strip()
    if not text or len(text) > 1000:
        raise ValueError("question must be 1-1000 characters")
    clean = normalize_options(options)
    return {
        "question": text,
        "options": clean,
        "has_previews": any("preview" in item for item in clean),
    }
