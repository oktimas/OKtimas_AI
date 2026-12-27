"""
OKtimas Master Memory System - Top Level v2.0
"""
import firebase_admin
from firebase_admin import credentials, firestore
import os
import json
from datetime import datetime
from difflib import SequenceMatcher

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


ENTITY_MAP = {
    "father": "father", "walid": "father", "abu": "father", "abbu": "father",
    "papa": "father", "dad": "father", "daddy": "father",
    "mother": "mother", "walida": "mother", "ammi": "mother", "ami": "mother",
    "mom": "mother", "mama": "mother", "mummy": "mother",
    "user": "user", "me": "user", "i": "user", "mera": "user", "meri": "user",
    "main": "user", "hassan": "user", "hassan_ali": "user", "self": "user",
    "brother": "brother", "bhai": "brother",
    "sister": "sister", "behen": "sister",
    "wife": "wife", "biwi": "wife",
    "son": "son", "beta": "son", "daughter": "daughter", "beti": "daughter",
}

KEY_MAP = {
    "name": "name", "naam": "name",
    "food": "favorite_food", "khana": "favorite_food", "kana": "favorite_food",
    "pasandida_khana": "favorite_food",
    "color": "favorite_color", "rang": "favorite_color", "colour": "favorite_color",
    "age": "age", "umar": "age",
    "city": "city", "shehar": "city",
    "phone": "phone", "number": "phone",
    "job": "job", "kaam": "job",
    "education": "education", "taleem": "education",
    "religion": "religion", "mazhab": "religion",
    "hobby": "hobby", "shauq": "hobby",
    "birthday": "birthday",
}

def normalize_entity(entity):
    if not entity:
        return "user"
    e = str(entity).lower().strip().replace("-", "_").replace(" ", "_")
    return ENTITY_MAP.get(e, e)

def normalize_key(key):
    if not key:
        return "unknown"
    k = str(key).lower().strip().replace("-", "_").replace(" ", "_")
    return KEY_MAP.get(k, k)


class MasterMemory:
    LOCAL_FILE = "brain/oktimas_memory.json"

    def __init__(self):
        self.db = None
        self.local_memory = self._load_local()
        key_path = "firebase_key.json"
        if os.path.exists(key_path):
            try:
                cred = credentials.Certificate(key_path)
                if not firebase_admin._apps:
                    firebase_admin.initialize_app(cred)
                self.db = firestore.client()
                print("[Memory] Cloud Online OK")
            except Exception as e:
                print(f"[Memory] Cloud offline: {e}")
                self.db = None
        else:
            print("[Memory] Firebase key missing - local only")

    def _load_local(self):
        if os.path.exists(self.LOCAL_FILE):
            try:
                with open(self.LOCAL_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as _e:
                if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                    _sf_log(__file__, 77, _e)
                pass
        return {"facts": {}, "history": []}

    def _save_local(self):
        try:
            os.makedirs(os.path.dirname(self.LOCAL_FILE), exist_ok=True)
            with open(self.LOCAL_FILE, "w", encoding="utf-8") as f:
                json.dump(self.local_memory, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"[Memory] Local save error: {e}")

    def save_fact(self, entity, key, value):
        entity = normalize_entity(entity)
        key = normalize_key(key)
        value = str(value).strip() if value else ""
        if not value:
            return False
        fact_id = f"{entity}__{key}"
        self.local_memory["facts"][fact_id] = {
            "entity": entity, "key": key, "value": value,
            "timestamp": datetime.now().isoformat()
        }
        self._save_local()
        if self.db:
            try:
                self.db.collection("structured_facts").document(fact_id).set({
                    "entity": entity, "fact_key": key, "fact_value": value,
                    "timestamp": firestore.SERVER_TIMESTAMP
                })
            except Exception as e:
                print(f"[Memory] Cloud save error: {e}")
        print(f"[Memory] Saved: {entity}.{key} = {value}")
        return True

    def get_all_facts(self):
        facts = []
        if self.db:
            try:
                docs = self.db.collection("structured_facts").stream()
                for doc in docs:
                    d = doc.to_dict()
                    facts.append(f"{d.get('entity')}'s {d.get('fact_key')}: {d.get('fact_value')}")
                if facts:
                    return facts
            except Exception as _e:
                if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                    _sf_log(__file__, 122, _e)
                pass
        for fid, data in self.local_memory.get("facts", {}).items():
            facts.append(f"{data['entity']}'s {data['key']}: {data['value']}")
        return facts

    def get_fact(self, entity=None, key=None):
        if key: key = normalize_key(key)
        if entity: entity = normalize_entity(entity)
        for fid, data in self.local_memory.get("facts", {}).items():
            e_match = (not entity) or (data["entity"] == entity)
            k_match = (not key) or (data["key"] == key)
            if e_match and k_match:
                return data["value"]
        if key:
            for fid, data in self.local_memory.get("facts", {}).items():
                if SequenceMatcher(None, key, data["key"]).ratio() > 0.8:
                    return data["value"]
        return None

    def log_chat(self, user_msg, bot_msg):
        self.local_memory["history"].append({
            "timestamp": datetime.now().isoformat(),
            "user": user_msg, "bot": bot_msg
        })
        self.local_memory["history"] = self.local_memory["history"][-500:]
        self._save_local()


memory_engine = MasterMemory()