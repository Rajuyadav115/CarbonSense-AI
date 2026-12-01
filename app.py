"""CarbonSense AI - Flask web app (SDG 13: Climate Action)."""
from flask import Flask, jsonify, render_template, request
from advisor import analyse
from chatbot import reply
from emissions import DEFAULTS, DIET_ORDER

app = Flask(__name__)


def _clean(payload):
    d = dict(DEFAULTS)
    for k, v in (payload or {}).items():
        if k not in d:
            continue
        if k == "diet":
            d[k] = v if v in DIET_ORDER else d[k]
        else:
            try:
                d[k] = max(0.0, float(v))
            except (TypeError, ValueError):
                pass
    d["household_size"] = max(1, int(d["household_size"]))
    d["recycles"] = int(d["recycles"] > 0)
    return d


@app.route("/")
def index():
    return render_template("index.html", defaults=DEFAULTS)


@app.route("/api/analyse", methods=["POST"])
def api_analyse():
    return jsonify(analyse(_clean(request.get_json(silent=True))))


@app.route("/api/chat", methods=["POST"])
def api_chat():
    msg = (request.get_json(silent=True) or {}).get("message", "")[:300]
    return jsonify({"reply": reply(msg)})


if __name__ == "__main__":
    app.run(debug=False, port=5000)
