import logging, random
from flask import Flask, request, jsonify

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logging.getLogger("werkzeug").setLevel(logging.ERROR)
app = Flask(__name__)


@app.get("/friends")
def friends():
    rnd = random.Random(request.args.get("id", "1"))
    return jsonify(ids=[rnd.randint(1, 10**6) for _ in range(rnd.randint(80, 220))])


@app.get("/user")
def user():
    uid = request.args.get("id", "1")
    return jsonify(id=uid, name=f"user{uid}")


app.run(host="0.0.0.0", port=8080, threaded=True)
