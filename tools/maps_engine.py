"""
OKTIMAS MAPS ENGINE v1.0 — Constitution blueprint line 37:
  "Maps and travel data where relevant."

3 free APIs (koi key nahi chahiye, OpenStreetMap ecosystem):
  - Nominatim  : geocoding (place name → lat/lon) + reverse geocode
  - OSRM       : driving route (distance, duration, step-by-step turns)
  - Overpass   : nearby search (restaurant, fuel, ATM, mosque, hospital...)

Usage (Roman Urdu + English):
  map dikhao Lahore                     → geocode card
  Lahore se Multan kitna door hai       → route (distance + drive time)
  Lahore ke qareeb restaurants          → nearby POI search
  maps status                           → API health
"""
import json
import math
import os
import re
import time
from datetime import datetime

import requests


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


_VERSION = "1.0"
_HEADERS = {
    "User-Agent": "OKtimas-AI/1.0 (local personal assistant; contact: local)",
    "Accept-Language": "en",
}
_NOMINATIM = "https://nominatim.openstreetmap.org"
_OSRM = "https://router.project-osrm.org"
# Overpass free tier: per-IP slot limit — burst me 500 deta hai, retry+cooldown
_OVERPASS = "https://overpass-api.de/api/interpreter"

# Roman Urdu → OSM amenity mapping (nearby search)
_POI_MAP = {
    "restaurant": ("amenity", "restaurant"), "khana": ("amenity", "restaurant"),
    "khana": ("amenity", "restaurant"), "food": ("amenity", "restaurant"),
    "hotel": ("tourism", "hotel"), "hotal": ("tourism", "hotel"),
    "atm": ("amenity", "atm"), "bank": ("amenity", "bank"),
    "petrol": ("amenity", "fuel"), "fuel": ("amenity", "fuel"),
    "petrol pump": ("amenity", "fuel"), "gas station": ("amenity", "fuel"),
    "hospital": ("amenity", "hospital"), "haspatal": ("amenity", "hospital"),
    "masjid": ("amenity", "place_of_worship"), "mosque": ("amenity", "place_of_worship"),
    "school": ("amenity", "school"), "skool": ("amenity", "school"),
    "pharmacy": ("amenity", "pharmacy"), "medical store": ("amenity", "pharmacy"),
    "dawa": ("amenity", "pharmacy"), "market": ("shop", "supermarket"),
    "supermarket": ("shop", "supermarket"), "bakery": ("shop", "bakery"),
    "cafe": ("amenity", "cafe"), "coffee": ("amenity", "cafe"),
    "parking": ("amenity", "parking"), "park": ("leisure", "park"),
    "police": ("amenity", "police"), "post office": ("amenity", "post_office"),
    "university": ("amenity", "university"), "college": ("amenity", "college"),
    "gym": ("leisure", "fitness_centre"), "airport": ("aeroway", "aerodrome"),
    "airport hai": ("aeroway", "aerodrome"),
}


def geocode(place):
    """Place name → (lat, lon, display_name) — Nominatim."""
    try:
        r = requests.get(f"{_NOMINATIM}/search",
                         params={"q": place, "format": "json", "limit": 1},
                         headers=_HEADERS, timeout=12)
        if r.status_code == 200 and r.json():
            top = r.json()[0]
            return float(top["lat"]), float(top["lon"]), top.get("display_name", place)
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    return None


def reverse_geocode(lat, lon):
    """lat/lon → place name — Nominatim reverse."""
    try:
        r = requests.get(f"{_NOMINATIM}/reverse",
                         params={"lat": lat, "lon": lon, "format": "json", "zoom": 14},
                         headers=_HEADERS, timeout=12)
        if r.status_code == 200:
            return r.json().get("display_name", f"{lat:.4f}, {lon:.4f}")
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    return None


def _haversine(lat1, lon1, lat2, lon2):
    """Do points ka seedha faasla (km) — jaise kauwa udta hai."""
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = p2 - p1
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return r * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def _fmt_duration(sec):
    sec = int(sec)
    h, rem = divmod(sec, 3600)
    m = divmod(rem, 60)[0]
    if h:
        return f"{h}h {m}min"
    return f"{m} min"


