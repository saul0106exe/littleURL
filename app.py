import sqlite3
import time

from urllib.parse import urlparse

from flask import Flask, abort, jsonify, redirect, request, render_template

from sh_codes import make_code
from db import connect, init_db

app = Flask(__name__)
init_db()

def is_valid_url(url):
    if not isinstance(url, str):
        return False
    try:
        parts = urlparse(url)
    except ValueError:
        return False
    return parts.scheme in ("http", "https") and bool(parts.netloc)

@app.get("/")
def home():
    return render_template("index.html")

@app.post("/shorten")
def shorten():
    data = request.get_json(silent=True)
    long_url = data.get("url") if isinstance(data, dict) else None

    if not is_valid_url(long_url):
        return jsonify(error="Invalid URL: Please send valid http(s) URL"), 400

    days = data.get("days")
    expires_at = None
    if days is not None:
        if type(days) is not int or not 1 <= days <= 365:
            return jsonify(error="days must be a whole number from 1 to 365"), 400
        expires_at = int(time.time()) + days * 24 * 60 * 60

    conn = connect()
    try:
        while True:
            code = make_code()

            try:
                conn.execute(
                    "INSERT INTO urls (short_code, long_url, expires_at) VALUES (?, ?, ?)",
                    (code,long_url,expires_at),
                )
                conn.commit()
                break

            except sqlite3.IntegrityError:
                continue

    finally:
        conn.close()

    return jsonify(short_url=request.host_url + code), 201

@app.get("/<code>")
def follow(code):
    conn = connect()
    try:
        row = conn.execute(
            "SELECT long_url, expires_at FROM urls WHERE short_code = ?", (code,)
        ).fetchone()
        if row is None:
            abort(404)
        if row["expires_at"] is not None and row["expires_at"] <= time.time():
            abort(410)
        conn.execute(
            "UPDATE urls SET clicks = clicks + 1 WHERE short_code = ?", (code,)
        )
        conn.commit()
    finally:
        conn.close()
    return redirect(row["long_url"], code=302)

@app.get("/stats/<code>")
def stats(code):
    conn = connect()
    try:
        row = conn.execute(
            "SELECT short_code, long_url, clicks FROM urls WHERE short_code = ?",
            (code,),
        ).fetchone()
    finally:
        conn.close()
    if row is None:
        abort(404)
    return jsonify(dict(row))