"""Social / chat platform integrations for OKTIMAS — rows #682–#698.

| Row | Platform | Binding | Env |
|---|---|---|---|
| 682 | AT Protocol (Bluesky) | official ``atproto`` | ``BLUESKY_HANDLE``, ``BLUESKY_PASSWORD`` |
| 683 | Mastodon | official ``Mastodon.py`` | ``MASTODON_BASE_URL``, ``MASTODON_ACCESS_TOKEN`` |
| 684 | Reddit (PRAW) | official ``praw`` | ``REDDIT_CLIENT_ID``, ``REDDIT_CLIENT_SECRET``, ``REDDIT_USER_AGENT`` |
| 685 | X/Twitter (tweepy) | official ``tweepy`` (Bearer/OAuth2) | ``TWITTER_BEARER_TOKEN`` |
| 686 | Telegram Bot (python-telegram-bot) | official ``python-telegram-bot`` | ``TELEGRAM_BOT_TOKEN`` |
| 687 | Telegram Bot (aiogram) | official ``aiogram`` | ``TELEGRAM_BOT_TOKEN`` |
| 688 | Telegram MTProto (Telethon) | official ``Telethon`` | ``TELEGRAM_API_ID``, ``TELEGRAM_API_HASH``, ``TELEGRAM_SESSION`` |
| 689 | Discord (discord.py) | ``discord.py`` + clean-room REST ``/users/@me`` | ``DISCORD_BOT_TOKEN`` |
| 690 | Discord (nextcord) | ``nextcord`` | ``DISCORD_BOT_TOKEN`` |
| 696 | Slack (Bolt Python + WebClient) | official ``slack_sdk`` + ``slack_bolt`` | ``SLACK_BOT_TOKEN``, ``SLACK_SIGNING_SECRET`` |
| 697 | Google Chat bot | clean-room incoming webhook | ``GOOGLE_CHAT_WEBHOOK_URL`` |
| 698 | Microsoft Teams bot | clean-room Bot Framework REST | ``TEAMS_APP_ID``, ``TEAMS_APP_PASSWORD`` |

Non-Python rows (#691 JDA Java, #693 Hubot JS, #694 Lita Ruby, #695 Bolt JS, #692
Errbot framework) is wave mein cover nahi — doc mein honest note.

Safety
------
* Import never blocked; missing SDK/creds => clean ``{"ok": False, ...}``.
* No network at import; no network in tests.
* Sandbox default (``SOCIAL_ENV=sandbox``). Production double-gated:
  ``SOCIAL_ENV=production`` + ``SOCIAL_ALLOW_LIVE=1`` (Tier 3).
* Posting/sending requires ``SOCIAL_ALLOW_WRITE=1`` (public posting is external).
* Secrets only from env; never logged.
"""

from __future__ import annotations

import asyncio
import logging
import os
from typing import Any, Mapping
from urllib.parse import quote, urlencode

_logger = logging.getLogger("oktimas.social")

_ENV_KEYS = ("SOCIAL_ENV", "SOCIAL_ALLOW_LIVE", "SOCIAL_ALLOW_WRITE",
             "BLUESKY_HANDLE", "BLUESKY_PASSWORD", "BLUESKY_PDS_URL",
             "MASTODON_BASE_URL", "MASTODON_ACCESS_TOKEN",
             "REDDIT_CLIENT_ID", "REDDIT_CLIENT_SECRET", "REDDIT_USER_AGENT",
             "TWITTER_BEARER_TOKEN",
             "TELEGRAM_BOT_TOKEN", "TELEGRAM_API_ID", "TELEGRAM_API_HASH", "TELEGRAM_SESSION",
             "DISCORD_BOT_TOKEN", "SLACK_BOT_TOKEN", "SLACK_SIGNING_SECRET",
             "GOOGLE_CHAT_WEBHOOK_URL", "TEAMS_APP_ID", "TEAMS_APP_PASSWORD",
             "TEAMS_SERVICE_URL")


def _httpx() -> Any | None:
    try:
        import httpx  # type: ignore
        return httpx
    except Exception:  # pragma: no cover
        return None


def is_social_available() -> bool:
    return _httpx() is not None