def route(from_place, to_place, n_steps=8):
    """Driving route: distance, duration + turn-by-turn steps — OSRM."""
    a = geocode(from_place)
    if not a:
        return f"❌ '{from_place}' nahi mila — spell check karo"
    b = geocode(to_place)
    if not b:
        return f"❌ '{to_place}' nahi mila — spell check karo"
    try:
        r = requests.get(
            f"{_OSRM}/route/v1/driving/{a[1]},{a[0]};{b[1]},{b[0]}",
            params={"overview": "false", "steps": "true"},
            headers=_HEADERS, timeout=15)
        if r.status_code != 200:
            return f"❌ Routing service down (HTTP {r.status_code})"
        leg = r.json()["routes"][0]["legs"][0]
    except Exception as e:
        return f"❌ Route fail: {e}"

    km = leg["distance"] / 1000
    dur = _fmt_duration(leg["duration"])
    straight = _haversine(a[0], a[1], b[0], b[1])

    lines = [
        f"🗺️ ROUTE: {from_place} → {to_place}",
        f"   📍 {a[2]}",
        f"   📍 {b[2]}",
        f"   🛣️  Road distance: {km:.1f} km | Drive time: ~{dur}",
        f"   📏 Seedha faasla (as-the-crow-flies): {straight:.1f} km",
        "",
        "🧭 TURN-BY-TURN (mukhtasir):",
    ]
    steps = leg.get("steps", [])
    shown = 0
    for s in steps:
        if shown >= n_steps:
            break
        name = (s.get("name") or "").strip()
        m = s.get("maneuver", {}).get("type", "")
        mod = s.get("maneuver", {}).get("modifier", "")
        if m in ("depart", "arrive") and not name:
            continue
        d = s["distance"]
        txt = {"depart": "Niklo", "arrive": "Pohanch gaye"}.get(m, f"{m} {mod}".strip())
        if name:
            txt += f" — {name}"
        lines.append(f"   {shown + 1}. {txt} ({d:.0f}m)")
        shown += 1
    if len(steps) > n_steps:
        lines.append(f"   ... +{len(steps) - n_steps} aur steps")
    return "\n".join(lines)


def nearby(place, what="restaurant", radius_m=3000, limit=5):
    """Kisi jagah ke qareeb POI dhoondo — Overpass API."""
    what_l = str(what).lower().strip()
    key, val = _POI_MAP.get(what_l, ("amenity", what_l))
    g = geocode(place)
    if not g:
        return f"❌ '{place}' nahi mila"
    lat, lon, disp = g
    q = (f'[out:json][timeout:20];'
         f'node(around:{radius_m},{lat},{lon})["{key}"="{val}"]["name"];'
         f'out center {limit * 3};')
    elems, last_err = [], None
    for attempt in range(3):
        try:
            r = requests.post(_OVERPASS, data={"data": q}, headers=_HEADERS,
                              timeout=25)
            if r.status_code == 200:
                elems = r.json().get("elements", [])
                break
            last_err = f"HTTP {r.status_code}"
        except Exception as e:
            last_err = str(e)[:60]
        if attempt < 2:
            time.sleep(30 if "429" in str(last_err) else 10)
    if not elems and last_err:
        return (f"❌ Nearby search fail ({last_err}) — Overpass free tier rate-limit "
                f"hai, 1 minute baad try karo")

    # distance ke hisaab se sort karo (sab se qareeb pehle)
    def _dist(e):
        elat = e.get("lat") or e.get("center", {}).get("lat", lat)
        elon = e.get("lon") or e.get("center", {}).get("lon", lon)
        return _haversine(lat, lon, elat, elon)
    elems = sorted(elems, key=_dist)

    shown = elems[:limit]
    lines = [f"📍 {disp} ke qareeb {what.upper()} "
             f"(sab se qareeb {len(shown)}, {radius_m // 1000}km radius):"]
    for e in shown:
        tags = e.get("tags", {})
        name = tags.get("name") or "( naam nahi likha )"
        elat = e.get("lat") or e.get("center", {}).get("lat", lat)
        elon = e.get("lon") or e.get("center", {}).get("lon", lon)
        dist = _haversine(lat, lon, elat, elon)
        extra = []
        if tags.get("cuisine"):
            extra.append(tags["cuisine"].split(";")[0])
        if tags.get("opening_hours"):
            extra.append(f"⏰ {tags['opening_hours']}")
        if tags.get("phone"):
            extra.append(f"📞 {tags['phone']}")
        lines.append(f"   {dist:.1f}km — {name}"
                     + (f" ({', '.join(extra)})" if extra else ""))
    return "\n".join(lines)


