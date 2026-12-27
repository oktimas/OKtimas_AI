"""
OKTIMAS REAL DATA v4.0
Bitcoin, Gold, Stocks, Forex, Weather, News, Time, Country — ASLI data
Windows GPS Location — 100% sahi
"""
import requests


# ============================================================
# CRYPTO
# ============================================================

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

import os

def get_bitcoin_price():
    try:
        url = "https://api.coingecko.com/api/v3/simple/price"
        params = {"ids": "bitcoin", "vs_currencies": "usd,pkr,eur,gbp,inr"}
        res = requests.get(url, params=params, timeout=10)
        if res.status_code == 200:
            d = res.json()["bitcoin"]
            return (
                f"💰 Bitcoin ki ASLI price:\n"
                f"   USD: ${d.get('usd', '?'):,}\n"
                f"   PKR: ₨{d.get('pkr', '?'):,}\n"
                f"   EUR: €{d.get('eur', '?'):,}\n"
                f"   GBP: £{d.get('gbp', '?'):,}\n"
                f"   INR: ₹{d.get('inr', '?'):,}"
            )
    except Exception as e:
        return f"❌ {e}"
    return "❌ nahi mili"


def get_crypto_price(coin="bitcoin"):
    try:
        url = "https://api.coingecko.com/api/v3/simple/price"
        params = {"ids": coin, "vs_currencies": "usd,pkr"}
        res = requests.get(url, params=params, timeout=10)
        if res.status_code == 200:
            d = res.json().get(coin, {})
            return f"💰 {coin}: ${d.get('usd', '?'):,} | ₨{d.get('pkr', '?'):,}"
    except Exception as e:
        return f"❌ {e}"
    return "❌ nahi mila"


def get_top_cryptos():
    try:
        url = "https://api.coingecko.com/api/v3/coins/markets"
        params = {"vs_currency": "usd", "order": "market_cap_desc", "per_page": 10, "page": 1}
        res = requests.get(url, params=params, timeout=10)
        if res.status_code == 200:
            lines = ["💰 Top 10 Cryptocurrencies:"]
            for c in res.json():
                price = c.get('current_price', 0)
                change = c.get('price_change_percentage_24h', 0) or 0
                arrow = "📈" if change > 0 else "📉"
                lines.append(f"   {c['symbol'].upper():6} ${price:>10,.2f}  {arrow} {change:+.2f}%")
            return "\n".join(lines)
    except Exception as e:
        return f"❌ {e}"
    return "❌ nahi mila"


# ============================================================
# METALS
# ============================================================
def get_gold_price():
    try:
        res = requests.get("https://api.metals.live/v1/spot/gold", timeout=8)
        if res.status_code == 200:
            data = res.json()
            price_oz = data[0].get('price', 0)
            price_gram = price_oz / 31.1035
            return f"🥇 Gold:\n   ${price_oz:,.2f} per oz\n   ${price_gram:,.2f} per gram"
    except Exception as _e:
        if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
            _sf_log(__file__, 74, _e)
        pass
    try:
        res = requests.get("https://api.gold-api.com/price/XAU", timeout=8)
        if res.status_code == 200:
            data = res.json()
            price_oz = data.get('price', 0)
            return f"🥇 Gold: ${price_oz:,.2f} per oz"
    except Exception as _e:
        if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
            _sf_log(__file__, 82, _e)
        pass
    return "🥇 Gold price: (API down)"


def get_silver_price():
    try:
        res = requests.get("https://api.metals.live/v1/spot/silver", timeout=8)
        if res.status_code == 200:
            data = res.json()
            price_oz = data[0].get('price', 0)
            return f"🥈 Silver: ${price_oz:,.2f} per oz"
    except Exception as _e:
        if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
            _sf_log(__file__, 94, _e)
        pass
    return "🥈 Silver price: (API down)"


# ============================================================
# FOREX / CURRENCY
# ============================================================
def get_forex_rate(base="USD", target="PKR"):
    try:
        url = f"https://api.exchangerate-api.com/v4/latest/{base}"
        res = requests.get(url, timeout=8)
        if res.status_code == 200:
            data = res.json()
            rate = data["rates"].get(target)
            if rate:
                return f"💱 1 {base} = {rate:.2f} {target}"
    except Exception as e:
        return f"❌ {e}"
    return "❌ nahi mila"


def get_pakistan_rates():
    try:
        url = "https://api.exchangerate-api.com/v4/latest/USD"
        res = requests.get(url, timeout=8)
        if res.status_code == 200:
            rates = res.json()["rates"]
            return (
                f"💱 Pakistan Rates (1 USD = ):\n"
                f"   PKR: ₨{rates.get('PKR', '?')}\n"
                f"   EUR: €{rates.get('EUR', '?')}\n"
                f"   GBP: £{rates.get('GBP', '?')}\n"
                f"   AED: د.إ{rates.get('AED', '?')}\n"
                f"   SAR: ﷼{rates.get('SAR', '?')}"
            )
    except Exception as e:
        return f"❌ {e}"
    return "❌ nahi mila"


