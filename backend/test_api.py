import os, tempfile
os.environ["URBANHEAT_DB"] = os.path.join(tempfile.mkdtemp(), "t.db")
from fastapi.testclient import TestClient
from main import app

def test_accounts_protect_data():
    c = TestClient(app)
    a = {"email": "a@b.co", "password": "password123"}
    assert c.get("/api/real").status_code == 401
    assert c.post("/api/signup", json=a).status_code == 200
    assert c.post("/api/simulate", json={"lst": 37, "trees": 5000}).json()["scenario_lst"] < 37
    c.post("/api/logout")
    assert c.get("/api/real").status_code == 401
    assert c.post("/api/login", json={**a, "password": "wrongpass1"}).status_code == 401
    assert c.post("/api/login", json=a).status_code == 200
    assert c.post("/api/contact", json={"email": "a@b.co", "message": "hello there"}).status_code == 200

def test_exact_simulation_and_login_limit():
    c = TestClient(app)
    a = {"email": "x@y.co", "password": "password123"}
    c.post("/api/signup", json=a)
    r = c.post("/api/simulate", json={"lst": 37, "trees": 5000}).json()
    assert (r["new_cover_points"], r["scenario_lst"]) == (10.2, 36.4)
    bad = {**a, "password": "wrongpass1"}
    assert [c.post("/api/login", json=bad).status_code for _ in range(6)] == [401] * 5 + [429]

def test_combine_years_and_night():
    from analysis import combine
    cell = lambda t, h: {"lat": 13.0, "lon": 80.2, "lst": t, "hotspot": h}
    c = combine({2026: [cell(34, True)], 2025: [cell(33, False)]}, [cell(25, False)])[0]
    assert c["history"] == {"2025": 33, "2026": 34} and c["hot_years"] == 1 and c["night"] == 25
