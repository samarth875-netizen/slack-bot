"""Web entry point for hosting the bot on Hack Club Nest with gunicorn.

Run locally:  gunicorn -b 127.0.0.1:3000 wsgi:flask_app
Slack sends events to:  https://<your-nest-url>/slack/events
"""

from flask import Flask, request
from slack_bolt.adapter.flask import SlackRequestHandler

from bot import app

flask_app = Flask(__name__)
handler = SlackRequestHandler(app)


@flask_app.route("/slack/events", methods=["POST"])
def slack_events():
    return handler.handle(request)


@flask_app.route("/", methods=["GET"])
def health():
    return "Slack bot is running"