# ============================================================
# WEATHER
# ============================================================
def get_weather(city="Lahore"):
    try:
        url = f"https://wttr.in/{city}?format=j1"
        res = requests.get(url, timeout=10)
        if res.status_code == 200:
            data = res.json()
            cur = data["current_condition"][0]
            return (
                f"🌤️ {city} ka mausam:\n"
                f"   Temp: {cur['temp_C']}°C (feels {cur['FeelsLikeC']}°C)\n"
                f"   Condition: {cur['weatherDesc'][0]['value']}\n"
                f"   Humidity: {cur['humidity']}%\n"
                f"   Wind: {cur['windspeedKmph']} km/h"
            )
    except Exception as _e:
        if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
            _sf_log(__file__, 152, _e)
        pass
    return "❌ Weather fail"


# ============================================================
# TIME & LOCATION
# ============================================================
def get_world_time(city="Karachi"):
    try:
        url = f"https://worldtimeapi.org/api/timezone/Asia/{city}"
        res = requests.get(url, timeout=8)
        if res.status_code == 200:
            data = res.json()
            return f"🕐 {city}: {data.get('datetime', '?')[:19]} ({data.get('abbreviation', '?')})"
    except Exception as _e:
        if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
            _sf_log(__file__, 167, _e)
        pass
    return "❌ Time fail"


def get_my_location():
    """
    ASLI location — Windows Location Services (GPS + WiFi)
    IP location se 100% sahi
    """
    # Method 1: Windows Location Services (BEST — GPS/WiFi)
    try:
        import asyncio
        from winsdk.windows.devices.geolocation import Geolocator, GeolocationAccessStatus

        async def _get_pos():
            access = await Geolocator.request_access_async()
            if access == GeolocationAccessStatus.ALLOWED:
                locator = Geolocator()
                pos = await locator.get_geoposition_async()
                return pos.coordinate.latitude, pos.coordinate.longitude
            return None, None

        lat, lon = asyncio.run(_get_pos())

        if lat and lon:
            # Reverse geocode
            try:
                url = "https://nominatim.openstreetmap.org/reverse"
                params = {"lat": lat, "lon": lon, "format": "json"}
                headers = {"User-Agent": "OKTIMAS/1.0"}
                res = requests.get(url, params=params, headers=headers, timeout=10)
                if res.status_code == 200:
                    d = res.json()
                    addr = d.get("address", {})
                    city = (addr.get("city") or addr.get("town") or
                            addr.get("village") or addr.get("state_district") or
                            addr.get("county") or "?")
                    state = addr.get("state", "?")
                    country = addr.get("country", "?")
                    return (
                        f"📍 Tumhari ASLI location (GPS):\n"
                        f"   City: {city}\n"
                        f"   State: {state}\n"
                        f"   Country: {country}\n"
                        f"   Coordinates: {lat:.4f}, {lon:.4f}"
                    )
            except Exception as _e:
                if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                    _sf_log(__file__, 214, _e)
                pass
            return f"📍 GPS: {lat:.4f}, {lon:.4f}"

    except ImportError:
        print("[Location] winsdk install nahi: pip install winsdk")
    except Exception as e:
        print(f"[Location] Windows Location error: {str(e)[:100]}")

    # Method 2: IP fallback (approximate)
    try:
        res = requests.get("http://ip-api.com/json/", timeout=8)
        if res.status_code == 200:
            d = res.json()
            if d.get("status") == "success":
                return (
                    f"📍 Tumhari IP location (approximate):\n"
                    f"   City: {d.get('city', '?')}\n"
                    f"   Region: {d.get('regionName', '?')}\n"
                    f"   Country: {d.get('country', '?')}\n"
                    f"   ISP: {d.get('isp', '?')}\n"
                    f"   ⚠️ Note: IP location 100% sahi nahi hoti\n"
                    f"   Sahi location ke liye Windows Settings → Privacy → Location ON karein"
                )
    except Exception as _e:
        if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
            _sf_log(__file__, 238, _e)
        pass

    try:
        res = requests.get("https://ipinfo.io/json", timeout=8)
        if res.status_code == 200:
            d = res.json()
            return (
                f"📍 Tumhari IP location (approximate):\n"
                f"   City: {d.get('city', '?')}\n"
                f"   Region: {d.get('region', '?')}\n"
                f"   Country: {d.get('country', '?')}\n"
                f"   ISP: {d.get('org', '?')}\n"
                f"   IP: {d.get('ip', '?')}\n"
                f"   ⚠️ Sahi location ke liye Windows Location ON karein"
            )
    except Exception as _e:
        if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
            _sf_log(__file__, 254, _e)
        pass

    return "❌ Location nahi mili"


