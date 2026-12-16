import logging, os, urllib.request, json
from flask import Flask, request, jsonify

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logging.getLogger("werkzeug").setLevel(logging.ERROR)
log = logging.getLogger("storefront-gw")
PRICING = os.environ["PRICING_URL"]
app = Flask(__name__)


@app.get("/checkout")
def checkout():
    cur = request.args.get("currency", "USD")
    amount = request.args.get("amount", "10")
    try:
        with urllib.request.urlopen(f"{PRICING}/price?currency={cur}&amount={amount}", timeout=5) as r:
            body = json.load(r)
    except Exception:
        log.error("upstream request failed")
        return jsonify(error="checkout unavailable"), 502
    return jsonify(total=body["total"], currency=cur)


app.run(host="0.0.0.0", port=8080, threaded=True)
