import logging, os, urllib.request, json, zlib
from flask import Flask, request, jsonify

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logging.getLogger("werkzeug").setLevel(logging.ERROR)
log = logging.getLogger("notify-api")
TEMPLATES = os.environ["TEMPLATE_URL"]
LOCALES = ["en_US", "es_ES", "fr_FR", None, None]
app = Flask(__name__)


def default_locale():
    return open("/etc/app/config/DEFAULT_LOCALE").read().strip()


def user_locale(uid):
    return LOCALES[zlib.crc32(uid.encode()) % len(LOCALES)]


@app.post("/send")
def send():
    uid = request.args.get("user", "1")
    locale = request.args.get("locale") or user_locale(uid) or default_locale()
    try:
        with urllib.request.urlopen(f"{TEMPLATES}/render?name=order_shipped&locale={locale}", timeout=3) as r:
            body = json.load(r)
    except Exception:
        log.error("upstream request failed")
        return jsonify(error="notification failed"), 502
    return jsonify(sent=True, chars=len(body["text"]))


app.run(host="0.0.0.0", port=8080, threaded=True)
