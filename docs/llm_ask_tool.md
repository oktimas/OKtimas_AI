# LLM Ask Tool — existing keys, no new credentials

**Module:** `brain/llm_ask_tool.py` · **Tool:** `llm_ask` · **Route:** `llm_ask ...`
**Tests:** `tests/test_llm_ask_tool.py` (6/6 OK, mocked)

## Live proof (2026-11-29)
`universal_llm.ask('Reply with exactly: OK')` → **OK** (GROQ, healthy-first router).
KeyManager mein GROQ (2) aur GEMINI (3) keys hain — **in se asli kaam chal raha hai**.
Sirf direct `ANTHROPIC_API_KEY` env value placeholder/proxy hai (401 invalid
x-api-key) — OKTIMAS ka apna router usse nahi use karta.

## Ops
```
llm_ask check | health | ask <prompt> | private <prompt>
llm_ask routed <prompt> | verify <prompt> | route <prompt>
```

## Use
```python
from brain.llm_ask_tool import tool_llm_ask
print(tool_llm_ask("ask", "Reply with exactly: OK"))
```

Tool registry mein `llm_ask` entry bhi installed hai (`llm_ask_registry.py`).

## Safety
- Koi naya key nahi maanga — existing KeyManager use hota hai.
- Errors clean string mein return, kabhi raise nahi.
- Private mode available jahan data local-first rakhna ho.
