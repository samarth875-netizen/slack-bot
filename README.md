# Slackbot for Advent

A tiny Slack welcomer bot written in Python with
[Slack Bolt for Python](https://docs.slack.dev/tools/bolt-python/).

When someone joins the configured channel, the bot welcomes them and reacts to its own
welcome message with 👋. It also replies when someone says one of the secret codewords:
`pineapple` or `candycane` (case-insensitive). It also reacts to chat: 👋 to `hello`,
`hi` or `hey`, ❤️ to `thanks`, and ❄️ to `snow`. It also counts joins per channel in
`join_counts.json` and shows the join number in the welcome message.

Extra features beyond welcoming:

1. Secret codewords: replies to `pineapple` and `candycane`.
2. Word reactions: adds 👋, ❤️ or ❄️ to messages that contain `hello`/`hi`/`hey`, `thanks` or `snow`.
3. Join counter: counts joins per channel and says the join number in the welcome message.

`bot.py` is left empty on purpose: the code is added separately. This folder contains
everything else needed to configure, run, and publish the project.

## Folder layout

| Path | Purpose |
| --- | --- |
| `bot.py` | Your bot code (added separately) |
| `requirements.txt` | Python packages the bot needs (`slack_bolt`, `python-dotenv`) |
| `.env.example` | Template for your secrets; copy it to `.env` |
| `.gitignore` | Keeps `.env`, `.venv`, caches, and logs out of git |
| `assets/` | Put your hand-drawn bot icon here (for example `assets/icon.png`) |
| `README.md` | This guide |

## Environment variables

| Variable | Required | Description |
| --- | --- | --- |
| `SLACK_BOT_TOKEN` | Yes | Bot User OAuth Token from **OAuth & Permissions** (`xoxb-...`) |
| `SLACK_SIGNING_SECRET` | Yes | Signing Secret from **Basic Information -> App Credentials** |
| `CHANNEL_ID` | Yes | Channel to welcome people in (click the channel name -> Channel ID, starts with `C`) |
| `PORT` | No | Port the bot listens on (default `3000`) |

## 1. Configure the Slack app

In your app at <https://api.slack.com/apps>:

1. **OAuth & Permissions -> Scopes -> Bot Token Scopes**: add
   - `chat:write` (post messages)
   - `reactions:write` (add the 👋 reaction)
2. **Event Subscriptions**: turn **Enable Events** on and add these **bot events**
   - `member_joined_channel` (someone joined)
   - `message.channels` (messages in public channels, for the codeword)
3. Leave **Socket Mode off**. **Interactivity** and **Slash Commands** are not needed.
4. **Install App** to your workspace, then copy the **Bot User Token** (`xoxb-...`) and the
   **Signing Secret**.
5. Create a **public** test channel, invite the bot (`/invite @your-bot`), and copy the
   channel's **Channel ID**.
6. In **Basic Information**, set the app's display name, description, and your hand-drawn
   app icon (see `assets/`).

## 2. Run it locally

Requires Python 3.10+ (tested on Python 3.14).

```powershell
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env          # macOS/Linux: cp .env.example .env
```

Fill in `.env` with your real values:

```env
SLACK_BOT_TOKEN=xoxb-...
SLACK_SIGNING_SECRET=...
CHANNEL_ID=C...
```

Start the bot (once `bot.py` has your code, listening on port 3000 at `/slack/events`):

```powershell
python bot.py
```

Expose it with ngrok in a second terminal:

```powershell
ngrok http 3000
```

Then put `https://<your-ngrok-url>/slack/events` in **Event Subscriptions -> Request URL**
and save. It should show a **Verified** checkmark.

## 3. Test it

- Add someone (or another bot) to your channel -> the welcome message appears and gets a 👋 reaction.
- Type `pineapple` in the channel -> the bot replies with the codeword message.

## 4. Publish it

- Publish this folder as a **public** GitHub repository (for example with GitHub Desktop).
- Confirm `.env` is **not** committed (`.gitignore` already excludes it).
- Commit and push regularly while you work.
- Keep your Lapse **unlisted** so the recording (which will show your `.env`) stays private.

## Hosting note

`python bot.py` uses Slack Bolt's built-in development server, which is fine for local testing
and ngrok. For 24/7 hosting on Hack Club Nest, `wsgi.py` wraps the same bot in Flask and is
served with gunicorn, for example:

```bash
gunicorn -b 127.0.0.1:<your-nest-port> wsgi:flask_app
```

The Slack Request URL is then `https://<your-subdomain>.<username>.hackclub.app/slack/events`.
On Nest, get a free port with `nest get_port`, add a subdomain with
`nest caddy add <name>.<username>.hackclub.app --proxy localhost:<port>`, and keep gunicorn
running with a systemd user service. Port defaults to 3000; set `PORT` in `.env` to change it.
