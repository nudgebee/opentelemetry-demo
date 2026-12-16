import logging, os, time
from flask import Flask, request, jsonify

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logging.getLogger("werkzeug").setLevel(logging.ERROR)
RATES = {"USD": 1.0, "EUR": 0.92, "GBP": 0.79, "INR": 83.1, "JPY": 151.2, "KRW": 1342.0}
LOOKUP_DELAY_MS = int(os.environ.get("LOOKUP_DELAY_MS", "0"))
app = Flask(__name__)


@app.get("/rate")
def rate():
    time.sleep(LOOKUP_DELAY_MS / 1000)
    return jsonify(rate=RATES.get(request.args.get("currency", "USD"), 1.0))


app.run(host="0.0.0.0", port=8080, threaded=True)
