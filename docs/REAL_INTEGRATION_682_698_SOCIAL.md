# Real Integration #682–#698 — Social & Chat Platforms

**Date:** 2026-12-23 · **Status:** ✅ official SDKs + clean-room webhooks, tests green (15/15)
**Module:** `brain/social_messaging_integration.py` · **Tests:** `tests/test_social_messaging_real.py`

---

## 1. Covered rows

| Row | Platform | Binding | Env |
|---|---|---|---|
| 682 | AT Protocol (Bluesky) | official `atproto` | `BLUESKY_HANDLE`, `BLUESKY_PASSWORD` |
| 683 | Mastodon | official `Mastodon.py` | `MASTODON_BASE_URL`, `MASTODON_ACCESS_TOKEN` |
| 684 | Reddit | official `praw` | `REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET` |
| 685 | X/Twitter | official `tweepy` | `TWITTER_BEARER_TOKEN` |
| 686 | Telegram Bot | official `python-telegram-bot` | `TELEGRAM_BOT_TOKEN` |
| 687 | Telegram Bot | official `aiogram` | `TELEGRAM_BOT_TOKEN` |
| 688 | Telegram MTProto | official `Telethon` | `TELEGRAM_API_ID`, `TELEGRAM_API_HASH` |
| 689 | Discord | `discord.py` + clean-room REST | `DISCORD_BOT_TOKEN` |
| 690 | Discord | `nextcord` | `DISCORD_BOT_TOKEN` |
| 696 | Slack | official `slack_sdk` + `slack_bolt` | `SLACK_BOT_TOKEN`, `SLACK_SIGNING_SECRET` |
| 697 | Google Chat | clean-room incoming webhook | `GOOGLE_CHAT_WEBHOOK_URL` |
| 698 | Microsoft Teams | clean-room Bot Framework REST | `TEAMS_APP_ID`, `TEAMS_APP_PASSWORD` |

**Not covered (honest):** #691 JDA (Java), #692 Errbot (framework), #693 Hubot (JS),
#694 Lita (Ruby), #695 Bolt JS (JS) — non-Python stacks; webhook/REST equivalents
covered where applicable.

## 2. Safety

- Sandbox default (`SOCIAL_ENV`); production `SOCIAL_ENV=production` + `SOCIAL_ALLOW_LIVE=1` (Tier 3).
- Posting/sending requires `SOCIAL_ALLOW_WRITE=1` (public posting = external side effect):
  `bluesky_post`, `mastodon_post`, `slack_post_message`, `gchat_send`, `teams_build_activity_request`.
- Tokens only from env; never logged. Tests offline: SDK client construction + builders + gates.

## 3. Verification

```
python -m unittest discover -s tests -p "test_social_messaging_real.py" -v
-> Ran 15 tests ... OK
```

## 4. Notes / limits (honest)

1. **CLI/daemon bots** (Discord gateway, Telegram long-polling, Telethon MTProto) real gateway
   connections ke liye long-running loop chahte hain — module clients construct + REST helpers
   deta hai; daemon lifecycle caller ke paas hai.
2. **tweepy + oauthlib 4.x:** tweepy metadata `oauthlib<4` pin karta hai, lekin OKTIMAS mein
   `kubernetes` ko `oauthlib>=4.0.0` chahiye. `oauthlib 4.0.1` restore kiya; tweepy Bearer
   Client verified working. OAuth1 flows ko live test karke confirm karna hoga.
3. Live calls ke liye real credentials/accounts chahiye (is env mein nahi).
4. `discord.py` presence `discord` module se verify; Discord REST `/users/@me` clean-room helper hai.
