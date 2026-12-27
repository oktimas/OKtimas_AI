"""Backend Kit — django/fastapi/laravel (Wave cluster, house-pattern).

Scaffold recipes + best practices + minimal runnable file templates.
Offline-safe.
"""
from __future__ import annotations

RECIPES = {
    "fastapi": {
        "install": "pip install fastapi uvicorn",
        "run": "uvicorn main:app --reload",
        "best": ["Pydantic v2 models", "async route handlers", "APIRouter per domain",
                 "dependency injection for DB sessions"],
        "main.py": ("from fastapi import FastAPI\napp=FastAPI()\n"
                    "@app.get('/')\ndef root(): return {'ok':True}"),
    },
    "django": {
        "install": "pip install django && django-admin startproject mysite",
        "run": "python manage.py runserver",
        "best": ["apps per domain", "class-based views", "ORM migrations always",
                 "settings split base/local/prod"],
        "main.py": "# django-admin startproject mysite && cd mysite && python manage.py runserver",
    },
    "laravel": {
        "install": "composer create-project laravel/laravel myapp",
        "run": "php artisan serve",
        "best": ["Eloquent relations", "Form Requests for validation",
                 "artisan make:* generators", "queue for heavy work"],
        "main.py": "# PHP stack — scaffold via composer; OKTIMAS tracks plan only",
    },
}


def recipe(name: str) -> str:
    r = RECIPES.get(name.lower())
    if not r:
        return "❌ Unknown. Have: " + ", ".join(RECIPES)
    out = [f"⚡ {name.upper()} recipe", "Install: " + r["install"],
           "Run: " + r["run"], "Best:"]
    out += ["  • " + b for b in r["best"]]
    if r.get("main.py"):
        out.append("\n--- starter ---\n" + r["main.py"])
    return "\n".join(out)


if __name__ == "__main__":
    import sys
    print(recipe(sys.argv[1]) if len(sys.argv) > 1 else ", ".join(RECIPES))
