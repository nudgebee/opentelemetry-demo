import logging, os, urllib.request, urllib.error, json
from flask import Flask, request, jsonify

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logging.getLogger("werkzeug").setLevel(logging.ERROR)
log = logging.getLogger("cart-api")
CACHE = os.environ["CACHE_URL"]
INVENTORY = os.environ["INVENTORY_URL"]
app = Flask(__name__)


def call(url, data=None):
    req = urllib.request.Request(url, data=data, method="POST" if data else "GET")
    with urllib.request.urlopen(req, timeout=5) as r:
        return json.load(r)


@app.get("/cart")
def cart():
    sku = request.args.get("sku", "1")
    try:
        try:
            item = call(f"{CACHE}/get?key={sku}")
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
            item = call(f"{INVENTORY}/item?sku={sku}")
            item["price"] = call(f"{INVENTORY}/price?sku={sku}")["price"]
            call(f"{CACHE}/set?key={sku}", json.dumps(item).encode())
    except Exception:
        log.error("request failed")
        return jsonify(error="internal error"), 500
    return jsonify(item=item)


app.run(host="0.0.0.0", port=8080, threaded=True)
