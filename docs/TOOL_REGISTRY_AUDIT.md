# OKTIMAS tool registry — quality audit

_generated tool_registry_audit.py · source: brain/tool_registry.py TOOLS_

## Summary

| metric | value |
|---|---|
| tools registered | 29453 |
| identical-description groups | 2 |
| redundant tools inside those groups | 2 |
| near-duplicate groups (60-char prefix) | 11 |
| names sharing one callable (aliases) | 0 |
| redundant aliases | 0 |
| stub tools (registered, not usable) | 0 |
| tools with <15-char description | 55 |
| tools taking no parameters | 759 |
| distinct name prefixes | 4812 |

## Biggest namespaces

| prefix | tools |
|---|---|
| `empire` | 11433 |
| `repo` | 7353 |
| `repo690` | 693 |
| `galaxy` | 584 |
| `b14` | 564 |
| `b4` | 271 |
| `b2` | 202 |
| `b3` | 144 |
| `awesome` | 85 |
| `open` | 61 |
| `ai` | 47 |
| `mcp` | 43 |
| `claude` | 40 |
| `agent` | 38 |
| `wave` | 36 |

## Identical descriptions (real duplicates)

| description (normalised) | tools |
|---|---|
| hms unverified bridge #2975 optional package adapter + oktimas memory  | `hms`, `shadow_weave_hms` |
| k3 unverified bridge #3058 optional package adapter + oktimas memory o | `k3`, `fareedkhan_dev_kimi_k3_in_c` |

## Thin descriptions (hard to discover)

`open_youtube`, `open_gmail`, `open_chatgpt`, `open_notepad`, `open_chrome`, `wikipedia`, `press_enter`, `copy`, `paste`, `save`, `new_tab`, `close_tab`, `switch_window`, `scroll_up`, `scroll_down`, `wait`, `click`, `mouse_move`, `youtube_pause`, `cu_double_click`, `cu_right_click`, `cu_drag`, `cu_scroll_smooth`, `cu_windows`, `cu_focus`, `cu_log`, `cu_macros`, `cu_run_macro`, `cu_list_tasks`, `cu_monitors`, `quran`, `random_hadith`, `bitcoin`, `crypto_price`, `top_cryptos`, `gold_price`, `pakistan_rates`, `my_location`, `country_info`, `system_info`

_…total 55_

## What to do with this (recommendation)

1. **Stub tools** — either implement or drop from TOOLS; they inflate the
   prompt while failing at call time.
2. **Exact duplicates** — keep the best-named one, alias the rest at the
   dispatch layer so both names still work.
3. **Thin descriptions** — a tool nobody can find is a tool nobody uses.
4. **Namespacing** — group by domain (`email_*`, `repo911_*`) and expose a
   per-namespace gateway, the way `repo911` already works.

This audit changes nothing by itself; it makes the cleanup measurable.
