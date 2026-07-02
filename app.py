from pathlib import Path
import json
from datetime import datetime
from urllib.parse import parse_qs

from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
STORAGE_DIR = BASE_DIR / "storage"
DATA_FILE = STORAGE_DIR / "data.json"


def ensure_storage() -> None:
    STORAGE_DIR.mkdir(exist_ok=True)
    if not DATA_FILE.exists():
        DATA_FILE.write_text("{}\n", encoding="utf-8")


def load_messages() -> dict:
    ensure_storage()
    with DATA_FILE.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def save_message(username: str, message: str) -> str:
    ensure_storage()
    messages = load_messages()
    timestamp = str(datetime.now())
    messages[timestamp] = {"username": username, "message": message}
    with DATA_FILE.open("w", encoding="utf-8") as handle:
        json.dump(messages, handle, indent=2, ensure_ascii=False)
        handle.write("\n")
    return timestamp


@app.route("/")
def index() -> str:
    return render_template("index.html")


@app.route("/message", methods=["GET", "POST"])
def message() -> str:
    if request.method == "POST":
        raw_data = request.get_data(as_text=True)
        parsed = parse_qs(raw_data, keep_blank_values=True)
        username = parsed.get("username", [""])[0].strip()
        message_text = parsed.get("message", [""])[0].strip()

        if username and message_text:
            save_message(username, message_text)
            return redirect(url_for("read_messages"))
        return render_template("message.html", error="Please fill both fields.")

    return render_template("message.html")


@app.route("/read")
def read_messages() -> str:
    messages = load_messages()
    return render_template("read.html", messages=messages)


@app.errorhandler(404)
def not_found(_error):
    return render_template("error.html"), 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=3000)
