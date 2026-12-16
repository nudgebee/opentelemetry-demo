import logging, os
from flask import Flask, jsonify
from psycopg_pool import ConnectionPool

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logging.getLogger("werkzeug").setLevel(logging.ERROR)
logging.getLogger("psycopg.pool").setLevel(logging.CRITICAL)
log = logging.getLogger("orders-api")
POOL_SIZE = 6
pool = ConnectionPool(os.environ["DATABASE_URL"], min_size=POOL_SIZE, max_size=POOL_SIZE, timeout=2, open=True)
ballast = bytearray(int(os.environ.get("WARM_CACHE_MB", "0")) * 1024 * 1024)
app = Flask(__name__)


@app.get("/orders")
def orders():
    try:
        with pool.connection() as conn:
            n = conn.execute("select count(*) from pg_stat_activity").fetchone()[0]
    except Exception:
        log.error("db error")
        return jsonify(error="internal error"), 500
    return jsonify(open_orders=n)


app.run(host="0.0.0.0", port=8080, threaded=True)
