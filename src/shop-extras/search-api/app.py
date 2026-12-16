import logging, os, time, threading, urllib.request, urllib.error, json
from flask import Flask, request, jsonify

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logging.getLogger("werkzeug").setLevel(logging.ERROR)
log = logging.getLogger("search-api")
INDEX = os.environ["INDEX_URL"]
MAX_ATTEMPTS = int(os.environ.get("MAX_ATTEMPTS", "6"))
app = Flask(__name__)


def query_index(q):
    delay = 0.25
    for attempt in range(MAX_ATTEMPTS):
        try:
            with urllib.request.urlopen(f"{INDEX}/query?q={q}", timeout=3) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code != 429 or attempt == MAX_ATTEMPTS - 1:
                raise
            time.sleep(delay)
            delay *= 2


def warm_suggestions():
    words = [f"w{i}" for i in range(5000)]
    while True:
        sorted(words, key=lambda w: hash(w + str(time.time())))


@app.get("/search")
def search():
    try:
        hits = query_index(request.args.get("q", ""))
    except Exception:
        log.error("search failed")
        return jsonify(error="internal error"), 500
    return jsonify(hits=hits["hits"])


threading.Thread(target=warm_suggestions, daemon=True).start()
app.run(host="0.0.0.0", port=8080, threaded=True)
