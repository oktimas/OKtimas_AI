import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import os
from brain.key_manager import key_manager
import requests

print("=" * 60)
print("GEMINI LIVE KEY TEST — MANUAL / NETWORK")
print("=" * 60)

key = key_manager.get_key("GEMINI")
print(f"Key configured: {bool(key)}")

print("\n[TEST 1] Nayi library (google-genai):")
try:
    from google import genai
    client = genai.Client(api_key=key)
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents="Say hi in 1 word"
    )
    print(f"    OK: {response.text}")
except Exception as e:
    print(f"    Error: {type(e).__name__}: {str(e)[:250]}")

print("\n[TEST 2] Direct REST v1beta:")
try:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={key}"
    res = requests.post(url, json={"contents": [{"parts": [{"text": "hi"}]}]}, timeout=15)
    print(f"    HTTP: {res.status_code}")
    print(f"    {res.text[:250]}")
except Exception as e:
    print(f"    Error: {e}")

print("\n[TEST 3] Direct REST v1:")
try:
    url = f"https://generativelanguage.googleapis.com/v1/models/gemini-2.0-flash:generateContent?key={key}"
    res = requests.post(url, json={"contents": [{"parts": [{"text": "hi"}]}]}, timeout=15)
    print(f"    HTTP: {res.status_code}")
    print(f"    {res.text[:250]}")
except Exception as e:
    print(f"    Error: {e}")

print("\n" + "=" * 60)
print("DONE")
print("=" * 60)