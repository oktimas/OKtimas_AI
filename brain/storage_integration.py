"""Cloud storage / decentralized storage integrations for OKTIMAS — rows #653–#673 subset.

| Row | Service | Binding | Endpoint |
|---|---|---|---|
| 653 | Google Drive API | official ``google-api-python-client`` (+ OAuth token) | drive v3 REST |
| 654 | Dropbox | official ``dropbox==12.2.5`` SDK | Dropbox API |
| 655 | Box | official ``boxsdk==10.22.0`` (imports as ``box_sdk_gen``) | Box API |
| 656 | Egnyte | clean-room native REST | ``https://{domain}.egnyte.com/pubapi/v1`` |
| 657 | pCloud | clean-room native REST | ``https://api.pcloud.com`` |
| 659 | ownCloud | WebDAV (clean-room httpx PROPFIND) | ``https://host/remote.php/dav/files/{user}/`` |
| 669 | IPFS kubo | clean-room HTTP API | ``http://127.0.0.1:5001/api/v0`` |
| 670 | py-ipfs-http-client | same Kubo HTTP API (alias row) | ``http://127.0.0.1:5001/api/v0`` |
| 673 | Arweave | clean-room native REST | ``https://arweave.net`` |

Safety
------
* Import never blocked; missing SDKs => clean ``{"ok": False, ...}``.
* No network at import; no network in tests.
* Sandbox default (``STORAGE_ENV=sandbox``). Production double-gated:
  ``STORAGE_ENV=production`` + ``STORAGE_ALLOW_LIVE=1`` (Tier 3).
* Uploads/deletes (writes) require ``STORAGE_ALLOW_WRITE=1``.
* Tokens only from env; never logged.
"""

from __future__ import annotations

import logging
import os
from typing import Any, Mapping
from urllib.parse import quote, urlencode

_logger = logging.getLogger("oktimas.storage")

_REPOS = {
    "google_drive": "https://github.com/googleapis/google-api-python-client",
    "dropbox": "https://github.com/dropbox/dropbox-sdk-python",
    "box": "https://github.com/box/box-python-sdk",
    "egnyte": "https://github.com/egnyte",
    "pcloud": "https://github.com/pcloudcom",
    "owncloud": "https://github.com/owncloud/core",
    "ipfs": "https://github.com/ipfs/kubo",
    "arweave": "https://github.com/ArweaveTeam/arweave",
}
_ENV_KEYS = ("STORAGE_ENV", "STORAGE_ALLOW_LIVE", "STORAGE_ALLOW_WRITE",
             "GOOGLE_DRIVE_ACCESS_TOKEN", "GOOGLE_DRIVE_CREDENTIALS_FILE",
             "DROPBOX_ACCESS_TOKEN", "BOX_ACCESS_TOKEN",
             "EGNYTE_BASE_URL", "EGNYTE_ACCESS_TOKEN",
             "PCLOUD_ACCESS_TOKEN", "PCLOUD_BASE_URL",
             "OWNCLOUD_URL", "OWNCLOUD_USERNAME", "OWNCLOUD_PASSWORD",
             "IPFS_API_URL", "ARWEAVE_BASE_URL")


def _httpx() -> Any | None:
    try:
        import httpx  # type: ignore
        return httpx
    except Exception:  # pragma: no cover
        return None


def is_storage_available() -> bool:
    return _httpx() is not None


def _gate(require_write: bool = False) -> dict[str, Any]:
    env = (os.getenv("STORAGE_ENV") or "sandbox").strip().lower()
    if env not in ("sandbox", "production"):
        return {"ok": False, "env": env,
                "error": "STORAGE_ENV must be 'sandbox' or 'production', got %r" % env}
    if env == "production" and os.getenv("STORAGE_ALLOW_LIVE") != "1":
        return {"ok": False, "env": env, "tier": 3,
                "error": "production storage refused: set STORAGE_ALLOW_LIVE=1 (Tier 3)"}
    if require_write and os.getenv("STORAGE_ALLOW_WRITE") != "1":
        return {"ok": False, "env": env,
                "error": "write refused: set STORAGE_ALLOW_WRITE=1"}
    return {"ok": True, "env": env}


