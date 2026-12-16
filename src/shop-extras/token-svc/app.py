import logging, os, time, hmac, hashlib
from flask import Flask, jsonify

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logging.getLogger("werkzeug").setLevel(logging.ERROR)
KEY = b"shop-extras-signing"
TOKEN_TTL_S = int(os.environ.get("TOKEN_TTL_S", "3600"))
app = Flask(__name__)


@app.get("/token")
def token():
    exp = str(int(time.time()) + TOKEN_TTL_S)
    sig = hmac.new(KEY, exp.encode(), hashlib.sha256).hexdigest()
    return jsonify(token=f"{exp}.{sig}")


app.run(host="0.0.0.0", port=8080, threaded=True)
