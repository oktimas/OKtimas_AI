# LiveKit SIP Layer — repo #6 (livekit/sip)

**Upstream:** `livekit/sip` — **Apache-2.0** (`LICENSE.txt` + `NOTICE` verbatim
in `external/livekit_sip/`, SHA256
`3DDF9BE5C28FE27DAD143A5DC76EEA25222AD1DD68934A047064E56ED2FA40C5`).

**Module:** `brain/livekit_sip.py` — stdlib-only, zero sockets, never raises.

## Ported patterns

- **SIP URI parsing** — `sip:` / `sips:`, user@host, port, params; URL/path
  input rejected.
- **Endpoints** — register/renew/unregister/list with expiry.
- **Dialog FSM** — `TRYING → RINGING → EARLY → ANSWERED ⇄ HELD → BYE`,
  plus `CANCEL`; illegal transitions rejected.
- **Codec negotiation** — priority intersection over `opus, pcmu, pcma, g722`.
- **DTMF** — digit validation (`0-9*#ABCD`) only on active dialogs.
- **Call control** — mute, blind transfer, hangup/cancel with CDR.
- **Conference bridge** — create, add/remove answered legs, capacity guard.
- **Records** — JSONL CDR + append-only redacted audit.

## Safety

- Input caps, URI allow-list, no filesystem/network access from caller.
- Writes confined to `OKTIMAS_SIP_DIR`; `clean` confirm-gated (`CLEAN ALL`).
- Caller identities redacted in CDR/audit.

## Dispatcher / route

```python
from brain.livekit_sip import tool_livekit_sip
r = tool_livekit_sip("invite", uri="sip:alice@example.com",
                     uri2="sip:bob@example.net")
```

master_brain: `livekit_sip <op> [key=value ...]` (aliases `lksip`).

## Verification

- `tests/test_livekit_sip.py` — **41/41 OK** (2026-11-30).
- Registry tool key: `livekit_sip`.
