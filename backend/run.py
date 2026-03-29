"""Development entrypoint for the FinFlow backend.

This file gives local development a stable `python run.py` command while the
application factory continues to support Flask CLI and tests.
"""

from __future__ import annotations

import os

from dotenv import load_dotenv

from app import create_app
from flask import Flask

load_dotenv()

app = create_app(os.environ.get("FLASK_ENV", "development"))


@app.route("/")
def home():
    return "Flask is working!"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=app.config.get("TESTING") is not True)



