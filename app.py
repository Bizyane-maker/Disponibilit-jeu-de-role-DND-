import json
import os
import sqlite3
from contextlib import closing

from flask import Flask, jsonify, request

from optimizer import optimize

app = Flask(__name__, static_folder="static", static_url_path="")
DB_PATH = os.environ.get("DB_PATH", "jdr.db")


def db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("CREATE TABLE IF NOT EXISTS kv (k TEXT PRIMARY KEY, v TEXT NOT NULL)")
    return conn


@app.get("/")
def index():
    return app.send_static_file("index.html")


@app.get("/api/state")
def get_state():
    with closing(db()) as conn:
        row = conn.execute("SELECT v FROM kv WHERE k = 'state'").fetchone()
    return jsonify(json.loads(row[0]) if row else None)


@app.put("/api/state")
def put_state():
    state = request.get_json(force=True)
    if not isinstance(state, dict) or "players" not in state or "camps" not in state:
        return jsonify(error="état invalide"), 400
    with closing(db()) as conn, conn:
        conn.execute(
            "INSERT INTO kv (k, v) VALUES ('state', ?) "
            "ON CONFLICT(k) DO UPDATE SET v = excluded.v",
            (json.dumps(state),),
        )
    return jsonify(ok=True)


@app.post("/api/optimize")
def run_optimize():
    state = request.get_json(force=True)
    return jsonify(optimize(state))


if __name__ == "__main__":
    app.run(debug=True)
