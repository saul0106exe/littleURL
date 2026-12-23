import sqlite3
from urllib.parse import urlparse

from flask import Flask, abort, jsonify, redirect, request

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