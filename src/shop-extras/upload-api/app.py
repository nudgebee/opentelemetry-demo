import logging, os, urllib.request, json
from flask import Flask, request, jsonify

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logging.getLogger("werkzeug").setLevel(logging.ERROR)
log = logging.getLogger("upload-api")
THUMB = os.environ["THUMB_URL"]
app = Flask(__name__)


@app.post("/upload")
def upload():
    if "X-Client-Version" in request.headers:
        log.warning("header X-Client-Version is deprecated, use User-Agent")
    w = int(request.args.get("w", "640"))
    h = int(request.args.get("h", "480"))
    try:
        with urllib.request.urlopen(f"{THUMB}/thumb?w={w}&h={h}", timeout=10) as r:
            thumb = json.load(r)
    except Exception:
        log.error("upstream request failed")
        return jsonify(error="upload failed"), 502
    return jsonify(stored=True, thumb=thumb)


app.run(host="0.0.0.0", port=8080, threaded=True)
