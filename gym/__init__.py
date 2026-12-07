import json
import re
import secrets
import sqlite3
import time
from pathlib import Path

from flask import Flask, abort, g, redirect, render_template, request, session, url_for
from flask_login import LoginManager, UserMixin, current_user, login_required, login_user, logout_user
from flask_wtf.csrf import CSRFProtect
from werkzeug.security import check_password_hash, generate_password_hash

from .rules import evaluate


def database():
    if "db" not in g:
        g.db = sqlite3.connect(g.app_database, timeout=15)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys=ON")
    return g.db


class User(UserMixin):
    def __init__(self, row, token):
        self.id = token
        self.account_id = row["id"]
        self.display_name = row["display_name"]


def create_app(config=None):
    app = Flask(__name__, instance_relative_config=True)
    Path(app.instance_path).mkdir(exist_ok=True)
    app.config.from_mapping(
        DATABASE=str(Path(app.instance_path) / "gym.sqlite"),
        SESSION_SECONDS=1800,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        MAX_CONTENT_LENGTH=16384,
    )
    app.config.update(config or {})
    if not app.config.get("SECRET_KEY"):
        key_file = Path(app.instance_path) / "secret.key"
        try:
            with key_file.open("x") as key:
                key.write(secrets.token_hex(32))
        except FileExistsError:
            pass
        app.config["SECRET_KEY"] = key_file.read_text()

    @app.before_request
    def set_database():
        g.app_database = app.config["DATABASE"]

    @app.teardown_appcontext
    def close_database(error=None):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    with sqlite3.connect(app.config["DATABASE"]) as db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                username TEXT NOT NULL UNIQUE,
                display_name TEXT NOT NULL,
                password_hash TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS sessions (
                token TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id),
                expires REAL NOT NULL
            );
            CREATE TABLE IF NOT EXISTS rounds (
                id TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id),
                created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS results (
                round_id TEXT PRIMARY KEY REFERENCES rounds(id),
                path TEXT NOT NULL,
                pass_beat INTEGER NOT NULL,
                score INTEGER NOT NULL,
                explanation TEXT NOT NULL,
                created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
        """)
    CSRFProtect(app)
    manager = LoginManager(app)
    manager.login_view = "login"

    @manager.user_loader
    def load_user(token):
        row = database().execute(
            "SELECT u.* FROM users u JOIN sessions s ON s.user_id=u.id "
            "WHERE s.token=? AND s.expires>?", (token, time.time())
        ).fetchone()
        return User(row, token) if row else None

    def page(template, error=None, status=200, **context):
        return render_template(template, error=error, **context), status

    @app.get("/")
    def index():
        return redirect(url_for("dashboard" if current_user.is_authenticated else "login"))

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if request.method == "POST":
            username = request.form.get("username", "").strip().lower()
            name = request.form.get("display_name", "").strip()
            password = request.form.get("password", "")
            if not re.fullmatch(r"[a-z0-9_]{3,30}", username) or not 1 <= len(name) <= 40 or not 12 <= len(password) <= 128:
                return page("auth.html", mode="register", error="Use a 3–30 character username (letters, numbers, underscores), a name up to 40 characters, and a password of 12–128 characters.", status=400)
            try:
                with database() as db:
                    db.execute("INSERT INTO users(username, display_name, password_hash) VALUES(?,?,?)",
                               (username, name, generate_password_hash(password)))
            except sqlite3.IntegrityError:
                return page("auth.html", mode="register", error="That username is taken.", status=400)
            return redirect(url_for("login"))
        return page("auth.html", mode="register")

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            row = database().execute("SELECT * FROM users WHERE username=?",
                                     (request.form.get("username", "").strip().lower(),)).fetchone()
            password = request.form.get("password", "")
            if len(password) > 128 or row is None or not check_password_hash(row["password_hash"], password):
                return page("auth.html", mode="login", error="Username or password is incorrect.", status=401)
            with database() as db:
                db.execute("DELETE FROM sessions WHERE token=?", (session.get("_user_id", ""),))
                token = secrets.token_urlsafe(32)
                db.execute("INSERT INTO sessions VALUES(?,?,?)",
                           (token, row["id"], time.time() + app.config["SESSION_SECONDS"]))
            session.clear()
            login_user(User(row, token))
            return redirect(url_for("dashboard"))
        return page("auth.html", mode="login")

    @app.post("/logout")
    @login_required
    def logout():
        with database() as db:
            db.execute("DELETE FROM sessions WHERE token=?", (current_user.id,))
        logout_user()
        session.clear()
        return redirect(url_for("login"))

    @app.get("/dashboard")
    @login_required
    def dashboard():
        rows = database().execute(
            "SELECT r.* FROM results r JOIN rounds p ON p.id=r.round_id "
            "WHERE p.user_id=? ORDER BY r.created DESC, r.rowid DESC",
            (current_user.account_id,)
        ).fetchall()
        return page("dashboard.html", results=rows)

    @app.post("/rounds")
    @login_required
    def new_round():
        round_id = secrets.token_urlsafe(18)
        with database() as db:
            db.execute("INSERT INTO rounds(id,user_id) VALUES(?,?)", (round_id, current_user.account_id))
        return redirect(url_for("play", round_id=round_id))

    @app.route("/rounds/<round_id>", methods=["GET", "POST"])
    @login_required
    def play(round_id):
        owned = database().execute("SELECT id FROM rounds WHERE id=? AND user_id=?",
                                   (round_id, current_user.account_id)).fetchone()
        if owned is None:
            abort(404)
        result = database().execute("SELECT * FROM results WHERE round_id=?", (round_id,)).fetchone()
        if request.method == "POST" and result is None:
            path = request.form.getlist("step")
            beat = None
            try:
                beat = int(request.form.get("pass_beat", ""))
                outcome = evaluate(path, beat)
            except ValueError as error:
                return page("play.html", round_id=round_id, result=None, replay=None,
                            draft_path=path, draft_beat=beat, error=str(error), status=400)
            with database() as db:
                db.execute("INSERT INTO results(round_id,path,pass_beat,score,explanation) "
                           "VALUES(?,?,?,?,?) ON CONFLICT(round_id) DO NOTHING",
                           (round_id, json.dumps(path), beat, outcome["score"], outcome["explanation"]))
        if request.method == "POST":
            return redirect(url_for("play", round_id=round_id))
        replay = None
        if result:
            replay = evaluate(json.loads(result["path"]), result["pass_beat"])
        return page("play.html", round_id=round_id, result=result, replay=replay)

    @app.route("/account", methods=["GET", "POST"])
    @login_required
    def account():
        if request.method == "POST":
            account_id = current_user.account_id
            if request.form.get("action") == "name":
                name = request.form.get("display_name", "").strip()
                if not 1 <= len(name) <= 40:
                    return page("account.html", error="Use a name between 1 and 40 characters.", status=400)
                with database() as db:
                    db.execute("UPDATE users SET display_name=? WHERE id=?", (name, account_id))
                return redirect(url_for("account"))
            if request.form.get("action") != "password":
                abort(400)
            old = request.form.get("current_password", "")
            new = request.form.get("new_password", "")
            with database() as db:
                db.execute("BEGIN IMMEDIATE")
                row = db.execute("SELECT password_hash FROM users WHERE id=?", (account_id,)).fetchone()
                if len(old) > 128 or not check_password_hash(row["password_hash"], old):
                    return page("account.html", error="Current password is incorrect.", status=400)
                if not 12 <= len(new) <= 128:
                    return page("account.html", error="Use a new password of 12–128 characters.", status=400)
                db.execute("UPDATE users SET password_hash=? WHERE id=?", (generate_password_hash(new), account_id))
                db.execute("DELETE FROM sessions WHERE user_id=?", (account_id,))
            logout_user()
            session.clear()
            return redirect(url_for("login"))
        return page("account.html")

    return app
