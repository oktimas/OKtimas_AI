"""OKTIMAS Safe Import Core — ek optional cheez poore agent ko kabhi na gira sake.

Masla (2026-11-28 audit): `brain/tool_registry.py` 308 modules import karta hai.
In me se koi bhi ek module agar import ke waqt koi bhi non-ImportError exception
de (jaise browser_use ka PermissionError on Windows, ya OneDrive cloud-only file
par OSError), to poora registry — yani poora agent — mar jata tha.

Ye module us invariant ko enforce karta hai:

    "Koi bhi optional integration OKTIMAS ke core ko import par nahi gira sakta."

Kaam kaise karta hai:
  1. `preload(spec)` — registry apni source se module list nikalta hai, ye unhe
     try/except (BaseException except KeyboardInterrupt/SystemExit) me import karta hai.
  2. Jo fail ho, uske liye ek STUB module `sys.modules` me daal diya jata hai jiska
     `__getattr__` har naam par ek honest stub callable deta hai:
         {"ok": False, "error": "...", "module": "...", "reason": "import failed"}
     Is se neeche wale `from brain.X import y` statements chalti rehti hain.
  3. Har failure append-only ledger me likhi jati hai (brain/data/import_failures.json)
     taake "kya toota" hamesha pata rahe — chhupa hua kuch nahi.
  4. `OKTIMAS_STRICT_IMPORTS=1` par stub nahi banta, exception seedha uthta hai
     (CI/tests ke liye: silently broken build pakadne ke liye).

Safety: ye module khud kisi bhi haal me raise nahi karta (siwae strict mode ke),
aur koi network/secret touch nahi karta.
"""
from __future__ import annotations

import ast
import json
import os
import sys
import time
import types
import traceback

__all__ = [
    "ImportFailure",
    "failures",
    "clear_failures",
    "record_failure",
    "stub_callable",
    "stub_module",
    "safe_import",
    "preload",
    "modules_imported_by",
    "report_text",
    "report_dict",
    "strict_mode",
    "lazy_bind",
    "imports_with_names",
    "is_lazy_callable",
]

_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_LEDGER = os.path.join(_BASE, "brain", "data", "import_failures.json")
_MAX_LEDGER_ENTRIES = 200
_failures: list["ImportFailure"] = []
_preloaded: list[str] = []
_ok_modules: list[str] = []
_profile: list[tuple[str, float]] = []


class ImportFailure:
    """Ek module import failure ka record (append-only truth)."""

    __slots__ = ("module", "error", "error_type", "ts", "traceback_tail", "stubbed")

    def __init__(self, module: str, error: BaseException, stubbed: bool = True) -> None:
        self.module = module
        self.error_type = type(error).__name__
        self.error = f"{type(error).__name__}: {error}"
        self.ts = time.strftime("%Y-%m-%dT%H:%M:%S")
        try:
            if os.environ.get("OKTIMAS_IMPORT_TRACE", "").strip() in ("1", "true", "yes"):
                self.traceback_tail = traceback.format_exc(limit=8)[-4000:]
            else:
                self.traceback_tail = "".join(
                    traceback.format_exception_only(type(error), error)
                ).strip()[:2000]
        except Exception:
            self.traceback_tail = self.error
        self.stubbed = bool(stubbed)

    def to_dict(self) -> dict:
        return {
            "module": self.module,
            "error_type": self.error_type,
            "error": self.error,
            "ts": self.ts,
            "stubbed": self.stubbed,
        }

    def __repr__(self) -> str:  # pragma: no cover - debug helper
        return f"<ImportFailure {self.module} {self.error}>"


def strict_mode() -> bool:
    return os.environ.get("OKTIMAS_STRICT_IMPORTS", "").strip().lower() in ("1", "true", "yes", "on")


