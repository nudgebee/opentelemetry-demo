import logging, threading, time
from flask import Flask, request, jsonify

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logging.getLogger("werkzeug").setLevel(logging.ERROR)
CONFIG = "/etc/app/config/RATE_LIMIT_RPS"
app = Flask(__name__)
lock = threading.Lock()
bucket = {"tokens": 0.0, "at": time.time(), "rps": 200.0}


def reload_limit():
    while True:
        try:
            bucket["rps"] = float(open(CONFIG).read().strip())
        except Exception:
            pass
        time.sleep(5)


def allow():
    with lock:
        now = time.time()
        bucket["tokens"] = min(bucket["rps"], bucket["tokens"] + (now - bucket["at"]) * bucket["rps"])
        bucket["at"] = now
        if bucket["tokens"] >= 1:
            bucket["tokens"] -= 1
            return True
        return False


@app.get("/query")
def query():
    if not allow():
        return jsonify(error="slow down"), 429
    q = request.args.get("q", "")
    return jsonify(hits=[f"{q}-{i}" for i in range(5)])


threading.Thread(target=reload_limit, daemon=True).start()
app.run(host="0.0.0.0", port=8080, threaded=True)
