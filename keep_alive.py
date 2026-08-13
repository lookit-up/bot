"""
Tiny Flask server whose only job is to answer HTTP pings so an external
uptime service (see README) can keep this Repl awake 24/7 on the free tier.
It carries no bot logic — main.py starts this in a background thread and
then runs the actual Discord bot on the main thread.
"""

from flask import Flask
from threading import Thread

app = Flask(__name__)


@app.route("/")
def home():
    return "LookIt bot is alive."


def run():
    app.run(host="0.0.0.0", port=8080)


def keep_alive():
    t = Thread(target=run)
    t.daemon = True
    t.start()