def _ledger_lock():
    """Cross-process advisory lock for the failure ledger (best effort).

    Several agent sessions run tests at the same time; without a lock the
    read-append-replace cycle loses entries (measured 2026-12-17: a probe entry
    vanished between two concurrent verify runs).  Never raises: if the lock
    cannot be taken within 5s the write still happens (honest degradation).
    """
    class _Lock:
        def __enter__(self):
            self._fh = None
            try:
                lock_path = _LEDGER + ".lock"
                os.makedirs(os.path.dirname(lock_path), exist_ok=True)
                self._fh = open(lock_path, "a+b")
                try:
                    import msvcrt  # Windows
                    deadline = time.time() + 5.0
                    while True:
                        try:
                            msvcrt.locking(self._fh.fileno(), msvcrt.LK_NBLCK, 1)
                            break
                        except OSError:
                            if time.time() > deadline:
                                break
                            time.sleep(0.05)
                except ImportError:  # non-Windows: no advisory file lock
                    pass
            except Exception:
                self._fh = None
            return self

        def __exit__(self, *exc):
            if self._fh is not None:
                try:
                    import msvcrt
                    self._fh.seek(0)
                    msvcrt.locking(self._fh.fileno(), msvcrt.LK_UNLCK, 1)
                except Exception:
                    pass
                try:
                    self._fh.close()
                except Exception:
                    pass
            return False

    return _Lock()


def _ledger_write(failure: ImportFailure) -> None:
    """Best-effort ledger append. Kabhi raise nahi karta."""
    try:
        os.makedirs(os.path.dirname(_LEDGER), exist_ok=True)
        with _ledger_lock():
            data = []
            if os.path.isfile(_LEDGER):
                try:
                    with open(_LEDGER, encoding="utf-8") as fh:
                        loaded = json.load(fh)
                    if isinstance(loaded, list):
                        data = loaded
                    elif isinstance(loaded, dict) and isinstance(loaded.get("failures"), list):
                        data = loaded["failures"]
                except Exception:
                    data = []
            data.append(failure.to_dict())
            data = data[-_MAX_LEDGER_ENTRIES:]
            tmp = _LEDGER + ".tmp"
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump(data, fh, indent=1, ensure_ascii=False)
            os.replace(tmp, _LEDGER)
    except Exception:
        pass


def record_failure(module: str, error: BaseException, stubbed: bool = True) -> ImportFailure:
    failure = ImportFailure(module, error, stubbed=stubbed)
    _failures.append(failure)
    _ledger_write(failure)
    return failure


def failures() -> list[ImportFailure]:
    return list(_failures)


def clear_failures() -> None:
    """Sirf in-memory clear (ledger history kabhi delete nahi hoti)."""
    _failures.clear()


def stub_callable(module: str, name: str, error: str = "import failed"):
    """Failed tool ke liye honest callable — call par saaf jawab, crash nahi.

    Self-healing: agar pehli call par module ab import ho sakta hai (maslan
    circular-import ka waqt guzar gaya ho), to stub asli function resolve kar
    ke usi call ko aage bhej deta hai. Yehi "kabhi na marne wala" core hai.
    """
    state: dict = {"fn": None, "resolved": False}

    def _stub(*args, **kwargs):
        fn = state.get("fn")
        if not state["resolved"]:
            state["resolved"] = True
            fn = _resolve_later(module, name)
            state["fn"] = fn
        if fn is None:
            return {
                "ok": False,
                "module": module,
                "function": name,
                "error": error,
                "reason": "integration unavailable — `python -m brain.doctor` dekho",
            }
        return fn(*args, **kwargs)

    _stub.__name__ = f"stub_{name}"
    _stub.__qualname__ = f"stub.{module}.{name}"
    _stub.__doc__ = f"STUB: {module}.{name} import nahi ho saka — {error}"
    _stub._oktimas_stub = True  # type: ignore[attr-defined]
    _stub._oktimas_module = module  # type: ignore[attr-defined]
    return _stub


def _resolve_later(module: str, name: str):
    """Call-time retry: stub hata kar asli module dobara import karo."""
    import importlib

    current = sys.modules.get(module)
    if current is not None and getattr(current, "_oktimas_stub", False):
        sys.modules.pop(module, None)
    try:
        real = importlib.import_module(module)
    except KeyboardInterrupt:
        raise
    except BaseException as exc:  # noqa: BLE001
        # stub wapas rakho taake baaki imports na tootein
        sys.modules[module] = stub_module(module, f"{type(exc).__name__}: {exc}")
        return None
    return getattr(real, name, None)


