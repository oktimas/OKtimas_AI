# Live Adapters — hard-gated HTTP, secret-safe

**Module:** `brain/live_adapters.py` · **Tool:** `live` · **Route:** `live ...`
**Tests:** `tests/test_live_adapters.py` (14/14 OK — koi real network call nahi)

## Services
`github`, `anthropic`, `stripe`, `alpaca` (paper), `telegram`, `slack`

## Gate (do conditions dono zaroori)
```
OKTIMAS_LIVE_ACTION=1  AND  confirm=yes
```
Iske bina har action **DRY-RUN** — `will_execute=False`, sirf method/url/body plan.

## Credentials
- Pehle env var, phir optional `~/.oktimas/vault.json`
- Koi secret code/state/log mein nahi — audit sirf pehle 4 chars (`ghp_…`)
- Telegram bot token URL mein hota hai — audit se **redact** kiya jata hai (`/bot***/`)

## Actions
```
live check | stats | services | key [service] | probe <service>
live github_issue <owner/repo> <title> [body]
live github_probe | live anthropic_chat <prompt>
live stripe_payment <amount> [currency]
live alpaca_order <SYMBOL> <qty> [side]
live telegram_send <chat_id> <text> | live slack_post <channel> <text>
live audit [n]
```

Har adapter key check karta hai — key na ho to clean error, network call nahi.

## Python API
```python
from brain import live_adapters as L
print(L.key_status())                       # masked preview
L.github_issue("owner/repo", "Title")        # dry-run by default
# real ke liye: OKTIMAS_LIVE_ACTION=1 + confirm="yes"
```

## Safety note
Approval blanket hai, lekin Tier-3 actions par doosra gate rakha hai. Ye code
**khud koi payment/order/message nahi bhejta** — sirf ready aur gated hai.
Aap keys last mein doge, tab specific action par confirmation lenge.
