import os

from dotenv import load_dotenv
from slack_bolt import App

load_dotenv()

app = App(
    token=os.environ["SLACK_BOT_TOKEN"],
    signing_secret=os.environ["SLACK_SIGNING_SECRET"],
)

CHANNEL_ID = os.environ["CHANNEL_ID"]
CODEWORD = "pineapple"  # change this to whatever you like


# Feature 0: welcome anyone who joins the channel
@app.event("member_joined_channel")
def welcome(event, say, client):
    if event["channel"] != CHANNEL_ID:
        return
    sent = say(
        channel=CHANNEL_ID,
        text=f"Welcome to the channel, <@{event['user']}>! :wave:",
    )
    # Feature 1: react to our own welcome message
    client.reactions_add(channel=CHANNEL_ID, timestamp=sent["ts"], name="wave")


# Feature 2: reply when someone says the secret codeword
@app.message()
def secret_codeword(event, say):
    if event.get("bot_id") or CODEWORD not in event.get("text", "").lower():
        return
    say(f"Psst, you found the secret codeword! :key: <@{event['user']}>")


if __name__ == "__main__":
    app.start(port=int(os.environ.get("PORT", 3000)))