def stub_module(name: str, error: str) -> types.ModuleType:
    """Ek failed module ki jagah sys.modules me baithne wala stub module."""
    mod = types.ModuleType(name)
    mod.__doc__ = f"OKTIMAS stub for {name} — import failed: {error}"

    def _getattr(attr: str):
        if attr.startswith("__") and attr.endswith("__"):
            raise AttributeError(attr)
        return stub_callable(name, attr, error)

    mod.__getattr__ = _getattr  # type: ignore[attr-defined]
    mod._oktimas_stub = True  # type: ignore[attr-defined]
    mod._oktimas_error = error  # type: ignore[attr-defined]
    mod._oktimas_available = False  # type: ignore[attr-defined]
    return mod


def is_stub(obj) -> bool:
    """Public helper: koi bhi object stub hai ya asli."""
    try:
        return bool(getattr(obj, "_oktimas_stub", False))
    except Exception:
        return False


class LazyCallable:
    """Deferred binding: module sirf pehli call par import hota hai.

    Bhaari integrations (autogen, litellm, langgraph, haystack...) registry ke
    import par 90s se zyada le rahe the. Ye proxy TOOLS dict me wahi function
    ki tarah baithta hai, lekin asli module tab kholta hai jab tool chalaya jaye.
    Import fail ho to wahi honest stub response deta hai — crash nahi.
    """

    __slots__ = ("_module", "_name", "_state")

    def __init__(self, module: str, name: str) -> None:
        self._module = module
        self._name = name
        self._state: dict = {"fn": None}

    def _resolve(self):
        fn = self._state.get("fn")
        if fn is not None:
            return fn
        mod, _failure = safe_import(self._module)
        try:
            fn = getattr(mod, self._name)
        except Exception:  # pragma: no cover - stub modules never raise here
            fn = stub_callable(self._module, self._name)
        self._state["fn"] = fn
        return fn

    def __call__(self, *args, **kwargs):
        return self._resolve()(*args, **kwargs)

    def __getattr__(self, item):
        if item.startswith("__") and item.endswith("__"):
            raise AttributeError(item)
        return getattr(self._resolve(), item)

    @property
    def __signature__(self):
        try:
            import inspect

            return inspect.signature(self._resolve())
        except Exception:
            return None

    def __repr__(self) -> str:  # pragma: no cover - debug helper
        return f"<lazy {self._module}.{self._name}>"


def lazy_bind(module: str, names: tuple[str, ...] | list[str] | str) -> tuple:
    """`from module import (a, b, c)` ka lazy equivalent."""
    if isinstance(names, str):
        names = (names,)
    return tuple(LazyCallable(module, name) for name in names)


def is_lazy_callable(value: object) -> bool:
    """True for deferred bindings; callers must not introspect/resolve them at boot."""
    return isinstance(value, LazyCallable)


def safe_import(module: str, stub: bool | None = None):
    """Module import karo; failure par stub (ya strict mode me raise).

    Returns (module_object, failure_or_None).
    """
    stub = (not strict_mode()) if stub is None else stub
    if module in sys.modules:
        existing = sys.modules[module]
        if getattr(existing, "_oktimas_stub", False):
            return existing, None
        return existing, None
    try:
        imported = __import__(module, fromlist=["*"])
        if module not in _ok_modules:
            _ok_modules.append(module)
        return imported, None
    except KeyboardInterrupt:
        raise
    except SystemExit:
        raise
    except BaseException as exc:  # noqa: BLE001 — jaan bujh kar sab pakadna hai
        failure = record_failure(module, exc, stubbed=stub)
        if not stub:
            raise
        placeholder = stub_module(module, failure.error)
        sys.modules[module] = placeholder
        return placeholder, failure


