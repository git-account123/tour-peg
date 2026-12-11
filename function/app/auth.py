import hashlib, hmac, os, time

DEMO_USERS = "manager:manager:1111,grace:guide:2222,eric:driver:3333"

def _env(name, demo):
    value = os.getenv(name) or (demo if os.getenv("DEMO_MODE") == "1" else None)
    if not value:
        raise ValueError(f"Server setting {name} is missing")
    return value

def users():
    rows = [u.split(":") for u in _env("USERS", DEMO_USERS).split(",")]
    return {name: (role, pin) for name, role, pin in rows}

def _sign(text):
    key = _env("APP_SECRET", "demo-secret").encode()
    return hmac.new(key, text.encode(), hashlib.sha256).hexdigest()

def login(name, pin):
    user = users().get(name)
    if not user or not hmac.compare_digest(user[1].encode(), str(pin).encode()):
        raise ValueError("Wrong name or PIN")
    body = f"{name}|{int(time.time()) + 8 * 3600}"
    return {"token": f"{body}|{_sign(body)}", "role": user[0]}

def require(token, *roles):
    try:
        name, expires, signature = str(token).split("|")
        valid = hmac.compare_digest(signature, _sign(f"{name}|{expires}")) and int(expires) > time.time()
    except (TypeError, ValueError):
        valid = False
    user = users().get(name) if valid else None
    if not user or user[0] not in roles:
        raise ValueError("Please sign in with an allowed account")
    return name, user[0]
