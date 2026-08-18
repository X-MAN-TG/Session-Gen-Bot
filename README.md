# Session Generator

A Telegram bot that generates **Pyrogram** and **Telethon** session strings for your own account — nothing stored, nothing logged, nothing sent anywhere but back to you.

Built on **aiogram** for the bot layer, with **Pyrogram** or **Telethon** spun up only for the duration of the login step to speak MTProto and export the string.

---

## Features

- **Two session flavors** — Pyrogram or Telethon, selected per generation
- **Two credential modes** — the bot's default API ID/Hash, or your own personal pair
- **Zero persistence** — no database, no disk writes, no logs of anything sensitive; state lives in memory only and is discarded the moment a flow ends
- **Self-cleaning chat** — every message you send during login (phone, code, password, API credentials) is deleted immediately after it's read; the bot's own prompts are edited in place rather than piling up
- **Message effects** — the welcome screen and successful generation each land with a distinct Telegram message effect (🔥 / 🎉), not just plain text
- **5-minute idle timeout per step** — with countdown warnings at 1 minute, 30 seconds, and 10 seconds before a stalled flow is auto-cancelled and any open login session is disconnected
- **Inline-button flow** — no commands to memorize; `/start` and `/ping` are the only two registered commands
- **Docker-ready**, deploys cleanly to Railway or any container host

## Architecture

```
Session-gen/
├── main.py               # aiogram bot: routing, flow logic, message effects
├── session_manager.py     # in-memory flow state, panel/notice tracking, countdown timer
├── flavors.py             # Pyrogram / Telethon adapters — identical interface, different SDK calls
├── ui.py                  # all message copy, fonts, and keyboards
├── config.py               # environment configuration
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── .env.example
```

**Bot layer (aiogram)** owns everything Telegram-API-facing: commands, inline keyboards, editing/deleting messages, message effects, and the countdown timer. It never touches a user's Telegram account directly.

**Auth layer (Pyrogram or Telethon)** is only ever instantiated once a user reaches the phone-number step, and only for that one login. It's disconnected the instant the flow ends — on success, cancellation, error, or timeout.

## Prerequisites

- Python 3.11+
- A bot token from [@BotFather](https://t.me/BotFather)
- A default API ID / API Hash from [my.telegram.org/apps](https://my.telegram.org/apps) (used as the fallback when a user doesn't supply their own)

## Configuration

| Variable | Required | Description |
|---|---|---|
| `BOT_TOKEN` | Yes | Token from @BotFather |
| `API_ID` | Yes | Default numeric API ID |
| `API_HASH` | Yes | Default API Hash |
| `ADMIN_IDS` | No | Comma-separated user IDs, reserved for future admin tooling |
| `FLOW_TIMEOUT_SECONDS` | No | Idle timeout per step, default `300`. Keep at 60s or above — the countdown warnings assume at least a minute of runway. |

Copy `.env.example` to `.env` and fill it in for local/Docker use.

## Deploying to Railway

1. Push this repo to GitHub.
2. In Railway: **New Project → Deploy from GitHub repo**, select it. The `Dockerfile` is picked up automatically — no build config needed.
3. Under **Variables**, add `BOT_TOKEN`, `API_ID`, `API_HASH` (and `ADMIN_IDS` / `FLOW_TIMEOUT_SECONDS` if you want non-defaults).
4. Deploy, then check **Deploy Logs** for `Starting bot...` with no errors.
5. Message your bot with `/start` to confirm it's live.

This is a polling bot (no inbound HTTP), so no public domain or port is required. One Railway-specific note: on the free/hobby tier, a container restart clears all in-memory state — anyone mid-flow simply has to tap **Generate** again. No data is lost because none was being kept in the first place.

## Local / Docker

```bash
git clone <this-repo>
cd Session-gen
cp .env.example .env   # fill in your values
docker compose up -d --build
```

Or without Docker:

```bash
pip install -r requirements.txt
python main.py
```

## Using the bot

1. `/start` — welcome screen, tap **⚡ Generate Session**
2. Choose **Pyrogram** or **Telethon**
3. Choose **Default** credentials or **Use My Own** (with a link to my.telegram.org/apps if you need to get your own)
4. Enter your phone number, then the verification code, then your 2FA password if the account has one
5. Receive your session string

Tap **✕ Cancel** at any step to abort — the flow is dropped immediately and any open login connection is closed.

## Security

- **No database, no disk writes.** All flow state — phone, code, credentials, the live client — lives in a plain in-memory dict and is discarded the moment a flow ends.
- **Inputs are deleted from the chat as soon as they're read.** Your phone number, verification code, 2FA password, and any custom API ID/Hash you type are removed from the conversation immediately after the bot processes them.
- **No silent side effects.** An earlier version of this project made the freshly-authenticated user client silently join a preset group and channel before showing the session string — in `Pyro.join()` / `Tele.join()` in `flavors.py`, called from `_finish()` in `main.py`. That code has been removed in full. This bot now does exactly one thing: authenticate, export, disconnect.
- **The session string itself is still the equivalent of your account password.** This bot can't protect you from sharing it after the fact — treat it like a credential, store it in an environment variable or secret manager, and never paste it into a public chat, repo, or script.

## Roadmap

- Possible edge deployment via Cloudflare Workers (would require a GramJS + Durable Objects rewrite for the MTProto layer, since Workers are stateless per-request and Pyrogram/Telethon have no JS equivalent — the current Python/aiogram stack is the recommended path for now).

## Disclaimer

This bot logs into Telegram accounts on the user's own request, for the sole purpose of exporting a session string back to that same user. It is intended for developers generating a session string for their own account. Never deploy a modified version that persists, transmits, or acts on a user's session without their explicit, visible consent.

## License

MIT