def storage_config_summary() -> dict[str, Any]:
    env = (os.getenv("STORAGE_ENV") or "sandbox").strip().lower()
    return {
        "env": env,
        "google_drive_token_present": bool(os.getenv("GOOGLE_DRIVE_ACCESS_TOKEN")
                                           or os.getenv("GOOGLE_DRIVE_CREDENTIALS_FILE")),
        "dropbox_token_present": bool(os.getenv("DROPBOX_ACCESS_TOKEN")),
        "box_token_present": bool(os.getenv("BOX_ACCESS_TOKEN")),
        "egnyte_token_present": bool(os.getenv("EGNYTE_ACCESS_TOKEN")),
        "pcloud_token_present": bool(os.getenv("PCLOUD_ACCESS_TOKEN")),
        "owncloud_configured": bool(os.getenv("OWNCLOUD_URL") and os.getenv("OWNCLOUD_USERNAME")),
        "ipfs_api_url": _ipfs_base(),
        "live_gate": "STORAGE_ENV=production + STORAGE_ALLOW_LIVE=1 (Tier 3)",
        "write_gate": "STORAGE_ALLOW_WRITE=1",
    }


def _plain(obj: Any) -> Any:
    if obj is None or isinstance(obj, (str, int, float, bool, list, dict)):
        return obj
    for attr in ("to_dict", "dict"):
        fn = getattr(obj, attr, None)
        if callable(fn):
            try:
                return fn()
            except Exception:
                pass
    data = getattr(obj, "__dict__", None)
    if isinstance(data, dict):
        return {k: (v if isinstance(v, (str, int, float, bool, list, dict, type(None))) else str(v))
                for k, v in data.items()}
    return str(obj)


# --------------------------------------------------------------------------- #
# Google Drive (#653) — official google-api-python-client
# --------------------------------------------------------------------------- #
def _gdrive_service() -> tuple[Any | None, dict[str, Any]]:
    gate = _gate()
    if not gate.get("ok"):
        return None, gate
    token = (os.getenv("GOOGLE_DRIVE_ACCESS_TOKEN") or "").strip()
    creds_file = (os.getenv("GOOGLE_DRIVE_CREDENTIALS_FILE") or "").strip()
    if not token and not creds_file:
        return None, {"ok": False, "error": "missing credentials: set GOOGLE_DRIVE_ACCESS_TOKEN or GOOGLE_DRIVE_CREDENTIALS_FILE"}
    try:
        from google.oauth2.credentials import Credentials  # type: ignore
        from googleapiclient.discovery import build  # type: ignore

        if token:
            creds = Credentials(token=token)
        else:
            creds = Credentials.from_authorized_user_file(creds_file)
        service = build("drive", "v3", credentials=creds, cache_discovery=False)
        return service, {"ok": True, "env": gate["env"]}
    except Exception as exc:
        return None, {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def gdrive_list_files(query: str = "", page_size: int = 20) -> dict[str, Any]:
    service, info = _gdrive_service()
    if service is None:
        return info
    try:
        params: dict[str, Any] = {"pageSize": int(page_size or 20),
                                  "fields": "files(id,name,mimeType,size,modifiedTime),nextPageToken"}
        if query:
            params["q"] = str(query)
        result = service.files().list(**params).execute()
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "data": _plain(result)}


def gdrive_get_file_metadata(file_id: str) -> dict[str, Any]:
    file_id = str(file_id or "").strip()
    if not file_id:
        return {"ok": False, "error": "file_id is required"}
    service, info = _gdrive_service()
    if service is None:
        return info
    try:
        result = service.files().get(fileId=file_id,
                                     fields="id,name,mimeType,size,modifiedTime,parents").execute()
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "data": _plain(result)}


def gdrive_download(file_id: str, local_path: str) -> dict[str, Any]:
    file_id = str(file_id or "").strip()
    local_path = str(local_path or "").strip()
    if not file_id or not local_path:
        return {"ok": False, "error": "file_id and local_path are required"}
    service, info = _gdrive_service()
    if service is None:
        return info
    try:
        from googleapiclient.http import MediaIoBaseDownload  # type: ignore
        import io

        request = service.files().get_media(fileId=file_id)
        with io.FileIO(local_path, "wb") as fh:
            downloader = MediaIoBaseDownload(fh, request)
            done = False
            while not done:
                _, done = downloader.next_chunk()
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "local_path": local_path}


