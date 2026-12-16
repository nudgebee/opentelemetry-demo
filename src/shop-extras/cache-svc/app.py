import logging, threading
from flask import Flask, request, jsonify

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logging.getLogger("werkzeug").setLevel(logging.ERROR)
log = logging.getLogger("cache-svc")
app = Flask(__name__)
store = {}
lock = threading.Lock()


@app.get("/get")
def get():
    with lock:
        v = store.get(request.args["key"])
    if v is None:
        return jsonify(error="miss"), 404
    return jsonify(v)


@app.post("/set")
def set_():
    with lock:
        store[request.args["key"]] = request.get_json(force=True)
    return jsonify(ok=True)


@app.post("/admin/compact")
def compact():
    with lock:
        n = len(store)
        store.clear()
    log.info("compaction done entries=%d", n)
    return jsonify(removed=n)


app.run(host="0.0.0.0", port=8080, threaded=True)
