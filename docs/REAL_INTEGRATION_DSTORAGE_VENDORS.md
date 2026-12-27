# Real Integration — Decentralized Storage & Remaining Vendor APIs

**Date:** 2026-12-23 · **Status:** ✅ clean-room builders + boto3 Storj + offline tests green (16/16)
**Module:** `brain/dstorage_vendor_integration.py` · **Tests:** `tests/test_dstorage_vendor_real.py`

---

## 1. Covered rows

### Decentralized storage (#666–#681)
| Rows | Service | Binding |
|---|---|---|
| 666 | Sia (renterd) | `SIA_URL` + Basic password → `/api/bus/state` |
| 667 | Storj DCS | boto3 S3-compatible `list_buckets` (`STORJ_ENDPOINT/ACCESS_KEY/SECRET_KEY`) |
| 668 | Filecoin (Lotus) | JSON-RPC `Filecoin.ChainHead` (`api.node.glif.io/rpc/v1` default) |
| 672 | Swarm (Bee) | `SWARM_URL` → `/health` |
| 675 | Bundlr | `BUNDLR_URL` → `/info` |
| 676 | Ceramic | `CERAMIC_URL` REST builder |
| 679 | Lens | `LENS_API_URL` GraphQL POST builder |
| 680 | Farcaster | `FARCASTER_API_URL` hub REST builder (optional Neynar key) |
| 681 | Nostr | NIP-05 well-known `https://{domain}/.well-known/nostr.json?name=...` |

Not covered (honest): #664 Proton Drive (no public API), #665 MEGA (no official Python REST API),
#663 Internxt (private API), #674 4everland (gateway; Arweave/IPFS paths cover), #677 IDX (Ceramic node
covered via #676), #678 ENS (covered by `web3_integration.py`), #669/#670 IPFS (covered by `storage_integration.py`).

### Storage/vendor (#650–#652, #662) + CRM/support (#735–#736) + PM (#588/#590/#591) + contact-center (#740–#760 subset)
- **DocuWare** (`DOCUWARE_HOST`/`DOCUWARE_TOKEN`), **M-Files** (`MFILES_HOST`/`MFILES_API_KEY`, vault GUID),
  **SharePoint** (Microsoft Graph `/sites`, `/drives`), **Resilio** (`RESILIO_URL`+token query).
- **Kustomer** (`api.kustomerapp.com/v1`, Bearer), **Gladly** (`api.gladly.com/rest`, Basic).
- **Vikunja** (`/api/v1/projects`), **Focalboard** (`/api/v2/teams/0/boards`), **osTicket** (`X-API-Key`).
- **GoAutoDial** (VICIdial-style `non_agent_api.php`), **OpenSIPS** (MI JSON-RPC), **Yate** builder,
  **NICE CXone** (`inContactAPI`, Bearer), **Five9** (Basic + XML accept), **Nextiva**, **8x8**, **Calabrio**.

## 2. Safety

- Sandbox default (`DSTORAGE_ENV`); production `DSTORAGE_ENV=production` + `DSTORAGE_ALLOW_LIVE=1` (Tier 3).
- POST/PUT/DELETE require `DSTORAGE_ALLOW_WRITE=1`.
- Secrets env se only; never logged. Tests offline: builders, gates, guards.

## 3. Verification

```
python -m unittest discover -s tests -p "test_dstorage_vendor_real.py" -v
-> Ran 16 tests ... OK
```

## 4. Limits (honest)

1. Live calls ke liye per-service URLs/tokens chahiye (is env mein nahi).
2. Five9 SOAP/NICE legacy/Yate/Calabrio/Nextiva/8x8 vendor-specific auth flows builder-level hain.
3. #603 GlobalLeaks, #604 SecureDrop whistleblower platforms cover nahi kiye (safety/maintenance scope).
