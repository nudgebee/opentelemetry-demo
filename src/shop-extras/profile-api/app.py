import logging, os, urllib.request, json
from flask import Flask, request, jsonify

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logging.getLogger("werkzeug").setLevel(logging.ERROR)
log = logging.getLogger("profile-api")
GRAPH = os.environ["GRAPH_URL"]
EXPAND_FRIENDS = os.environ.get("EXPAND_FRIENDS", "false") == "true"
app = Flask(__name__)


def get(path):
    with urllib.request.urlopen(f"{GRAPH}{path}", timeout=5) as r:
        return json.load(r)


@app.get("/profile")
def profile():
    uid = request.args.get("id", "1")
    try:
        friends = get(f"/friends?id={uid}")["ids"]
        if EXPAND_FRIENDS:
            friends = [get(f"/user?id={f}") for f in friends]
    except Exception:
        log.error("request failed")
        return jsonify(error="internal error"), 500
    return jsonify(id=uid, friends=friends)


app.run(host="0.0.0.0", port=8080, threaded=True)
