"""Emily - an empathetic AI companion. Run:  python app.py  then open http://127.0.0.1:5000"""
import os, threading, webbrowser
from flask import Flask, jsonify, render_template, request

def load_env(path=os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")):
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.strip().split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"'))
load_env()
import safety, replies

app = Flask(__name__)

@app.get("/")
def index():
    return render_template("index.html")

@app.post("/chat")
def chat():
    msgs = (request.get_json(silent=True) or {}).get("messages", [])
    if not msgs or msgs[-1].get("role") != "user":
        return jsonify(error="no message"), 400
    last = str(msgs[-1]["content"])[:1500]
    level, _ = safety.assess(last)


    # earlier turns in the same chat that were serious keep Emily extra careful
    earlier = [safety.assess(str(m["content"]))[0] for m in msgs[:-1] if m.get("role") == "user"]
    flagged = level or next((l for l in earlier if l in ("crisis", "harm", "abuse")), None)
    if level in ("crisis", "harm", "abuse"):
        return jsonify(reply=safety.TEXT[level], level=level, links=safety.LINKS[level])
    reply = replies.ai_reply(msgs, flagged)
    if level == "soft":
        reply = reply or safety.TEXT["soft"]
        return jsonify(reply=reply, level="soft", links=safety.LINKS["soft"])
    return jsonify(reply=reply or replies.offline(last), level=None, links=[])

if __name__ == "__main__":
    st, names = replies.status()
    if st == "ok":
        print(f"Emily is running OFFLINE with Ollama model: {replies.MODEL}")
        replies.warm_up()
    elif st == "no_model":
        print(f"Ollama is running but model '{replies.MODEL}' is missing. Run:  ollama pull {replies.MODEL}\nUntil then Emily uses basic built-in replies.")
    else:
        print("Ollama is NOT running. Install it from https://ollama.com, open it, then restart Emily.\nUntil then Emily uses basic built-in replies.")
    threading.Timer(1.2, lambda: webbrowser.open("http://127.0.0.1:5000")).start()
    app.run(host="127.0.0.1", port=5000)
