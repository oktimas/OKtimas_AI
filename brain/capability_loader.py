"""
OKTIMAS Capability Loader
Bulk mein features add karne ka system
"""
import os
import json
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
    _sf_logger.warning("failure at %s:%s %s: %s", file, lineno, type(exc).__name__, exc)



class CapabilityLoader:
    BASE_DIR = "brain/capabilities"
    INDEX_FILE = "brain/capabilities_index.json"

    def __init__(self):
        os.makedirs(self.BASE_DIR, exist_ok=True)
        self.index = self._load_index()

    def _load_index(self):
        if os.path.exists(self.INDEX_FILE):
            try:
                with open(self.INDEX_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as _e:
                if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                    _sf_log(__file__, 23, _e)
                pass
        return {"categories": {}, "total": 0, "last_updated": None}

    def _save_index(self):
        try:
            self.index["last_updated"] = datetime.now().isoformat()
            with open(self.INDEX_FILE, "w", encoding="utf-8") as f:
                json.dump(self.index, f, ensure_ascii=False, indent=2)
        except Exception as _e:
            if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                _sf_log(__file__, 32, _e)
            pass

    def register_category(self, name, description, capabilities):
        """Nayi category register karo."""
        cat_dir = os.path.join(self.BASE_DIR, name)
        os.makedirs(cat_dir, exist_ok=True)

        data = {
            "name": name,
            "description": description,
            "capabilities": capabilities,
            "registered": datetime.now().isoformat()
        }

        with open(os.path.join(cat_dir, "manifest.json"), "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        self.index["categories"][name] = {
            "name": name,
            "description": description,
            "count": len(capabilities),
            "registered": datetime.now().isoformat()
        }
        self._recount()
        self._save_index()
        return f"Registered: {name} ({len(capabilities)} capabilities)"

    def _recount(self):
        total = 0
        for cat in self.index["categories"].values():
            total += cat.get("count", 0)
        self.index["total"] = total

    def list_categories(self):
        if not self.index["categories"]:
            return "Koi category nahi. 'register [naam]: feature1, feature2' se add karein."
        lines = [f"📦 Categories ({self.index['total']} capabilities):"]
        for name, data in self.index["categories"].items():
            lines.append(f"  • {name:20} — {data['count']} features")
        return "\n".join(lines)

    def get_category(self, name):
        if name not in self.index["categories"]:
            return f"Category '{name}' nahi mili."
        cat = self.index["categories"][name]
        lines = [f"📦 {cat['name']} ({cat['count']}):", f"   {cat['description']}"]
        manifest_path = os.path.join(self.BASE_DIR, name, "manifest.json")
        if os.path.exists(manifest_path):
            try:
                with open(manifest_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                for cap in data.get("capabilities", [])[:30]:
                    lines.append(f"     • {cap}")
            except Exception as _e:
                if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                    _sf_log(__file__, 86, _e)
                pass
        return "\n".join(lines)

    def search(self, keyword):
        keyword = keyword.lower()
        results = []
        for name in self.index["categories"]:
            manifest_path = os.path.join(self.BASE_DIR, name, "manifest.json")
            if os.path.exists(manifest_path):
                try:
                    with open(manifest_path, "r", encoding="utf-8") as f:
                        data = json.load(f)
                    for cap in data.get("capabilities", []):
                        if keyword in cap.lower():
                            results.append(f"{name}: {cap}")
                except Exception as _e:
                    if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                        _sf_log(__file__, 102, _e)
                    pass
        if not results:
            return f"'{keyword}' kuch nahi mila."
        return f"🔍 '{keyword}':\n" + "\n".join(f"  • {r}" for r in results[:30])


capability_loader = CapabilityLoader()