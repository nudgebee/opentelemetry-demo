import logging, time, hmac, hashlib
from flask import Flask, request, jsonify

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logging.getLogger("werkzeug").setLevel(logging.ERROR)
KEY = b"shop-extras-signing"
app = Flask(__name__)


def valid(auth):
    try:
        exp, sig = auth.removeprefix("Bearer ").split(".")
    except ValueError:
        return False
    good = hmac.compare_digest(sig, hmac.new(KEY, exp.encode(), hashlib.sha256).hexdigest())
    return good and int(exp) > time.time()


@app.get("/balance")
def balance():
    if not valid(request.headers.get("Authorization", "")):
        return jsonify(error="unauthorized"), 401
    return jsonify(balance=1024.5)


app.run(host="0.0.0.0", port=8080, threaded=True)
