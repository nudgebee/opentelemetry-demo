import logging, random, threading, time
from flask import Flask, request, jsonify

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logging.getLogger("werkzeug").setLevel(logging.ERROR)
log = logging.getLogger("template-svc")
TEMPLATES = {
    "order_shipped": {
        "en": "Your order has shipped.",
        "en_US": "Your order has shipped!",
        "es": "Tu pedido ha sido enviado.",
        "fr": "Votre commande a été expédiée.",
        "pt_PT": "A sua encomenda foi enviada.",
        "de": "Ihre Bestellung wurde versandt.",
    }
}
app = Flask(__name__)


def resolve(name, locale):
    t = TEMPLATES[name]
    if locale in t:
        return t[locale]
    return t[locale.split("_")[0]]


def refresh_cache():
    while True:
        time.sleep(45)
        log.warning("template cache refresh slow: took %.1fs", random.uniform(1.2, 2.5))


@app.get("/render")
def render():
    try:
        text = resolve(request.args["name"], request.args.get("locale", "en"))
    except Exception:
        log.error("render failed")
        return jsonify(error="internal error"), 500
    return jsonify(text=text)


threading.Thread(target=refresh_cache, daemon=True).start()
app.run(host="0.0.0.0", port=8080, threaded=True)
