# Real Integrations + Success Tracker — approval-gated

**Module:** `brain/real_integrations.py` · **Tool:** `realint` · **Route:** `realint ...`
**Tests:** `tests/test_real_integrations.py` (11/11 OK)

## Approval aur credentials ka sach
Hassan ne **sare approvals allow** kiye (2026-11-29). Lekin credentials mein se
sirf `ANTHROPIC_API_KEY` set hai — GitHub, Stripe, broker, crypto, Telegram,
Slack, OpenAI sab empty. Is liye ye module **ready-but-gated** hai:

- koi secret code/state/log mein nahi likha jata (sirf pehle 4 chars masked preview)
- koi network call default par nahi hoti
- `arm` ke liye `OKTIMAS_LIVE_ACTION=1` **aur** `confirm=yes` dono chahiye
- `dry_action` sirf plan banata hai, `will_execute=False` always

## Services
`github, openai, anthropic, stripe, broker, crypto, telegram, slack`

Modes: `DRY-RUN ONLY` (key nahi) → `CREDENTIAL-READY` (key hai, armed nahi)
→ `LIVE-READY` (key + armed).

## Success tracker
- `outcomes add <task> <ok|fail> [latency]`
- `outcomes summary [task]` — success_rate, recent_20 trend, per-task, latency
- `alerts` — >15pp drop ya missing credential par alert

## Commands
```
realint check | stats | creds | status <service>
realint dry <service> <action> <json-args>
realint arm <service> yes        # + OKTIMAS_LIVE_ACTION=1
realint outcomes add|summary | alerts
```

## Limitations (honest)
- Ye module **live execution nahi karta** — sirf preparation, gating aur tracking.
- Actual OAuth flow, broker API aur payment capture ke liye alag adapters +
  aapki real credentials chahiye.
- Secret vault integration pending; abhi env vars se hi reads hote hain.

## Safety
- Masking, no secret persistence, explicit per-action gates, append-only audit.
- Approval blanket hone ke bawajood Tier-3 actions par second gate (`LIVE_ACTION`) rakha hai.
