import logging, os, urllib.request, json
from decimal import Decimal, ROUND_HALF_EVEN
from flask import Flask, request, jsonify

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logging.getLogger("werkzeug").setLevel(logging.ERROR)
log = logging.getLogger("pricing")
FX = os.environ["FX_URL"]
ROUND_MODE = os.environ.get("ROUND_MODE", "half-even")
MINOR_DIGITS = {"USD": 2, "EUR": 2, "GBP": 2, "INR": 2, "JPY": 0, "KRW": 0}
app = Flask(__name__)


def round_amount(value, currency):
    digits = MINOR_DIGITS[currency]
    if ROUND_MODE == "minor-units":
        per_unit = 10 ** digits
        step = per_unit // (digits * 50)
        return Decimal(int(value * per_unit) // step * step) / per_unit
    return Decimal(value).quantize(Decimal(1).scaleb(-digits), rounding=ROUND_HALF_EVEN)


@app.get("/price")
def price():
    cur = request.args.get("currency", "USD")
    amount = Decimal(request.args.get("amount", "10"))
    try:
        with urllib.request.urlopen(f"{FX}/rate?currency={cur}", timeout=3) as r:
            rate = Decimal(str(json.load(r)["rate"]))
        total = round_amount(amount * rate, cur)
    except Exception:
        log.error("request failed")
        return jsonify(error="internal error"), 500
    return jsonify(total=str(total))


app.run(host="0.0.0.0", port=8080, threaded=True)
