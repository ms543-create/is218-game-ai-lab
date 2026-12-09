import itertools
import re
import sqlite3
from concurrent.futures import ThreadPoolExecutor

import pytest
from werkzeug.datastructures import MultiDict

from gym import create_app
from gym.rules import evaluate, MOVES


PASSWORD = "synthetic-passphrase"
ROUTE = ["right", "up", "right", "up", "wait"]


@pytest.fixture
def app(tmp_path):
    return create_app({"TESTING": True, "SECRET_KEY": "test-only-key", "DATABASE": str(tmp_path / "test.sqlite")})


def token(client, url):
    html = client.get(url).text
    return re.search(r'name="csrf_token" value="([^"]+)"', html).group(1)


def post(client, url, values, token_url=None):
    data = MultiDict(values)
    data["csrf_token"] = token(client, token_url or url)
    return client.post(url, data=data)


def register(client, name="alice"):
    response = post(client, "/register", {"username": name, "display_name": name, "password": PASSWORD})
    assert response.status_code == 302


def login(client, name="alice", password=PASSWORD):
    return post(client, "/login", {"username": name, "password": password})


def player(app, name="alice"):
    client = app.test_client()
    register(client, name)
    assert login(client, name).status_code == 302
    return client


def start(client):
    return post(client, "/rounds", {}, "/dashboard").location


def finish(client, url, beat="5"):
    return post(client, url, [("step", move) for move in ROUTE] + [("pass_beat", beat)])


def test_sign_in_wrong_password(app):
    client = app.test_client()
    register(client)
    response = login(client, password="incorrect-password")
    assert response.status_code == 401
    assert "incorrect" in response.text
    assert client.get("/dashboard").status_code == 302


def test_saved_play_survives_logout_and_new_app(app):
    client = player(app)
    assert "Your first saved play" in client.get("/dashboard").text
    url = start(client)
    assert finish(client, url).status_code == 302
    assert "Ghost assist!" in client.get(url).text
    assert post(client, "/logout", {}, "/dashboard").status_code == 302
    restarted = create_app(dict(app.config)).test_client()
    assert login(restarted).status_code == 302
    assert url in restarted.get("/dashboard").text
    assert "Ghost assist!" in restarted.get(url).text


def test_second_user_cannot_read_or_submit_another_round(app):
    alice = player(app)
    url = start(alice)
    finish(alice, url)
    bob = player(app, "bob")
    assert bob.get(url).status_code == 404
    data = MultiDict([("step", move) for move in ROUTE] + [("pass_beat", "5")])
    data["csrf_token"] = token(bob, "/dashboard")
    assert bob.post(url, data=data).status_code == 404
    assert url not in bob.get("/dashboard").text
    post(bob, "/account", {"action": "name", "display_name": "Bob updated", "user_id": "1"})
    assert "alice" in alice.get("/account").text


def test_expired_session_rejects_read_and_write(app):
    client = player(app)
    csrf = token(client, "/dashboard")
    with sqlite3.connect(app.config["DATABASE"]) as db:
        db.execute("UPDATE sessions SET expires=0")
    assert client.get("/dashboard").status_code == 302
    assert client.post("/rounds", data={"csrf_token": csrf}).status_code == 302
    with sqlite3.connect(app.config["DATABASE"]) as db:
        assert db.execute("SELECT count(*) FROM rounds").fetchone()[0] == 0


def test_duplicate_finish_keeps_original_result(app):
    client = player(app)
    url = start(client)
    finish(client, url)
    finish(client, url, beat="2")
    with sqlite3.connect(app.config["DATABASE"]) as db:
        assert db.execute("SELECT score,pass_beat FROM results").fetchall() == [(2, 5)]


def test_concurrent_finish_saves_one_result(app):
    client = player(app)
    url = start(client)
    other = app.test_client()
    login(other)
    tokens = [token(c, url) for c in (client, other)]
    def save(pair):
        c, csrf = pair
        data = MultiDict([("step", move) for move in ROUTE] + [("pass_beat", "5"), ("csrf_token", csrf)])
        return c.post(url, data=data).status_code
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert list(pool.map(save, zip((client, other), tokens))) == [302, 302]
    with sqlite3.connect(app.config["DATABASE"]) as db:
        assert db.execute("SELECT count(*) FROM results").fetchone()[0] == 1


def test_name_password_and_session_revocation(app):
    client = player(app)
    other = app.test_client()
    login(other)
    url = start(client)
    finish(client, url)
    post(client, "/account", {"action": "name", "display_name": "Court Captain"})
    assert "Court Captain" in client.get("/dashboard").text
    wrong = post(client, "/account", {"action": "password", "current_password": "wrong", "new_password": "replacement-password"})
    assert wrong.status_code == 400
    response = post(client, "/account", {"action": "password", "current_password": PASSWORD, "new_password": "replacement-password"})
    assert response.location.endswith("/login")
    assert other.get("/dashboard").status_code == 302
    assert client.get("/dashboard").status_code == 302
    assert login(client).status_code == 401
    assert login(client, password="replacement-password").status_code == 302
    assert url in client.get("/dashboard").text
    assert "Court Captain" in client.get("/dashboard").text


def test_logout_revokes_copied_cookie(app):
    client = player(app)
    copied = app.test_client()
    copied.set_cookie("session", client.get_cookie("session").value)
    post(client, "/logout", {}, "/dashboard")
    assert copied.get("/dashboard").status_code == 302


def test_csrf_required_and_bad_input_creates_no_result(app):
    client = player(app)
    assert client.post("/rounds").status_code == 400
    url = start(client)
    assert post(client, url, {"step": "teleport", "pass_beat": "5"}).status_code == 400
    assert post(client, url, [("step", "left")] * 5 + [("pass_beat", "5")]).status_code == 400
    with sqlite3.connect(app.config["DATABASE"]) as db:
        assert db.execute("SELECT count(*) FROM results").fetchone()[0] == 0


@pytest.mark.parametrize("index,move", [(0, "left"), (1, "down")])
def test_out_of_bounds_route_can_be_corrected_without_reentering_other_moves(app, index, move):
    client = player(app)
    url = start(client)
    route = ROUTE.copy()
    route[index] = move
    response = post(client, url, [("step", move) for move in route] + [("pass_beat", "5")])

    assert response.status_code == 400
    assert f"Beat {index + 1}: Moving {move} takes your ghost off the court." in response.text
    selected_moves = re.findall(r'<option value="(\w+)" selected>', response.text)
    assert selected_moves == route
    assert '<option selected>5</option>' in response.text
    assert finish(client, url).status_code == 302
    assert "Ghost assist!" in client.get(url).text


@pytest.mark.parametrize("beat,score", [(1, 0), (2, 0), (3, 0), (4, 0), (5, 2)])
def test_timing_changes_outcome(beat, score):
    assert evaluate(ROUTE, beat)["score"] == score


def test_exhaustive_routes_have_solutions_and_replay_consistently():
    legal = wins = 0
    for path in itertools.product(MOVES, repeat=5):
        for beat in range(1, 6):
            try:
                outcome = evaluate(path, beat)
            except ValueError:
                continue
            legal += 1
            wins += outcome["score"] == 2
            assert outcome == evaluate(path, beat)
    assert legal > 0 and wins > 0
