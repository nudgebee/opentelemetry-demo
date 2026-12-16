import logging, time
from flask import Flask, request, jsonify

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logging.getLogger("werkzeug").setLevel(logging.ERROR)
app = Flask(__name__)


@app.get("/item")
def item():
    time.sleep(0.2)
    sku = request.args.get("sku", "1")
    return jsonify(sku=sku, stock=int(sku) % 17)


@app.get("/price")
def price():
    time.sleep(0.2)
    sku = request.args.get("sku", "1")
    return jsonify(sku=sku, price=round(int(sku) * 1.37 % 90 + 5, 2))


app.run(host="0.0.0.0", port=8080, threaded=True)
