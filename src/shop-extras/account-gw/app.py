import logging, os, time, urllib.request, urllib.error, json, threading
from flask import Flask, jsonify

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logging.getLogger("werkzeug").setLevel(logging.ERROR)
log = logging.getLogger("account-gw")
TOKEN_URL = os.environ["TOKEN_URL"]
LEDGER_URL = os.environ["LEDGER_URL"]
CACHE_TTL_S = int(open("/etc/app/config/CACHE_TTL_S").read().strip())
app = Flask(__name__)
cache = {"token": None, "fetched": 0.0}
lock = threading.Lock()


def service_token():
    with lock:
        if cache["token"] is None or time.time() - cache["fetched"] > CACHE_TTL_S:
            with urllib.request.urlopen(f"{TOKEN_URL}/token", timeout=3) as r:
                cache["token"] = json.load(r)["token"]
            cache["fetched"] = time.time()
        return cache["token"]


@app.get("/balance")
def balance():
    try:
        req = urllib.request.Request(f"{LEDGER_URL}/balance", headers={"Authorization": f"Bearer {service_token()}"})
        with urllib.request.urlopen(req, timeout=3) as r:
            return jsonify(json.load(r))
    except urllib.error.HTTPError as e:
        log.error("upstream rejected request")
        return jsonify(error="bad gateway"), 502
    except Exception:
        log.error("request failed")
        return jsonify(error="internal error"), 500


app.run(host="0.0.0.0", port=8080, threaded=True)
