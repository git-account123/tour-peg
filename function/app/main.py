import secrets
from datetime import date, time

from . import auth
from .db import connect

PUBLIC = "id,title,date,time,meeting_point,price,capacity"
SOLD = "(SELECT COALESCE(SUM(qty),0) FROM tickets WHERE tour_id=tours.id)"

def login(db, p):
    return auth.login(p["name"], p["pin"])

def list_tours(db, p):
    rows = db.execute(f"SELECT {PUBLIC}, capacity-{SOLD} AS seats_left FROM tours "
                      "WHERE date>=? ORDER BY date,time", (date.today().isoformat(),))
    return [dict(r) for r in rows]

def create_tour(db, p):
    auth.require(p.get("token"), "manager")
    day = date.fromisoformat(p["date"]).isoformat()
    start = time.fromisoformat(p["time"]).strftime("%H:%M")
    price, capacity = int(p["price"]), int(p["capacity"])
    if price < 0 or capacity < 1:
        raise ValueError("Check price and capacity")
    for role in ("guide", "driver"):
        if auth.users().get(p[role], ("",))[0] != role:
            raise ValueError(f"Unknown {role}: {p[role]}")
        if db.execute(f"SELECT 1 FROM tours WHERE date=? AND {role}=?", (day, p[role])).fetchone():
            raise ValueError(f"{p[role]} is already booked on {day}")
    cur = db.execute("INSERT INTO tours(title,date,time,meeting_point,price,capacity,guide,driver) "
                     "VALUES(?,?,?,?,?,?,?,?)", (p["title"], day, start, p["meeting_point"],
                     price, capacity, p["guide"], p["driver"]))
    return {"tour_id": cur.lastrowid}

def buy_ticket(db, p):
    qty = int(p["qty"])
    if qty < 1 or not p["name"].strip() or not p["phone"].strip():
        raise ValueError("Name, phone and a positive quantity are required")
    tour = db.execute(f"SELECT price, capacity-{SOLD} AS left FROM tours WHERE id=? AND date>=?",
                      (int(p["tour_id"]), date.today().isoformat())).fetchone()
    if not tour or tour["left"] < qty:
        raise ValueError("Tour unavailable or not enough seats")
    code = secrets.token_hex(4).upper()
    db.execute("INSERT INTO tickets(code,tour_id,name,phone,qty) VALUES(?,?,?,?,?)",
               (code, int(p["tour_id"]), p["name"], p["phone"], qty))
    return {"code": code, "total": qty * tour["price"], "status": "reserved"}

def confirm_payment(db, p):
    auth.require(p.get("token"), "manager")
    cur = db.execute("UPDATE tickets SET status='paid' WHERE code=?", (p["code"],))
    if not cur.rowcount:
        raise ValueError("Ticket not found")
    return {"status": "paid"}

def schedule(db, p):
    name, role = auth.require(p.get("token"), "manager", "guide", "driver")
    where, args = ("1=1", ()) if role == "manager" else (f"{role}=?", (name,))
    tours = [dict(r) for r in db.execute(
        f"SELECT *, {SOLD} AS passengers FROM tours WHERE {where} ORDER BY date,time", args)]
    if role != "driver":  # drivers get headcount only, no visitor details
        for t in tours:
            t["guests"] = [dict(r) for r in db.execute(
                "SELECT code,name,phone,qty,status FROM tickets WHERE tour_id=?", (t["id"],))]
    return tours

def add_note(db, p):
    name, role = auth.require(p.get("token"), "manager", "guide")
    cur = db.execute("UPDATE tours SET notes=? WHERE id=? AND (guide=? OR ?='manager')",
                     (p["note"], int(p["tour_id"]), name, role))
    if not cur.rowcount:
        raise ValueError("That tour is not assigned to you")
    return {"saved": True}

ACTIONS = {f.__name__: f for f in (login, list_tours, create_tour, buy_ticket,
                                   confirm_payment, schedule, add_note)}

def main(context, payload):
    action = ACTIONS.get(payload.get("action"))
    if not action:
        return {"ok": False, "error": "Unknown action"}
    db = connect()
    try:
        db.execute("BEGIN IMMEDIATE")  # one writer at a time, so no overselling
        data = action(db, payload)
        db.execute("COMMIT")
        return {"ok": True, "data": data}
    except KeyError as e:
        return {"ok": False, "error": f"Missing field: {e.args[0]}"}
    except (ValueError, TypeError) as e:
        return {"ok": False, "error": str(e)}
    finally:
        db.close()  # an uncommitted transaction is rolled back
