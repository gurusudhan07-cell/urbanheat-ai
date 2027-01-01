import hashlib, hmac, json, os, pathlib, secrets, sqlite3, time
from fastapi import Cookie, Depends, FastAPI, HTTPException, Query, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

ROOT = pathlib.Path(__file__).parent.parent
DB = os.getenv("URBANHEAT_DB", str(ROOT / "data" / "app.db"))
app = FastAPI(title="UrbanHeat AI")
EMAIL = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

def q(sql, args=()):
    con = sqlite3.connect(DB)
    with con:
        rows = con.execute(sql, args).fetchall()
    con.close()
    return rows

q("CREATE TABLE IF NOT EXISTS users(email TEXT PRIMARY KEY, salt BLOB, hash BLOB)")
q("CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY, email TEXT, expires REAL)")
q("CREATE TABLE IF NOT EXISTS messages(email TEXT, message TEXT, created REAL)")

class Account(BaseModel):
    email: str = Field(pattern=EMAIL, max_length=200)
    password: str = Field(min_length=8, max_length=200)

class Message(BaseModel):
    email: str = Field(pattern=EMAIL, max_length=200)
    message: str = Field(min_length=5, max_length=2000)

class Plan(BaseModel):
    lst: float = Field(ge=0, le=80)
    trees: int = Field(ge=0, le=100000)
    crown_m2: float = Field(25, ge=1, le=100)
    survival: float = Field(0.7, ge=0, le=1)
    cooling_per_10: float = Field(0.6, ge=0, le=2)

def digest(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 600_000)

fails: dict[str, list[float]] = {}

def start_session(response, email):
    token = secrets.token_urlsafe(32)
    q("INSERT INTO sessions VALUES(?,?,?)", (token, email, time.time() + 86400))
    response.set_cookie("session", token, httponly=True, samesite="lax", secure=os.getenv("HTTPS") == "1", max_age=86400)
    return {"email": email}

def user(session: str | None = Cookie(None)):
    row = q("SELECT email FROM sessions WHERE token=? AND expires>?", (session, time.time()))
    if not row:
        raise HTTPException(401, "Please log in")
    return row[0][0]

@app.post("/api/signup")
def signup(a: Account, response: Response):
    salt = secrets.token_bytes(16)
    try:
        q("INSERT INTO users VALUES(?,?,?)", (a.email.lower(), salt, digest(a.password, salt)))
    except sqlite3.IntegrityError:
        raise HTTPException(409, "That email already has an account")
    return start_session(response, a.email.lower())

@app.post("/api/login")
def login(a: Account, response: Response):
    email = a.email.lower()
    recent = [t for t in fails.get(email, []) if t > time.time() - 300]
    if len(recent) >= 5:
        raise HTTPException(429, "Too many attempts. Try again in 5 minutes")
    row = q("SELECT salt, hash FROM users WHERE email=?", (email,))
    if not row or not hmac.compare_digest(digest(a.password, row[0][0]), row[0][1]):
        fails[email] = recent + [time.time()]
        raise HTTPException(401, "Wrong email or password")
    fails.pop(email, None)
    return start_session(response, a.email.lower())

@app.post("/api/logout")
def logout(response: Response, session: str | None = Cookie(None)):
    q("DELETE FROM sessions WHERE token=?", (session,))
    response.delete_cookie("session")
    return {"ok": True}

@app.post("/api/contact")
def contact(m: Message):
    q("INSERT INTO messages VALUES(?,?,?)", (m.email, m.message, time.time()))
    return {"ok": True}

def load(_: str = Depends(user)):
    f = ROOT / "data" / "real.json"
    if not f.exists():
        raise HTTPException(404, "Run fetch_real_data.py first")
    return json.loads(f.read_text())

@app.get("/api/real")
def real(d: dict = Depends(load)):
    return d

@app.get("/api/hotspots")
def hotspots(limit: int = Query(20, ge=1, le=500), d: dict = Depends(load)):
    return [c for c in d["cells"] if c["hotspot"]][:limit]

@app.post("/api/simulate")
def simulate(p: Plan, _: str = Depends(user)):
    cover = min(100, p.trees * p.crown_m2 * p.survival / 926.6**2 * 100)
    return {"new_cover_points": round(cover, 1),
            "scenario_lst": round(p.lst - cover / 10 * p.cooling_per_10, 1),
            "note": "Illustrative estimate, not a prediction"}

app.mount("/", StaticFiles(directory=ROOT / "frontend", html=True))
