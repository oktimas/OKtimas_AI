"""Interactive clarification questions with a dashboard-provided response handler."""
from contextlib import contextmanager
from contextvars import ContextVar

try:
    from brain.ask_previews import sanitize_preview
except Exception:  # direct script execution
    from ask_previews import sanitize_preview


_request_handler = ContextVar("user_question_request_handler", default=None)


@contextmanager
def request_handler(handler):
    token = _request_handler.set(handler)
    try:
        yield
    finally:
        _request_handler.reset(token)


def ask_user_question(question="", options=None):
    question = str(question or "").strip()
    if not question or len(question) > 1000:
        return "❌ Clarifying question 1-1000 characters ki honi chahiye."
    if not isinstance(options, list) or not 2 <= len(options) <= 4:
        return "❌ 2 se 4 answer options ki list dein."

    clean_options = []
    for option in options:
        if isinstance(option, str):
            label, description, preview = option.strip(), "", ""
        elif isinstance(option, dict):
            label = str(option.get("label", "")).strip()
            description = str(option.get("description", "")).strip()
            preview = option.get("preview", "")
        else:
            return "❌ Har option text ya label/description object hona chahiye."
        if not label or len(label) > 100 or len(description) > 300:
            return "❌ Har option ka label 1-100 aur description 0-300 characters ho."
        item = {"label": label, "description": description}
        if isinstance(preview, str) and preview.strip():
            safe = sanitize_preview(preview)
            if safe:
                item["preview"] = safe
        clean_options.append(item)

    labels = [option["label"].casefold() for option in clean_options]
    if len(set(labels)) != len(labels):
        return "❌ Answer option labels unique hone chahiye."

    handler = _request_handler.get()
    if handler is None:
        return "❌ Interactive choice ke liye local Oktimas dashboard kholna hoga."
    answer = handler(question, clean_options)
    if not isinstance(answer, str) or not answer.strip():
        return "❌ User ka jawab receive nahi hua."
    return answer.strip()