def imports_with_names(
    path: str,
    prefixes: tuple[str, ...] = ("brain.", "tools."),
    include_lazy: bool = True,
) -> dict[str, list[str]]:
    """Module-level imports ka {module: [names]} — name-level verification ke liye.

    `from brain.actual_integration import (a, b, c)` me agar module import ho jaye
    magar `c` missing ho (adhoore hydrate/generated file), to `from ... import`
    ImportError deta hai aur poora registry gir jata hai. Is map se preload
    missing names ko stub kar sakta hai.

    ``include_lazy=True`` (default) reports ``lazy_bind`` dependencies for static
    audits. Pass ``False`` when the map feeds eager ``preload`` so lazy modules
    stay genuinely lazy at runtime.
    """
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            tree = ast.parse(fh.read())
    except Exception:
        return {}
    out: dict[str, list[str]] = {}

    def lazy_bind_info(call: ast.Call):
        """Recognise `lazy_bind("brain.x", ("a", "b"))` as a real dependency."""
        func = call.func
        func_name = (func.attr if isinstance(func, ast.Attribute)
                     else func.id if isinstance(func, ast.Name) else "")
        if func_name != "lazy_bind" or not call.args:
            return None
        first = call.args[0]
        if not isinstance(first, ast.Constant) or not isinstance(first.value, str):
            return None
        module = first.value
        if not module.startswith(prefixes):
            return None
        names: list[str] = []
        if len(call.args) > 1:
            arg = call.args[1]
            if isinstance(arg, (ast.Tuple, ast.List)):
                names = [e.value for e in arg.elts
                         if isinstance(e, ast.Constant) and isinstance(e.value, str)]
            elif isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                names = [arg.value]
        return module, names

    def walk_body(nodes) -> None:
        for node in nodes:
            if isinstance(node, ast.ImportFrom) and node.module and node.module.startswith(prefixes):
                names = out.setdefault(node.module, [])
                for alias in node.names:
                    if alias.name != "*" and alias.name not in names:
                        names.append(alias.name)
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name.startswith(prefixes):
                        out.setdefault(alias.name, [])
            elif isinstance(node, (ast.Assign, ast.AnnAssign, ast.Expr)):
                value = getattr(node, "value", None)
                if isinstance(value, ast.Call) and include_lazy:
                    info = lazy_bind_info(value)
                    if info:
                        module, names = info
                        bucket = out.setdefault(module, [])
                        for name in names:
                            if name not in bucket:
                                bucket.append(name)
            elif isinstance(node, (ast.Try, ast.If, ast.With)):
                walk_body(node.body)
                for handler in getattr(node, "handlers", []) or []:
                    walk_body(handler.body)
                walk_body(getattr(node, "orelse", []) or [])
                walk_body(getattr(node, "finalbody", []) or [])

    walk_body(tree.body)
    return out


def _shim_module(real: types.ModuleType, missing: list[str], module_name: str) -> types.ModuleType:
    """Asli module ko chhupa kar missing names ke liye stub dene wala shim.

    Real module ke sab attributes waise hi milte hain; jo names missing hain unke
    liye honest stub callable. Ye partial/adhoore modules ko core torrne se rokta hai.
    """
    error = f"module '{module_name}' imported but missing: {', '.join(sorted(missing)[:8])}"
    shim = types.ModuleType(module_name)
    shim.__doc__ = f"OKTIMAS shim for {module_name} (partial module)"
    shim._oktimas_shim = True  # type: ignore[attr-defined]
    shim._oktimas_real = real  # type: ignore[attr-defined]
    shim._oktimas_missing = sorted(missing)  # type: ignore[attr-defined]

    def _getattr(item: str):
        if item.startswith("_oktimas_"):
            raise AttributeError(item)
        try:
            return getattr(real, item)
        except AttributeError:
            if item in missing:
                return stub_callable(module_name, item, error)
            raise

    shim.__getattr__ = _getattr  # type: ignore[attr-defined]
    return shim


def verify_names(module_name: str, names: list[str]) -> list[str]:
    """Imported module me names mojood hain? Missing list wapas."""
    mod = sys.modules.get(module_name)
    if mod is None or getattr(mod, "_oktimas_stub", False):
        return []
    missing = []
    for name in names:
        try:
            getattr(mod, name)
        except AttributeError:
            missing.append(name)
        except Exception:
            missing.append(name)
    return missing


def all_imports_in(path: str, prefixes: tuple[str, ...] = ("brain.", "tools.")) -> list[str]:
    """Poora AST walk — function-level imports bhi (deep audits ke liye, slow)."""
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            tree = ast.parse(fh.read())
    except Exception:
        return []
    found: list[str] = []
    seen: set[str] = set()
    for node in ast.walk(tree):
        names: list[str] = []
        if isinstance(node, ast.ImportFrom) and node.module:
            names = [node.module]
        elif isinstance(node, ast.Import):
            names = [alias.name for alias in node.names]
        for name in names:
            if name.startswith(prefixes) and name not in seen:
                seen.add(name)
                found.append(name)
    return found


