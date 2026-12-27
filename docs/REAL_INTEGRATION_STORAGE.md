# Real Integration #653–#673 — Cloud & Decentralized Storage

**Date:** 2026-12-23 · **Status:** ✅ SDKs + clean-room REST, tests green (11/11)
**Module:** `brain/storage_integration.py` · **Tests:** `tests/test_storage_real.py`

---

## 1. Covered rows

| Row | Service | Binding | Endpoint |
|---|---|---|---|
| 653 | Google Drive API | official `google-api-python-client` + OAuth creds | Drive v3 |
| 654 | Dropbox | official `dropbox==12.2.5` | Dropbox API |
| 655 | Box | official `boxsdk==10.22.0` (imports as `box_sdk_gen`) | Box API |
| 656 | Egnyte | clean-room native REST | `{base}/pubapi/v1/fs` |
| 657 | pCloud | clean-room native REST | `https://api.pcloud.com` |
| 659 | ownCloud | WebDAV (`PROPFIND`, Basic auth) | `{url}/remote.php/dav/files/{user}/` |
| 669 | IPFS kubo | clean-room HTTP API | `http://127.0.0.1:5001/api/v0` |
| 670 | py-ipfs-http-client | same Kubo HTTP API | alias |
| 673 | Arweave | clean-room native REST | `https://arweave.net` |

## 2. Capabilities

- **Drive:** `gdrive_list_files(query, page_size)`, `gdrive_get_file_metadata(file_id)`, `gdrive_download(file_id, local_path)`.
- **Dropbox:** `dropbox_list_folder(path)`, `dropbox_get_metadata(path)`, `dropbox_download(path, local_path)`.
- **Box:** `box_get_user_me()`, `box_list_folder_items(folder_id="0")`, `box_get_file(file_id)`.
- **Egnyte/pCloud/ownCloud:** offline `*_build_request` + list/userinfo calls.
- **IPFS:** `ipfs_version`, `ipfs_id`, `ipfs_cat(cid)`, `ipfs_add(content)` (write gate).
- **Arweave:** `arweave_info`, `arweave_get_transaction(tx)`, `arweave_get_data(tx)`.

## 3. Safety

- Sandbox default (`STORAGE_ENV`); production `STORAGE_ENV=production` + `STORAGE_ALLOW_LIVE=1` (Tier 3).
- Uploads/writes require `STORAGE_ALLOW_WRITE=1`.
- Tokens env se only; never logged. Tests offline (client construction + builders + gates).

## 4. Limits (honest)

1. Live calls ke liye tokens/credentials chahiye — is env mein live calls verify nahi hue.
2. Box 10.x ka import name `box_sdk_gen` hai (purana `boxsdk` module nahi) — wrap accordingly.
3. Google Drive OAuth flow wrap nahi ki — access token ya authorized-user JSON file chahiye.
4. Rows 658 Nextcloud / 660 Seafile / 661 Syncthing pehle se documented; 664 Proton Drive, 665 MEGA, 666 Sia, 667 Storj, 668 Filecoin, 672 Swarm, 674–680 (4everland/Bundlr/Ceramic/IDX/ENS/Lens/Farcaster) is wave mein cover nahi hue — alag storage/REST wave mein aayenge.
