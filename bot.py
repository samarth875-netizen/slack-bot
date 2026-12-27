import json
import os
import re
from pathlib import Path

from dotenv import load_dotenv
from slack_bolt import App

load_dotenv()

app = App(
    token=os.environ["SLACK_BOT_TOKEN"],
    signing_secret=os.environ["SLACK_SIGNING_SECRET"],
)

CHANNEL_ID = os.environ["CHANNEL_ID"]

# Feature 2: codewords and the reply for each one (change these to whatever you like)
CODEWORDS = {
    "pineapple": "Psst, you found the secret codeword! :key: <@{user}>",
    "candycane": "Sweet! You found the holiday codeword! :candy: <@{user}>",
}

# Feature 3: words that get a reaction (change these to whatever you like)
REACTIONS = [
    (r"\b(hello|hi|hey)\b", "wave"),
    (r"\bthanks?\b", "heart"),
    (r"\bsnow\b", "snowflake"),
]

# Feature 4: join counter, saved to a small JSON file next to this script
COUNTER_FILE = Path(__file__).with_name("join_counts.json")

BOT_USER_ID = None


def load_counts():
    try:
        return json.loads(COUNTER_FILE.read_text(encoding="utf-8"))
    except (FileNotFoundError, ValueError):
        return {}


def save_counts(counts):
    COUNTER_FILE.write_text(json.dumps(counts), encoding="utf-8")


def count_join(channel):
    counts = load_counts()
    counts[channel] = counts.get(channel, 0) + 1
    save_counts(counts)
    return counts[channel]


# Feature 0: welcome anyone who joins the channel
@app.event("member_joined_channel")
def welcome(event, say, client):
    global BOT_USER_ID
    if event["channel"] != CHANNEL_ID:
        return
    if BOT_USER_ID is None:
        BOT_USER_ID = client.auth_test()["user_id"]
    if event.get("user") == BOT_USER_ID:
        return  # do not welcome ourselves when the bot is invited
    join_number = count_join(CHANNEL_ID)
    sent = say(
        channel=CHANNEL_ID,
        text=(
            f"Welcome to the channel, <@{event['user']}>! :wave: "
            f"You are member #{join_number} to join."
        ),
    )
    # Feature 1: react to our own welcome message
    client.reactions_add(channel=CHANNEL_ID, timestamp=sent["ts"], name="wave")


# Feature 2 + 3: handle codewords and word reactions in one message handler
# (a single handler runs both, so a codeword reply never blocks reactions)
@app.message()
def handle_message(event, say, client):
    if event.get("bot_id"):
        return
    text = event.get("text", "").lower()
    # secret codewords: reply to the first one found
    for word, reply in CODEWORDS.items():
        if word in text:
            say(reply.format(user=event["user"]))
            break
    # word reactions
    if event.get("ts"):
        for pattern, emoji in REACTIONS:
            if re.search(pattern, text):
                client.reactions_add(
                    channel=event["channel"], timestamp=event["ts"], name=emoji
                )


if __name__ == "__main__":
    app.start(port=int(os.environ.get("PORT", 3000)))
