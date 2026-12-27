# LiveKit Infra Layer — repo #5 (livekit/livekit)

**Upstream:** `livekit/livekit` — **Apache-2.0** (verbatim `LICENSE` + `NOTICE`
in `external/livekit_infra/`, SHA256
`3DDF9BE5C28FE27DAD143A5DC76EEA25222AD1DD68934A047064E56ED2FA40C5`).

**Module:** `brain/livekit_infra.py` — stdlib-only, zero network, never raises.

## Ported patterns

- **Room registry** — create/list/show/delete, `max_participants`,
  `empty_timeout`; delete is confirm-gated (`DELETE <room>`).
- **Participants** — allow-listed identity, metadata/attributes, independent
  `can_publish` / `can_subscribe` grants, join/leave/list.
- **Tracks** — publish with kind (`audio|video|data|screen`), source, codec and
  simulayer rid ladder (`q=150, h=400, m=900, f=1800 kbps`), mute,
  unpublish, subscribe/unsubscribe with grant checks.
- **SFU fan-out planner** — `fanout(room, track, bandwidth_kbps)` picks the
  highest simulayer at/below the cap and returns per-subscriber targets. No
  media, no sockets, no host access.
- **Access tokens** — HS256 JWT built from `hmac` + `hashlib` + `base64`;
  `iat/nbf/exp/iss/grants`; `alg=none` rejected; constant-time signature
  compare. Secret read just-in-time from `OKTIMAS_LIVEKIT_TOKEN_SECRET`
  (or explicit call arg), never persisted or logged.
- **Audit** — append-only hash-linked JSONL, credential-shaped values masked.

## Safety

- Room/identity/track names: `^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$`.
- URL and path-like input rejected; string caps (4096 / 1024 / 8192).
- Writes confined to `OKTIMAS_LIVEKIT_DIR` (default `brain/data/`), atomic
  `os.replace`, no external process, no network.
- Destructive ops (`room_delete`, `clean`) require exact confirm strings.

## Dispatcher

```python
from brain.livekit_infra import tool_livekit_infra
r = tool_livekit_infra("room_create", name="demo")
```

master_brain route: `livekit_infra <op> [key=value ...]` (aliases `lkinfra`,
`lkroom` added in `brain/master_brain.py`).

## Verification

- `tests/test_livekit_infra.py` — **46/46 OK** (2026-11-30).
- Registry tool key: `livekit_infra`.
