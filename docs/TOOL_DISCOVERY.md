# Tool discovery — `tool_find` (2026-12-16)

## Masla (measured)

`brain/tool_registry.py` me **25,780 tools** hain. `get_tools_description()` jo agent
prompt ke liye list banata hai wo **2,625,280 chars (~2.6 MB ≈ 650k+ tokens)** hai.
Koi bhi model ek turn me itna nahi le sakta — yani registry ka size uski
capability ko chhupa raha tha. Yahan tak ke 911-repo integration bhi isi wajah se
**1 gateway** (`repo911`) me rakhi gayi, 911 alag entries me nahi.

| metric | value |
|---|---|
| tools | **25,780** |
| description dump | **2.6 MB** |
| avg desc | 101 chars |
| namespaced (underscore) | 23,021 |

## Hal — `tool_find`

`brain/tool_index.py` registry ko **chhedta nahi**, upar ek sasta discovery surface
deta hai. `tool_registry.py` me ek lazy entry registered hai (boot cost zero).

```python
from brain.tool_registry import run_tool

run_tool("tool_find", action="stats")
# {'tools': 25780, 'description_chars_if_dumped': 2625280, ...}

run_tool("tool_find", query="email send", limit=5)
# 16 matches → email_send, repo_card_resend_react_email, …

run_tool("tool_find", action="describe", name="repo911")
# params: [action, repo, query, category, limit, approved] · callable: True
```

| action | kaam |
|---|---|
| `search` (default) | token-AND search over name+desc; exact naam top par |
| `describe` | ek tool ke exact params + callable status (unknown par suggestions) |
| `stats` | registry ka size (kitna bada hai, dump karne par kitne chars) |

**Measured latency:** search **230–330 ms**, describe ~turiya. Pure local, koi
network/LLM call nahi.

## Rules (jaan bujh kar)

- Registry entry ko **replace nahi** kiya — sirf ek lazy `tool_find` add kiya.
  Purana `get_tools_description()` jaisa tha waisa hai (koi breaking change nahi).
- Koi tool delete/rename nahi hua.
- Search AND-semantics: har token kisi bhi field me hona chahiye (stopwords hata kar).
- Kabhi crash nahi karta: har action `{"ok": bool}` deta hai.

## Tests

```bat
python -m unittest tests.test_tool_index -v
→ Ran 16 tests — OK
```

Cover: exact-name ranking, AND semantics, limit bound, names_only filter,
case-insensitive describe, unknown-tool suggestions, registry signature match,
`run_tool` path, "bad input par crash nahi", aur paging contract.

## Registry quality audit (measured, honest)

`python scripts/tool_registry_audit.py` → `docs/TOOL_REGISTRY_AUDIT.md`

| metric | value |
|---|---|
| tools | 25,786 |
| **exact duplicate descriptions** | **2 groups (2 redundant tools)** |
| near-duplicates (60-char prefix) | 11 groups |
| **stub tools (registered, unusable)** | **0** |
| names sharing one callable | 0 |
| thin descriptions (<15 chars) | 50 |
| tools taking no parameters | 7,682 |
| distinct name prefixes | 4,636 |

**Correction to my own earlier framing:** registry "bloat" duplicates nahi hai —
1,173+ naye tools pure additive hain aur koi stub/dead entry nahi mili.
Asli masla sirf **size vs discovery** tha, jo `tool_find` + paging se hal hua.

## Paging + grouping — `get_tools_description(query, limit, offset, group)`

Purana call (`get_tools_description()`) **bilkul waisa hi** full listing deta hai
(backward compatible). Naye optional modes (measured 2026-12-18, **26,241 tools**):

| mode | chars | ~tokens |
|---|---|---|
| default (full) | 4,536,159 | ~1,134,000 |
| `group=True` (19 namespaces collapsed) | 1,040,718 | ~260,000 |
| **`group=True, limit=150`** | **30,981** | **~7,745** |
| `query="email", limit=10` | 2,710 | ~677 |

Yani prompt-feasible mode poore dump se **146× chhota** hai. Grouping un namespaces
ko ek line me collapse karti hai jahan >=20 tools hon (`empire_*` 9,349 · `repo_*` 7,206 · …),
aur unhe `tool_find` se drill kiya jata hai.

```python
get_tools_description(group=True, limit=150)   # 30,981 chars — prompt me fit
get_tools_description("email", limit=10)       # 2,710 chars
```

## Aage (alag project, jab tum kaho)

4,636 prefixes wale registry ko domain gateways me group karna (jaise `repo911`),
taake prompt me sirf gateways aayen. Ye shared file hai jise doosre agents bhi
likh rahe hain — is liye akele restructuring nahi ki.