# --------------------------------------------------------------------------- #
# Dropbox (#654) — official dropbox SDK
# --------------------------------------------------------------------------- #
def _dropbox_client() -> tuple[Any | None, dict[str, Any]]:
    gate = _gate()
    if not gate.get("ok"):
        return None, gate
    token = (os.getenv("DROPBOX_ACCESS_TOKEN") or "").strip()
    if not token:
        return None, {"ok": False, "error": "missing credentials: set DROPBOX_ACCESS_TOKEN"}
    try:
        import dropbox  # type: ignore

        return dropbox.Dropbox(oauth2_access_token=token), {"ok": True, "env": gate["env"]}
    except Exception as exc:
        return None, {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def dropbox_list_folder(path: str = "") -> dict[str, Any]:
    client, info = _dropbox_client()
    if client is None:
        return info
    try:
        result = client.files_list_folder(str(path or ""))
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    rows = []
    for entry in list(getattr(result, "entries", []) or [])[:100]:
        rows.append({"name": getattr(entry, "name", ""),
                     "path": getattr(entry, "path_display", ""),
                     "type": type(entry).__name__})
    return {"ok": True, "count": len(rows), "entries": rows}


def dropbox_get_metadata(path: str) -> dict[str, Any]:
    path = str(path or "").strip()
    if not path:
        return {"ok": False, "error": "path is required"}
    client, info = _dropbox_client()
    if client is None:
        return info
    try:
        result = client.files_get_metadata(path)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "data": _plain(result)}


def dropbox_download(path: str, local_path: str) -> dict[str, Any]:
    path = str(path or "").strip()
    local_path = str(local_path or "").strip()
    if not path or not local_path:
        return {"ok": False, "error": "path and local_path are required"}
    client, info = _dropbox_client()
    if client is None:
        return info
    try:
        client.files_download_to_file(local_path, path)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "local_path": local_path}


# --------------------------------------------------------------------------- #
# Box (#655) — official box_sdk_gen
# --------------------------------------------------------------------------- #
def _box_client() -> tuple[Any | None, dict[str, Any]]:
    gate = _gate()
    if not gate.get("ok"):
        return None, gate
    token = (os.getenv("BOX_ACCESS_TOKEN") or "").strip()
    if not token:
        return None, {"ok": False, "error": "missing credentials: set BOX_ACCESS_TOKEN"}
    try:
        from box_sdk_gen import BoxClient, BoxDeveloperTokenAuth  # type: ignore

        return BoxClient(BoxDeveloperTokenAuth(token=token)), {"ok": True, "env": gate["env"]}
    except Exception as exc:
        return None, {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def box_get_user_me() -> dict[str, Any]:
    client, info = _box_client()
    if client is None:
        return info
    try:
        result = client.users.get_user_me()
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "data": _plain(result)}


def box_list_folder_items(folder_id: str = "0", limit: int = 20) -> dict[str, Any]:
    client, info = _box_client()
    if client is None:
        return info
    folder_id = str(folder_id or "0")
    try:
        result = client.folders.get_folder_items(folder_id, limit=int(limit or 20))
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "data": _plain(result)}


def box_get_file(file_id: str) -> dict[str, Any]:
    file_id = str(file_id or "").strip()
    if not file_id:
        return {"ok": False, "error": "file_id is required"}
    client, info = _box_client()
    if client is None:
        return info
    try:
        result = client.files.get_file_by_id(file_id)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "data": _plain(result)}


# --------------------------------------------------------------------------- #
# Generic HTTP storage helper (Egnyte, pCloud, ownCloud, IPFS, Arweave)
# --------------------------------------------------------------------------- #
def _http(method: str, url: str, *, headers: Mapping[str, str] | None = None,
          auth: tuple[str, str] | None = None, params: Mapping[str, Any] | None = None,
          body: bytes | None = None, require_write: bool = False) -> dict[str, Any]:
    httpx = _httpx()
    if httpx is None:
        return {"ok": False, "error": "httpx not installed"}
    gate = _gate(require_write=require_write)
    if not gate.get("ok"):
        return gate
    try:
        with httpx.Client(timeout=30.0, follow_redirects=True) as client:
            response = client.request(method, url, headers=dict(headers or {}),
                                      params=dict(params or {}) if params else None,
                                      auth=auth, content=body)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    out: dict[str, Any] = {"ok": response.is_success, "status": response.status_code,
                           "env": gate["env"]}
    try:
        out["data"] = response.json()
    except Exception:
        out["text"] = response.text[:2000]
    if not response.is_success:
        out["error"] = f"HTTP {response.status_code}"
    return out