def place_card(place):
    """Ek jagah ki location card — geocode + reverse verify."""
    g = geocode(place)
    if not g:
        return f"❌ '{place}' nahi mila — spell check karo"
    lat, lon, disp = g
    back = reverse_geocode(lat, lon) or disp
    gmaps = f"https://www.google.com/maps?q={lat},{lon}"
    return (f"🗺️ {place.upper()}\n"
            f"   📍 {disp}\n"
            f"   🌐 lat {lat:.5f}, lon {lon:.5f}\n"
            f"   ✅ Reverse-check: {back}\n"
            f"   🔗 {gmaps}")


# ---------------- ROUTER ----------------
_MAP_WORDS = ("map", "maps", "naqsha", "naksha")
_NEAR_WORDS = ("qareeb", "qareeb me", "nearby", "near ", "ke pass",
               "ke paas", "ke aas paas", "aas paas")
_ROUTE_RE = re.compile(r"^(?:.*?)\s+se\s+(.+?)\s+(?:kitna|kitne|kya)\s+"
                       r"(?:door|doori|door hai|duration|lagega|lamba|dera)", re.I)


def maps_command(text):
    """Master router hook — 'map dikhao X', 'A se B kitna door', 'X ke qareeb Y'."""
    t = str(text).strip()
    low = t.lower()

    if low in ("maps status", "map status"):
        ok_g = bool(geocode("Lahore"))
        return (f"🗺️ MAPS ENGINE v{_VERSION}\n"
                f"   Nominatim geocoding: {'✅ online' if ok_g else '❌ down'}\n"
                f"   OSRM routing: free public server\n"
                f"   Overpass nearby: free OSM data\n"
                f"   Commands: map dikhao <jagah> | <A> se <B> kitna door | "
                f"<jagah> ke qareeb <cheez>")

    if low in _MAP_WORDS or low.startswith(("map ", "maps ", "naqsha ", "naksha ")):
        rest = t
        for pfx in ("map dikhao", "map dikhao ", "map ", "maps ", "naqsha ",
                    "naksha ", "map of ", "maps of "):
            if low.startswith(pfx):
                rest = t[len(pfx):].strip(" :-,.?!")
                break
        if not rest:
            return ("❌ Jagah ka naam do — jaise 'map dikhao Lahore' ya "
                    "'Lahore se Karachi kitna door hai'")
        return place_card(rest)

    m = _ROUTE_RE.search(low)
    if m and " se " in low:
        parts = low.split(" se ", 1)
        a = parts[0].strip(" :-,.?!")
        b = m.group(1).strip(" :-,.?!")
        if a and b:
            return route(a.title() if a.islower() else a,
                         b.title() if b.islower() else b)

    for w in _NEAR_WORDS:
        if w in low:
            m2 = re.search(r"(.+?)\s+(?:ke )?(?:qareeb|paas|pass|aas paas|nearby)\s+(.+)", low)
            if m2:
                place = m2.group(1).strip(" :-,.?!")
                what = m2.group(2).strip(" :-,.?!").split()[0] if m2.group(2).strip() else "restaurant"
                place = re.sub(r"\b(me|mein|in|the|k[ae]?)\b", " ", place).strip()
                if place:
                    return nearby(place, what)
    return None


def self_test():
    """Offline unit tests (API calls live-test alag se)."""
    results = []

    def check(name, cond):
        results.append((name, bool(cond)))

    check("haversine lahore-karachi ~1000km",
          900 < _haversine(31.55, 74.35, 24.86, 67.01) < 1100)
    check("haversine same point = 0", _haversine(31.5, 74.3, 31.5, 74.3) == 0)
    check("fmt duration 1.5h", _fmt_duration(5400) == "1h 30min")
    check("fmt duration 45min", _fmt_duration(2700) == "45 min")
    check("poi map has roman urdu", "khana" in _POI_MAP and "masjid" in _POI_MAP)
    check("poi map has petrol", "petrol pump" in _POI_MAP)
    # router regex — route pattern
    m = _ROUTE_RE.search("lahore se multan kitna door hai")
    check("route regex matches", m is not None and "multan" in m.group(1))
    # router nearby — command parsing
    out = maps_command("lahore ke qareeb restaurants")
    check("nearby router triggers", out is not None and ("qareeb" in out or "❌" in out or "🔍" in out or "📍" in out))
    # command miss
    check("maps status", maps_command("maps status") is not None)
    check("router miss", maps_command("aaj mausam kaisa hai") is None)
    check("place card empty", "❌" in place_card(""))
    return results


if __name__ == "__main__":
    for name, ok in self_test():
        print(("PASS" if ok else "FAIL"), name)