def _gate(require_write: bool = False) -> dict[str, Any]:
    env = (os.getenv("SOCIAL_ENV") or "sandbox").strip().lower()
    if env not in ("sandbox", "production"):
        return {"ok": False, "env": env,
                "error": "SOCIAL_ENV must be 'sandbox' or 'production', got %r" % env}
    if env == "production" and os.getenv("SOCIAL_ALLOW_LIVE") != "1":
        return {"ok": False, "env": env, "tier": 3,
                "error": "production social refused: set SOCIAL_ALLOW_LIVE=1 (Tier 3)"}
    if require_write and os.getenv("SOCIAL_ALLOW_WRITE") != "1":
        return {"ok": False, "env": env,
                "error": "write refused: set SOCIAL_ALLOW_WRITE=1 (posting is external)"}
    return {"ok": True, "env": env}


def social_config_summary() -> dict[str, Any]:
    env = (os.getenv("SOCIAL_ENV") or "sandbox").strip().lower()
    return {
        "env": env,
        "bluesky_configured": bool(os.getenv("BLUESKY_HANDLE") and os.getenv("BLUESKY_PASSWORD")),
        "mastodon_configured": bool(os.getenv("MASTODON_BASE_URL") and os.getenv("MASTODON_ACCESS_TOKEN")),
        "reddit_configured": bool(os.getenv("REDDIT_CLIENT_ID") and os.getenv("REDDIT_CLIENT_SECRET")),
        "twitter_token_present": bool(os.getenv("TWITTER_BEARER_TOKEN")),
        "telegram_bot_token_present": bool(os.getenv("TELEGRAM_BOT_TOKEN")),
        "telegram_mtproto_configured": bool(os.getenv("TELEGRAM_API_ID") and os.getenv("TELEGRAM_API_HASH")),
        "discord_token_present": bool(os.getenv("DISCORD_BOT_TOKEN")),
        "slack_token_present": bool(os.getenv("SLACK_BOT_TOKEN")),
        "google_chat_webhook_present": bool(os.getenv("GOOGLE_CHAT_WEBHOOK_URL")),
        "teams_configured": bool(os.getenv("TEAMS_APP_ID") and os.getenv("TEAMS_APP_PASSWORD")),
        "live_gate": "SOCIAL_ENV=production + SOCIAL_ALLOW_LIVE=1 (Tier 3)",
        "write_gate": "SOCIAL_ALLOW_WRITE=1",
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
                for k, v in data.items() if not k.startswith("_")}
    return str(obj)


# --------------------------------------------------------------------------- #
# #682 AT Protocol / Bluesky
# --------------------------------------------------------------------------- #
def bluesky_client() -> tuple[Any | None, dict[str, Any]]:
    gate = _gate()
    if not gate.get("ok"):
        return None, gate
    handle = (os.getenv("BLUESKY_HANDLE") or "").strip()
    password = os.getenv("BLUESKY_PASSWORD") or ""
    pds = (os.getenv("BLUESKY_PDS_URL") or "https://bsky.social").strip()
    if not handle or not password:
        return None, {"ok": False, "error": "missing credentials: set BLUESKY_HANDLE and BLUESKY_PASSWORD"}
    try:
        from atproto import Client as AtClient  # type: ignore

        client = AtClient(base_url=pds)
        return client, {"ok": True, "env": gate["env"], "handle": handle, "password": password}
    except Exception as exc:
        return None, {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def bluesky_login() -> dict[str, Any]:
    client, info = bluesky_client()
    if client is None:
        return info
    try:
        client.login(info["handle"], info["password"])
        profile = client.get_profile(info["handle"])
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "env": info["env"], "profile": _plain(profile)}


def bluesky_get_profile(actor: str) -> dict[str, Any]:
    actor = str(actor or "").strip()
    if not actor:
        return {"ok": False, "error": "actor is required"}
    client, info = bluesky_client()
    if client is None:
        return info
    try:
        return {"ok": True, "data": _plain(client.get_profile(actor))}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def bluesky_post(text: str) -> dict[str, Any]:
    text = str(text or "").strip()
    if not text:
        return {"ok": False, "error": "text is required"}
    gate = _gate(require_write=True)
    if not gate.get("ok"):
        return gate
    client, info = bluesky_client()
    if client is None:
        return info
    try:
        client.login(info["handle"], info["password"])
        post = client.send_post(text)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "env": info["env"], "post": _plain(post)}