# ============================================================
# COUNTRY INFO
# ============================================================
def get_country_info(country="Pakistan"):
    try:
        url = f"https://restcountries.com/v3.1/name/{country}"
        res = requests.get(url, timeout=10)
        if res.status_code == 200:
            data = res.json()[0]
            capital = data.get('capital', ['?'])[0] if data.get('capital') else '?'
            pop = data.get('population', 0)
            region = data.get('region', '?')
            currency = '?'
            if data.get('currencies'):
                currency = list(data['currencies'].keys())[0]
            langs = ', '.join(data.get('languages', {}).values()) if data.get('languages') else '?'
            return (
                f"🌍 {data.get('name', {}).get('common', country)}\n"
                f"   Official: {data.get('name', {}).get('official', '?')}\n"
                f"   Capital: {capital}\n"
                f"   Region: {region}\n"
                f"   Population: {pop:,}\n"
                f"   Currency: {currency}\n"
                f"   Languages: {langs}"
            )
    except Exception as _e:
        if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
            _sf_log(__file__, 285, _e)
        pass

    try:
        url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{country}"
        res = requests.get(url, timeout=10)
        if res.status_code == 200:
            d = res.json()
            return f"🌍 {d.get('title', country)}:\n{d.get('extract', '')[:500]}"
    except Exception as _e:
        if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
            _sf_log(__file__, 294, _e)
        pass

    return "❌ Country info fail — APIs down"


# ============================================================
# NEWS
# ============================================================
def get_news():
    try:
        res = requests.get("https://hacker-news.firebaseio.com/v0/topstories.json", timeout=8)
        if res.status_code == 200:
            ids = res.json()[:5]
            lines = ["📰 Top News:"]
            for i in ids:
                story = requests.get(f"https://hacker-news.firebaseio.com/v0/item/{i}.json", timeout=5).json()
                title = story.get('title', '')[:70]
                lines.append(f"   • {title}")
            return "\n".join(lines)
    except Exception as _e:
        if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
            _sf_log(__file__, 314, _e)
        pass
    return "❌ News fail"


# ============================================================
# PRAYER TIMES
# ============================================================
def get_prayer_times_city(city="Lahore"):
    try:
        url = "http://api.aladhan.com/v1/timingsByCity"
        res = requests.get(url, params={"city": city, "country": "Pakistan", "method": 1}, timeout=10)
        if res.status_code == 200:
            t = res.json()["data"]["timings"]
            return (
                f"🕌 {city} Namaz Times:\n"
                f"   Fajr: {t['Fajr']}\n"
                f"   Dhuhr: {t['Dhuhr']}\n"
                f"   Asr: {t['Asr']}\n"
                f"   Maghrib: {t['Maghrib']}\n"
                f"   Isha: {t['Isha']}"
            )
    except Exception as _e:
        if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
            _sf_log(__file__, 336, _e)
        pass
    return "❌ Namaz times fail"


# ============================================================
# HADITH — fawazahmed0/hadith-api CDN (multi-book, per-hadith files)
# + 100% offline fallback (net band ho to bhi hadith milegi)
# ============================================================
_HADITH_BOOKS = ["eng-bukhari", "eng-muslim", "eng-nasai", "eng-abudawud",
                 "eng-tirmidhi", "eng-ibnimajah"]
_HADITH_OFFLINE = [
    ("Bukhari", "Innamal a'malu binniyyat — Actions are but by intentions, and every man shall have only that which he intended."),
    ("Bukhari", "Whoever believes in Allah and the Last Day should speak a good word or remain silent."),
    ("Muslim", "None of you truly believes until he loves for his brother what he loves for himself."),
    ("Muslim", "The Muslim is the one from whose tongue and hands the people are safe."),
    ("Muslim", "Cleanliness is half of faith."),
    ("Tirmidhi", "The best of you are those who learn the Qur'an and teach it."),
    ("Tirmidhi", "Smiling in the face of your brother is charity."),
    ("Bukhari", "The strong is not the one who overcomes people by his strength, but the one who controls himself while in anger."),
    ("Abu Dawud", "He who does not thank the people has not thanked Allah."),
    ("Muslim", "Allah is Beautiful and He loves beauty."),
]


def get_random_hadith():
    import random
    for _ in range(5):
        try:
            book = random.choice(_HADITH_BOOKS)
            num = random.randint(1, 1500)
            res = requests.get(
                f"https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/{book}/{num}.json",
                timeout=8)
            if res.status_code == 200:
                data = res.json()
                hs = data.get("hadiths") or [{}]
                text = (hs[0].get("text") or "").strip()
                if text:
                    name = data.get("metadata", {}).get("name", book)
                    return f"📖 Hadith ({name}, #{num}):\n{text[:400]}"
        except Exception as e:
            print(f"[Hadith] {e}")
    book, text = random.choice(_HADITH_OFFLINE)
    return f"📖 Hadith ({book}):\n{text}"