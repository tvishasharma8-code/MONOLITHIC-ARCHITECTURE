from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from database import get_db
from checkout import checkout_logic

app = FastAPI()

# 🔴 CHANGE THIS TO YOUR SRN
SRN = "PES1UG23AM110"

templates = Jinja2Templates(directory="templates")


# -------------------------
# ROOT
# -------------------------
@app.get("/")
def root():
    return RedirectResponse("/register", status_code=302)


# -------------------------
# DATABASE SETUP
# -------------------------
@app.on_event("startup")
def startup():
    db = get_db()
    db.execute("CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY, password TEXT)")
    db.execute("CREATE TABLE IF NOT EXISTS events (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, fee INTEGER)")
    db.execute("CREATE TABLE IF NOT EXISTS registrations (username TEXT, event_id INTEGER)")
    db.commit()


# -------------------------
# REGISTER
# -------------------------
@app.get("/register", response_class=HTMLResponse)
def register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})


@app.post("/register")
def register(username: str = Form(...), password: str = Form(...)):
    db = get_db()
    try:
        db.execute("INSERT INTO users VALUES (?, ?)", (username, password))
        db.commit()
    except:
        return HTMLResponse("Username already exists.")
    return RedirectResponse("/login", status_code=302)


# -------------------------
# LOGIN
# -------------------------
@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})


@app.post("/login")
def login(request: Request, username: str = Form(...), password: str = Form(...)):
    db = get_db()
    user = db.execute(
        "SELECT * FROM users WHERE username=? AND password=?",
        (username, password)
    ).fetchone()

    if not user:
        return templates.TemplateResponse(
            "login.html",
            {"request": request, "error": "Invalid credentials"}
        )

    return RedirectResponse(f"/events?user={username}", status_code=302)


# -------------------------
# EVENTS
# -------------------------
@app.get("/events", response_class=HTMLResponse)
def events(request: Request, user: str):
    db = get_db()
    rows = db.execute("SELECT * FROM events").fetchall()

    return templates.TemplateResponse(
        "events.html",
        {"request": request, "events": rows, "user": user}
    )


# -------------------------
# REGISTER EVENT
# -------------------------
@app.get("/register_event/{event_id}")
def register_event(event_id: int, user: str):

    # ❌ Intentional crash test
    if event_id == 404:
        1 / 0

    db = get_db()
    db.execute("INSERT INTO registrations VALUES (?, ?)", (user, event_id))
    db.commit()

    return RedirectResponse(f"/my-events?user={user}", status_code=302)


# -------------------------
# MY EVENTS
# -------------------------
@app.get("/my-events", response_class=HTMLResponse)
def my_events(request: Request, user: str):
    db = get_db()
    rows = db.execute("""
        SELECT events.name, events.fee
        FROM events
        JOIN registrations ON events.id = registrations.event_id
        WHERE registrations.username=?
    """, (user,)).fetchall()

    return templates.TemplateResponse(
        "my_events.html",
        {"request": request, "events": rows, "user": user}
    )


# -------------------------
# CHECKOUT
# -------------------------
@app.get("/checkout", response_class=HTMLResponse)
def checkout(request: Request):

    # ❌ INTENTIONAL BUG (FOR SS2)
    # Uncomment this line to cause crash
    # 1 / 0

    total = checkout_logic()

    return templates.TemplateResponse(
        "checkout.html",
        {"request": request, "total": total, "user": ""}
    )


# -------------------------
# GLOBAL ERROR HANDLER
# (COMMENT THIS OUT FOR SS2)
# -------------------------
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return templates.TemplateResponse(
        "error.html",
        {
            "request": request,
            "status_code": 500,
            "detail": str(exc),
            "user": request.query_params.get("user", "")
        },
        status_code=500
    )