# --------------------------------------------------------------------------- #
# #683 Mastodon
# --------------------------------------------------------------------------- #
def _mastodon_client() -> tuple[Any | None, dict[str, Any]]:
    gate = _gate()
    if not gate.get("ok"):
        return None, gate
    base = (os.getenv("MASTODON_BASE_URL") or "").strip()
    token = (os.getenv("MASTODON_ACCESS_TOKEN") or "").strip()
    if not base or not token:
        return None, {"ok": False,
                      "error": "missing credentials: set MASTODON_BASE_URL and MASTODON_ACCESS_TOKEN"}
    try:
        from mastodon import Mastodon  # type: ignore

        return Mastodon(access_token=token, api_base_url=base), {"ok": True, "env": gate["env"]}
    except Exception as exc:
        return None, {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def mastodon_verify_credentials() -> dict[str, Any]:
    client, info = _mastodon_client()
    if client is None:
        return info
    try:
        return {"ok": True, "data": _plain(client.account_verify_credentials())}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def mastodon_timeline_home(limit: int = 20) -> dict[str, Any]:
    client, info = _mastodon_client()
    if client is None:
        return info
    try:
        return {"ok": True, "data": _plain(client.timeline_home(limit=int(limit or 20)))}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def mastodon_post(text: str, visibility: str = "public") -> dict[str, Any]:
    text = str(text or "").strip()
    if not text:
        return {"ok": False, "error": "text is required"}
    gate = _gate(require_write=True)
    if not gate.get("ok"):
        return gate
    client, info = _mastodon_client()
    if client is None:
        return info
    try:
        return {"ok": True, "env": info["env"],
                "data": _plain(client.status_post(text, visibility=visibility))}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


# --------------------------------------------------------------------------- #
# #684 Reddit (PRAW)
# --------------------------------------------------------------------------- #
def _reddit_client() -> tuple[Any | None, dict[str, Any]]:
    gate = _gate()
    if not gate.get("ok"):
        return None, gate
    cid = (os.getenv("REDDIT_CLIENT_ID") or "").strip()
    secret = (os.getenv("REDDIT_CLIENT_SECRET") or "").strip()
    ua = (os.getenv("REDDIT_USER_AGENT") or "OKTIMAS/1.0").strip()
    if not cid or not secret:
        return None, {"ok": False,
                      "error": "missing credentials: set REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET"}
    try:
        import praw  # type: ignore

        reddit = praw.Reddit(client_id=cid, client_secret=secret, user_agent=ua)
        return reddit, {"ok": True, "env": gate["env"]}
    except Exception as exc:
        return None, {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def reddit_hot(subreddit: str, limit: int = 10) -> dict[str, Any]:
    subreddit = str(subreddit or "").strip()
    if not subreddit:
        return {"ok": False, "error": "subreddit is required"}
    reddit, info = _reddit_client()
    if reddit is None:
        return info
    try:
        rows = []
        for post in reddit.subreddit(subreddit).hot(limit=int(limit or 10)):
            rows.append({"id": post.id, "title": post.title,
                         "score": post.score, "url": post.url})
        return {"ok": True, "count": len(rows), "posts": rows}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def reddit_get_submission(submission_id: str) -> dict[str, Any]:
    submission_id = str(submission_id or "").strip()
    if not submission_id:
        return {"ok": False, "error": "submission_id is required"}
    reddit, info = _reddit_client()
    if reddit is None:
        return info
    try:
        sub = reddit.submission(id=submission_id)
        return {"ok": True, "data": {"id": sub.id, "title": sub.title,
                                     "score": sub.score, "selftext": (sub.selftext or "")[:2000]}}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


# --------------------------------------------------------------------------- #
# #685 X / Twitter (tweepy)
# --------------------------------------------------------------------------- #
def _twitter_client() -> tuple[Any | None, dict[str, Any]]:
    gate = _gate()
    if not gate.get("ok"):
        return None, gate
    token = (os.getenv("TWITTER_BEARER_TOKEN") or "").strip()
    if not token:
        return None, {"ok": False, "error": "missing credentials: set TWITTER_BEARER_TOKEN"}
    try:
        import tweepy  # type: ignore

        return tweepy.Client(bearer_token=token), {"ok": True, "env": gate["env"]}
    except Exception as exc:
        return None, {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def twitter_get_me() -> dict[str, Any]:
    client, info = _twitter_client()
    if client is None:
        return info
    try:
        return {"ok": True, "data": _plain(client.get_me())}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def twitter_get_user(username: str) -> dict[str, Any]:
    username = str(username or "").strip()
    if not username:
        return {"ok": False, "error": "username is required"}
    client, info = _twitter_client()
    if client is None:
        return info
    try:
        return {"ok": True, "data": _plain(client.get_user(username=username))}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def twitter_get_tweet(tweet_id: str) -> dict[str, Any]:
    tweet_id = str(tweet_id or "").strip()
    if not tweet_id:
        return {"ok": False, "error": "tweet_id is required"}
    client, info = _twitter_client()
    if client is None:
        return info
    try:
        return {"ok": True, "data": _plain(client.get_tweet(id=tweet_id))}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


# --------------------------------------------------------------------------- #
# #686 python-telegram-bot / #687 aiogram / #688 Telethon
# --------------------------------------------------------------------------- #
def telegram_bot_me(library: str = "ptb") -> dict[str, Any]:
    gate = _gate()
    if not gate.get("ok"):
        return gate
    token = (os.getenv("TELEGRAM_BOT_TOKEN") or "").strip()
    if not token:
        return {"ok": False, "error": "missing credentials: set TELEGRAM_BOT_TOKEN"}
    try:
        if str(library or "ptb").lower() == "aiogram":
            from aiogram import Bot as AiBot  # type: ignore

            bot = AiBot(token=token)

            async def _run() -> Any:
                try:
                    return await bot.get_me()
                finally:
                    try:
                        await bot.session.close()
                    except Exception:
                        pass

            result = asyncio.run(_run())
        else:
            from telegram import Bot as PtbBot  # type: ignore

            bot = PtbBot(token=token)
            result = asyncio.run(bot.get_me())
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "env": gate["env"], "library": library, "data": _plain(result)}


def telethon_client() -> tuple[Any | None, dict[str, Any]]:
    gate = _gate()
    if not gate.get("ok"):
        return None, gate
    api_id = (os.getenv("TELEGRAM_API_ID") or "").strip()
    api_hash = (os.getenv("TELEGRAM_API_HASH") or "").strip()
    session = (os.getenv("TELEGRAM_SESSION") or "oktimas_telegram").strip()
    if not api_id or not api_hash:
        return None, {"ok": False,
                      "error": "missing credentials: set TELEGRAM_API_ID and TELEGRAM_API_HASH"}
    try:
        from telethon import TelegramClient  # type: ignore

        return TelegramClient(session, int(api_id), api_hash), {"ok": True, "env": gate["env"]}
    except Exception as exc:
        return None, {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def telethon_me() -> dict[str, Any]:
    client, info = telethon_client()
    if client is None:
        return info
    try:
        async def _run() -> Any:
            async with client:
                return await client.get_me()
        return {"ok": True, "data": _plain(asyncio.run(_run()))}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


# --------------------------------------------------------------------------- #
# #689 discord.py / #690 nextcord + clean-room Discord REST
# --------------------------------------------------------------------------- #
def discord_build_client(library: str = "discord") -> dict[str, Any]:
    gate = _gate()
    if not gate.get("ok"):
        return gate
    token = (os.getenv("DISCORD_BOT_TOKEN") or "").strip()
    if not token:
        return {"ok": False, "error": "missing credentials: set DISCORD_BOT_TOKEN"}
    try:
        if str(library or "discord").lower() == "nextcord":
            import nextcord  # type: ignore

            client = nextcord.Client(intents=nextcord.Intents.default())
        else:
            import discord  # type: ignore

            client = discord.Client(intents=discord.Intents.default())
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "env": gate["env"], "library": library, "client_type": type(client).__name__}


def discord_get_me_rest() -> dict[str, Any]:
    """Discord REST GET /users/@me (Bot token) — clean-room."""
    gate = _gate()
    if not gate.get("ok"):
        return gate
    token = (os.getenv("DISCORD_BOT_TOKEN") or "").strip()
    if not token:
        return {"ok": False, "error": "missing credentials: set DISCORD_BOT_TOKEN"}
    httpx = _httpx()
    if httpx is None:
        return {"ok": False, "error": "httpx not installed"}
    try:
        with httpx.Client(timeout=30.0, follow_redirects=False) as client:
            response = client.get("https://discord.com/api/v10/users/@me",
                                  headers={"Authorization": f"Bot {token}",
                                           "Accept": "application/json"})
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    try:
        data: Any = response.json()
    except Exception:
        data = {"raw": response.text[:1000]}
    out = {"ok": response.is_success, "status": response.status_code, "data": data}
    if not response.is_success:
        out["error"] = f"HTTP {response.status_code}"
    return out


# --------------------------------------------------------------------------- #
# #696 Slack (Bolt Python + WebClient)
# --------------------------------------------------------------------------- #
def slack_web_client() -> tuple[Any | None, dict[str, Any]]:
    gate = _gate()
    if not gate.get("ok"):
        return None, gate
    token = (os.getenv("SLACK_BOT_TOKEN") or "").strip()
    if not token:
        return None, {"ok": False, "error": "missing credentials: set SLACK_BOT_TOKEN"}
    try:
        from slack_sdk import WebClient  # type: ignore

        return WebClient(token=token), {"ok": True, "env": gate["env"]}
    except Exception as exc:
        return None, {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def slack_auth_test() -> dict[str, Any]:
    client, info = slack_web_client()
    if client is None:
        return info
    try:
        return {"ok": True, "data": _plain(client.auth_test())}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def slack_list_channels(limit: int = 50) -> dict[str, Any]:
    client, info = slack_web_client()
    if client is None:
        return info
    try:
        return {"ok": True, "data": _plain(client.conversations_list(limit=int(limit or 50)))}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def slack_post_message(channel: str, text: str) -> dict[str, Any]:
    channel = str(channel or "").strip()
    text = str(text or "").strip()
    if not channel or not text:
        return {"ok": False, "error": "channel and text are required"}
    gate = _gate(require_write=True)
    if not gate.get("ok"):
        return gate
    client, info = slack_web_client()
    if client is None:
        return info
    try:
        return {"ok": True, "env": info["env"],
                "data": _plain(client.chat_postMessage(channel=channel, text=text))}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def slack_bolt_app() -> dict[str, Any]:
    gate = _gate()
    if not gate.get("ok"):
        return gate
    token = (os.getenv("SLACK_BOT_TOKEN") or "").strip()
    secret = (os.getenv("SLACK_SIGNING_SECRET") or "").strip()
    if not token or not secret:
        return {"ok": False,
                "error": "missing credentials: set SLACK_BOT_TOKEN and SLACK_SIGNING_SECRET"}
    try:
        from slack_bolt import App  # type: ignore

        app = App(token=token, signing_secret=secret, token_verification_enabled=False)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "env": gate["env"], "app_type": type(app).__name__}


# --------------------------------------------------------------------------- #
# #697 Google Chat webhook / #698 Microsoft Teams Bot Framework REST
# --------------------------------------------------------------------------- #
def gchat_build_webhook_request(text: str, thread_key: str = "") -> dict[str, Any]:
    gate = _gate(require_write=True)
    if not gate.get("ok"):
        return gate
    url = (os.getenv("GOOGLE_CHAT_WEBHOOK_URL") or "").strip()
    if not url:
        return {"ok": False, "error": "missing credentials: set GOOGLE_CHAT_WEBHOOK_URL"}
    text = str(text or "").strip()
    if not text:
        return {"ok": False, "error": "text is required"}
    body: dict[str, Any] = {"text": text}
    if thread_key:
        body["thread"] = {"threadKey": str(thread_key)}
    return {"ok": True, "method": "POST", "url": url,
            "headers": {"Content-Type": "application/json; charset=UTF-8"},
            "body": body, "env": gate["env"]}


def gchat_send(text: str, thread_key: str = "") -> dict[str, Any]:
    built = gchat_build_webhook_request(text, thread_key)
    if not built.get("ok"):
        return built
    httpx = _httpx()
    if httpx is None:
        return {"ok": False, "error": "httpx not installed"}
    try:
        with httpx.Client(timeout=30.0, follow_redirects=False) as client:
            response = client.post(built["url"], headers=built["headers"], json=built["body"])
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": response.is_success, "status": response.status_code,
            "data": (response.json() if response.text else {})}


def teams_build_bot_token_request() -> dict[str, Any]:
    app_id = (os.getenv("TEAMS_APP_ID") or "").strip()
    app_password = (os.getenv("TEAMS_APP_PASSWORD") or "").strip()
    if not app_id or not app_password:
        return {"ok": False, "error": "missing credentials: set TEAMS_APP_ID and TEAMS_APP_PASSWORD"}
    return {
        "ok": True,
        "url": "https://login.microsoftonline.com/botframework.com/oauth2/v2.0/token",
        "headers": {"Content-Type": "application/x-www-form-urlencoded"},
        "form": {"grant_type": "client_credentials", "client_id": app_id,
                 "client_secret": app_password,
                 "scope": "https://api.botframework.com/.default"},
    }


def teams_build_activity_request(conversation_id: str, text: str,
                                 service_url: str = "", token: str = "") -> dict[str, Any]:
    gate = _gate(require_write=True)
    if not gate.get("ok"):
        return gate
    conversation_id = str(conversation_id or "").strip()
    text = str(text or "").strip()
    service = (str(service_url or "") or os.getenv("TEAMS_SERVICE_URL") or "").strip().rstrip("/")
    if not conversation_id or not text:
        return {"ok": False, "error": "conversation_id and text are required"}
    if not service:
        return {"ok": False, "error": "service_url is required (arg or TEAMS_SERVICE_URL)"}
    url = f"{service}/v3/conversations/{quote(conversation_id, safe='')}/activities"
    return {"ok": True, "method": "POST", "url": url,
            "headers": {"Content-Type": "application/json",
                        "Authorization": f"Bearer {token}" if token else "Bearer <bot-token>"},
            "body": {"type": "message", "text": text}, "env": gate["env"]}


# --------------------------------------------------------------------------- #
# info
# --------------------------------------------------------------------------- #
def social_get_info() -> dict[str, Any]:
    return {
        "name": "OKTIMAS social / chat platforms",
        "rows": {
            "682": "AT Protocol (Bluesky) — atproto", "683": "Mastodon — Mastodon.py",
            "684": "Reddit — praw", "685": "X/Twitter — tweepy",
            "686": "Telegram Bot — python-telegram-bot", "687": "Telegram Bot — aiogram",
            "688": "Telegram MTProto — Telethon", "689": "Discord — discord.py + REST",
            "690": "Discord — nextcord", "696": "Slack — slack_sdk + slack_bolt",
            "697": "Google Chat — incoming webhook", "698": "Microsoft Teams — Bot Framework REST",
        },
        "not_covered": {"691": "JDA (Java)", "692": "Errbot", "693": "Hubot (JS)",
                        "694": "Lita (Ruby)", "695": "Bolt JS"},
        "available": is_social_available(),
        "default_env": "sandbox",
        "live_gate": "SOCIAL_ENV=production + SOCIAL_ALLOW_LIVE=1 (Tier 3)",
        "write_gate": "SOCIAL_ALLOW_WRITE=1",
        "capabilities": [
            "is_social_available", "social_config_summary",
            "bluesky_client", "bluesky_login", "bluesky_get_profile", "bluesky_post",
            "mastodon_verify_credentials", "mastodon_timeline_home", "mastodon_post",
            "reddit_hot", "reddit_get_submission",
            "twitter_get_me", "twitter_get_user", "twitter_get_tweet",
            "telegram_bot_me", "telethon_client", "telethon_me",
            "discord_build_client", "discord_get_me_rest",
            "slack_web_client", "slack_auth_test", "slack_list_channels",
            "slack_post_message", "slack_bolt_app",
            "gchat_build_webhook_request", "gchat_send",
            "teams_build_bot_token_request", "teams_build_activity_request",
        ],
    }


__all__ = [
    "is_social_available", "social_config_summary", "social_get_info",
    "bluesky_client", "bluesky_login", "bluesky_get_profile", "bluesky_post",
    "mastodon_verify_credentials", "mastodon_timeline_home", "mastodon_post",
    "reddit_hot", "reddit_get_submission",
    "twitter_get_me", "twitter_get_user", "twitter_get_tweet",
    "telegram_bot_me", "telethon_client", "telethon_me",
    "discord_build_client", "discord_get_me_rest",
    "slack_web_client", "slack_auth_test", "slack_list_channels",
    "slack_post_message", "slack_bolt_app",
    "gchat_build_webhook_request", "gchat_send",
    "teams_build_bot_token_request", "teams_build_activity_request",
]
