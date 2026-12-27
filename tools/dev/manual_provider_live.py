import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import os
import requests
from brain.key_manager import key_manager

print("=" * 60)
print("PROVIDER LIVE TEST — MANUAL / NETWORK")
print("=" * 60)

# GROQ
print("\n[1] GROQ:")
try:
    key = key_manager.get_key("GROQ")
    print(f"    Key configured: {bool(key)}")
    res = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        json={"model": "llama-3.3-70b-versatile", "messages": [{"role": "user", "content": "hi"}]},
        timeout=15
    )
    print(f"    HTTP: {res.status_code}")
    print(f"    {res.text[:200]}")
except Exception as e:
    print(f"    ERROR: {e}")

# GEMINI
print("\n[2] GEMINI:")
try:
    key = key_manager.get_key("GEMINI")
    print(f"    Key configured: {bool(key)}")
    from google import genai
    client = genai.Client(api_key=key)
    r = client.models.generate_content(model="gemini-2.5-flash", contents="hi")
    print(f"    OK: {r.text[:100]}")
except Exception as e:
    print(f"    ERROR: {type(e).__name__}: {str(e)[:200]}")

# OPENROUTER
print("\n[3] OPENROUTER:")
try:
    key = key_manager.get_key("OPENROUTER")
    print(f"    Key configured: {bool(key)}")
    res = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        json={"model": "meta-llama/llama-3.3-70b-instruct:free",
              "messages": [{"role": "user", "content": "hi"}]},
        timeout=20
    )
    print(f"    HTTP: {res.status_code}")
    print(f"    {res.text[:200]}")
except Exception as e:
    print(f"    ERROR: {e}")

# CEREBRAS
print("\n[4] CEREBRAS:")
try:
    key = key_manager.get_key("CEREBRAS")
    print(f"    Key configured: {bool(key)}")
    res = requests.post(
        "https://api.cerebras.ai/v1/chat/completions",
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        json={"model": "llama3.1-8b", "messages": [{"role": "user", "content": "hi"}]},
        timeout=15
    )
    print(f"    HTTP: {res.status_code}")
    print(f"    {res.text[:200]}")
except Exception as e:
    print(f"    ERROR: {e}")

# MISTRAL
print("\n[5] MISTRAL:")
try:
    key = key_manager.get_key("MISTRAL")
    print(f"    Key configured: {bool(key)}")
    res = requests.post(
        "https://api.mistral.ai/v1/chat/completions",
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        json={"model": "mistral-small-latest", "messages": [{"role": "user", "content": "hi"}]},
        timeout=15
    )
    print(f"    HTTP: {res.status_code}")
    print(f"    {res.text[:200]}")
except Exception as e:
    print(f"    ERROR: {e}")

# HUGGINGFACE
print("\n[6] HUGGINGFACE:")
try:
    key = key_manager.get_key("HUGGINGFACE")
    print(f"    Key configured: {bool(key)}")
    res = requests.post(
        "https://api-inference.huggingface.co/models/meta-llama/Llama-3.2-3B-Instruct",
        headers={"Authorization": f"Bearer {key}"},
        json={"inputs": "hi", "parameters": {"max_new_tokens": 20}},
        timeout=30
    )
    print(f"    HTTP: {res.status_code}")
    print(f"    {res.text[:200]}")
except Exception as e:
    print(f"    ERROR: {e}")

print("\n" + "=" * 60)
print("TEST COMPLETE")
print("=" * 60)