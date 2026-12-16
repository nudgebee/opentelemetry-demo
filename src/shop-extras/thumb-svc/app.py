import logging
from flask import Flask, request, jsonify

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logging.getLogger("werkzeug").setLevel(logging.ERROR)
app = Flask(__name__)
BYTES_PER_PIXEL = 4


def decode(w, h):
    return bytearray(w * h * BYTES_PER_PIXEL)


def scale(frame, w, h, tw, th):
    out = bytearray(frame)
    return out[: tw * th * BYTES_PER_PIXEL]


@app.get("/thumb")
def thumb():
    w = int(request.args.get("w", "640"))
    h = int(request.args.get("h", "480"))
    frame = decode(w, h)
    small = scale(frame, w, h, 128, 128)
    return jsonify(w=128, h=128, bytes=len(small))


app.run(host="0.0.0.0", port=8080, threaded=True)