# --- Egnyte (#656) ---
def _egnyte_base() -> str:
    return (os.getenv("EGNYTE_BASE_URL") or "").strip().rstrip("/")


def egnyte_build_request(path: str, params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    gate = _gate()
    if not gate.get("ok"):
        return gate
    base = _egnyte_base()
    token = (os.getenv("EGNYTE_ACCESS_TOKEN") or "").strip()
    if not base or not token:
        return {"ok": False, "error": "missing credentials: set EGNYTE_BASE_URL and EGNYTE_ACCESS_TOKEN"}
    p = str(path or "").strip()
    if not p.startswith("/"):
        p = "/" + p
    url = base + "/pubapi/v1/fs" + p
    clean = {k: v for k, v in dict(params or {}).items() if v not in (None, "")}
    if clean:
        url += ("&" if "?" in url else "?") + urlencode(clean)
    return {"ok": True, "url": url, "headers": {"Authorization": f"Bearer {token}",
                                               "Accept": "application/json"}}


def egnyte_list_folder(path: str = "/") -> dict[str, Any]:
    built = egnyte_build_request(path, {"list": 1})
    if not built.get("ok"):
        return built
    return _http("GET", built["url"], headers=built["headers"])


# --- pCloud (#657) ---
def _pcloud_base() -> str:
    return (os.getenv("PCLOUD_BASE_URL") or "https://api.pcloud.com").rstrip("/")


def pcloud_build_request(method: str, params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    gate = _gate()
    if not gate.get("ok"):
        return gate
    token = (os.getenv("PCLOUD_ACCESS_TOKEN") or "").strip()
    if not token:
        return {"ok": False, "error": "missing credentials: set PCLOUD_ACCESS_TOKEN"}
    query = {"access_token": token}
    query.update({k: v for k, v in dict(params or {}).items() if v not in (None, "")})
    return {"ok": True, "url": f"{_pcloud_base()}/{str(method or '').strip('/')}?{urlencode(query)}"}


def pcloud_userinfo() -> dict[str, Any]:
    built = pcloud_build_request("userinfo")
    if not built.get("ok"):
        return built
    return _http("GET", built["url"])


def pcloud_list_folder(folder_id: int = 0) -> dict[str, Any]:
    built = pcloud_build_request("listfolder", {"folderid": int(folder_id or 0)})
    if not built.get("ok"):
        return built
    return _http("GET", built["url"])


# --- ownCloud (#659) — WebDAV ---
def owncloud_build_request(path: str = "", method: str = "PROPFIND",
                           depth: int = 1) -> dict[str, Any]:
    gate = _gate()
    if not gate.get("ok"):
        return gate
    base = (os.getenv("OWNCLOUD_URL") or "").strip().rstrip("/")
    user = (os.getenv("OWNCLOUD_USERNAME") or "").strip()
    password = os.getenv("OWNCLOUD_PASSWORD") or ""
    if not base or not user:
        return {"ok": False, "error": "missing credentials: set OWNCLOUD_URL and OWNCLOUD_USERNAME"}
    p = str(path or "").strip().lstrip("/")
    url = f"{base}/remote.php/dav/files/{quote(user, safe='')}/" + p
    headers = {"Depth": str(int(depth or 1)),
               "Accept": "application/xml, text/xml, */*"}
    return {"ok": True, "url": url, "method": str(method or "PROPFIND").upper(),
            "headers": headers, "auth": (user, password)}


def owncloud_list(path: str = "") -> dict[str, Any]:
    built = owncloud_build_request(path, "PROPFIND", 1)
    if not built.get("ok"):
        return built
    return _http("PROPFIND", built["url"], headers=built["headers"], auth=built["auth"])


# --- IPFS Kubo (#669/#670) ---
def _ipfs_base() -> str:
    return (os.getenv("IPFS_API_URL") or "http://127.0.0.1:5001").rstrip("/")


def ipfs_version() -> dict[str, Any]:
    return _http("POST", _ipfs_base() + "/api/v0/version")


def ipfs_id() -> dict[str, Any]:
    return _http("POST", _ipfs_base() + "/api/v0/id")


def ipfs_cat(cid: str) -> dict[str, Any]:
    cid = str(cid or "").strip()
    if not cid:
        return {"ok": False, "error": "cid is required"}
    return _http("POST", _ipfs_base() + "/api/v0/cat", params={"arg": cid})


def ipfs_add(content: bytes | str, filename: str = "") -> dict[str, Any]:
    gate = _gate(require_write=True)
    if not gate.get("ok"):
        return gate
    httpx = _httpx()
    if httpx is None:
        return {"ok": False, "error": "httpx not installed"}
    data = content.encode("utf-8") if isinstance(content, str) else content
    try:
        files = {"file": (filename or "file", data)}
        with httpx.Client(timeout=60.0, follow_redirects=True) as client:
            response = client.post(_ipfs_base() + "/api/v0/add?pin=true", files=files)
        out: dict[str, Any] = {"ok": response.is_success, "status": response.status_code,
                               "env": gate["env"]}
        try:
            out["data"] = response.json()
        except Exception:
            out["text"] = response.text[:1000]
        if not response.is_success:
            out["error"] = f"HTTP {response.status_code}"
        return out
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


# --- Arweave (#673) ---
def _arweave_base() -> str:
    return (os.getenv("ARWEAVE_BASE_URL") or "https://arweave.net").rstrip("/")


def arweave_info() -> dict[str, Any]:
    return _http("GET", _arweave_base() + "/info")


def arweave_get_transaction(tx_id: str) -> dict[str, Any]:
    tx_id = str(tx_id or "").strip()
    if not tx_id:
        return {"ok": False, "error": "tx_id is required"}
    return _http("GET", _arweave_base() + "/tx/" + quote(tx_id, safe=""))


def arweave_get_data(tx_id: str) -> dict[str, Any]:
    tx_id = str(tx_id or "").strip()
    if not tx_id:
        return {"ok": False, "error": "tx_id is required"}
    return _http("GET", _arweave_base() + "/" + quote(tx_id, safe=""))


# --------------------------------------------------------------------------- #
# info
# --------------------------------------------------------------------------- #
def storage_get_info() -> dict[str, Any]:
    return {
        "name": "OKTIMAS cloud + decentralized storage (Google Drive, Dropbox, Box, Egnyte, pCloud, ownCloud, IPFS, Arweave)",
        "repos": dict(_REPOS),
        "license": "official SDKs (Drive API client / Dropbox MIT / Box MIT) + clean-room REST clients",
        "available": is_storage_available(),
        "default_env": "sandbox",
        "live_gate": "STORAGE_ENV=production + STORAGE_ALLOW_LIVE=1 (Tier 3)",
        "write_gate": "STORAGE_ALLOW_WRITE=1",
        "capabilities": [
            "is_storage_available", "storage_config_summary",
            "gdrive_list_files", "gdrive_get_file_metadata", "gdrive_download",
            "dropbox_list_folder", "dropbox_get_metadata", "dropbox_download",
            "box_get_user_me", "box_list_folder_items", "box_get_file",
            "egnyte_build_request", "egnyte_list_folder",
            "pcloud_build_request", "pcloud_userinfo", "pcloud_list_folder",
            "owncloud_build_request", "owncloud_list",
            "ipfs_version", "ipfs_id", "ipfs_cat", "ipfs_add",
            "arweave_info", "arweave_get_transaction", "arweave_get_data",
        ],
    }


__all__ = [
    "is_storage_available", "storage_config_summary", "storage_get_info",
    "gdrive_list_files", "gdrive_get_file_metadata", "gdrive_download",
    "dropbox_list_folder", "dropbox_get_metadata", "dropbox_download",
    "box_get_user_me", "box_list_folder_items", "box_get_file",
    "egnyte_build_request", "egnyte_list_folder",
    "pcloud_build_request", "pcloud_userinfo", "pcloud_list_folder",
    "owncloud_build_request", "owncloud_list",
    "ipfs_version", "ipfs_id", "ipfs_cat", "ipfs_add",
    "arweave_info", "arweave_get_transaction", "arweave_get_data",
]