def undefined_module_names(path: str) -> list[str]:
    """Module me jo naam use hote hain magar kabhi define/import nahi hote (NameError).

    symtable se — ye un generated registry entries ko pakadta hai jo aise functions
    maangte hain jo kabhi import hi nahi hue (2026-11-28: 30 naamon ka case).
    """
    import symtable

    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            src = fh.read()
        table = symtable.symtable(src, path, "exec")
    except Exception:
        return []
    builtins = set(dir(__builtins__)) if not isinstance(__builtins__, dict) else set(__builtins__)
    out = []
    for sym in table.get_symbols():
        name = sym.get_name()
        if not sym.is_referenced():
            continue
        if sym.is_assigned() or sym.is_imported() or sym.is_parameter():
            continue
        if name in builtins or name in ("__file__", "__name__", "__doc__", "__package__"):
            continue
        out.append(name)
    return out


def guess_module_for_name(name: str, module_names: list[str]) -> str:
    """`invoiceninja_create_product` → `brain.invoiceninja_integration` (best effort)."""
    best = ""
    best_len = 0
    for mod in module_names:
        stem = mod.rsplit(".", 1)[-1]
        for suffix in ("_integration", "_layer", "_tool"):
            if stem.endswith(suffix):
                stem = stem[: -len(suffix)]
        if stem and name.startswith(stem) and len(stem) > best_len:
            best, best_len = mod, len(stem)
    return best


def modules_imported_by(path: str, prefixes: tuple[str, ...] = ("brain.", "tools.")) -> list[str]:
    """Sirf module-level imported module names (backward-compat helper)."""
    return list(imports_with_names(path, prefixes).keys())


def preload(modules) -> dict:
    """List/dict ko safe import karo + name-level verification.

    `dict` doge to har module ke expected names bhi check honge: module import ho
    jaye magar kuch names missing hon (adhoore/partial files), to shim module
    laga diya jata hai — `from X import a, b, c` phir bhi chalta hai.

    Returns summary: {"total","ok","failed","missing_names","partial"}.
    """
    _preloaded.clear()
    _profile.clear()
    spec = modules if isinstance(modules, dict) else {m: [] for m in modules}
    missing_names: dict[str, list[str]] = {}
    start = time.perf_counter()
    for mod, names in spec.items():
        if mod in _preloaded:
            continue
        _preloaded.append(mod)
        t0 = time.perf_counter()
        obj, failure = safe_import(mod)
        if failure is None and names and obj is not None and not getattr(obj, "_oktimas_stub", False):
            missing = verify_names(mod, names)
            if missing:
                missing_names[mod] = missing
                sys.modules[mod] = _shim_module(obj, missing, mod)
                record_failure(mod, ImportError(
                    f"missing names: {', '.join(sorted(missing)[:8])}"), stubbed=True)
        _profile.append((mod, (time.perf_counter() - t0) * 1000.0))
    elapsed = time.perf_counter() - start
    return {
        "total": len(_preloaded),
        "ok": len(_preloaded) - len(_failures),
        "failed": len(_failures),
        "missing_names": missing_names,
        "seconds": round(elapsed, 2),
    }


def preload_profile(top: int = 20) -> list[tuple[str, float]]:
    """Sab se mehnge preloaded modules (ms), descending."""
    return sorted(_profile, key=lambda x: -x[1])[:top]


def report_dict() -> dict:
    return {
        "ok": not _failures,
        "checked": len(_preloaded),
        "healthy": len(_preloaded) - len(_failures),
        "failed_count": len(_failures),
        "failures": [f.to_dict() for f in _failures],
        "strict": strict_mode(),
        "module_ok_count": len(_ok_modules),
    }


def report_text(limit: int = 40) -> str:
    lines = []
    lines.append("OKTIMAS SAFE IMPORT — report")
    lines.append(f"  checked : {len(_preloaded)}")
    lines.append(f"  healthy : {max(0, len(_preloaded) - len(_failures))}")
    lines.append(f"  failed  : {len(_failures)}")
    lines.append(f"  strict  : {strict_mode()}")
    if _failures:
        lines.append("  FAILED MODULES:")
        for f in _failures[:limit]:
            lines.append(f"    - {f.module}: {f.error}")
        if len(_failures) > limit:
            lines.append(f"    ... +{len(_failures) - limit} more (brain/data/import_failures.json)")
    return "\n".join(lines)
