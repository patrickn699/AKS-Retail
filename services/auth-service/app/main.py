import hashlib
import hmac
import logging
import os
import secrets
from contextlib import closing
from datetime import datetime, timedelta, timezone

import pyodbc
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, VerificationError
from fastapi import Cookie, FastAPI, Header, HTTPException, Request, Response
from pydantic import BaseModel, EmailStr, Field

from app.database import get_connection

app = FastAPI(title="Ordering Auth Service")
logger = logging.getLogger(__name__)
password_hasher = PasswordHasher()
SESSION_SECONDS = 7 * 24 * 60 * 60
COOKIE_SECURE = os.getenv("COOKIE_SECURE", "true").lower() == "true"
ALLOWED_ORIGIN = os.environ["APP_ORIGIN"].rstrip("/")
SESSION_COOKIE = "ordering_session"

class RegisterBody(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)

class LoginBody(BaseModel):
    email: EmailStr
    password: str

def digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()

def ensure_origin(request: Request):
    # Browser mutations must originate from the known frontend origin.
    if request.headers.get("origin", "").rstrip("/") != ALLOWED_ORIGIN:
        raise HTTPException(status_code=403, detail="Invalid request origin")

def public_user(row):
    return {"id": row[0], "name": row[1], "email": row[2]}

def start_session(response: Response, user):
    session_token = secrets.token_urlsafe(32)
    csrf_token = secrets.token_urlsafe(32)
    expires = datetime.now(timezone.utc) + timedelta(seconds=SESSION_SECONDS)
    with closing(get_connection()) as conn:
        try:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO dbo.AppSessions (token_hash,user_id,csrf_hash,expires_at) VALUES (?,?,?,?)",
                digest(session_token), user["id"], digest(csrf_token), expires.replace(tzinfo=None)
            )
            conn.commit()
        except Exception:
            conn.rollback()
            raise
    response.set_cookie(
        SESSION_COOKIE, session_token, max_age=SESSION_SECONDS,
        httponly=True, secure=COOKIE_SECURE, samesite="lax", path="/"
    )
    return {"user": user, "csrfToken": csrf_token}

def require_session(token: str | None):
    if not token:
        raise HTTPException(status_code=401, detail="Not authenticated")
    with closing(get_connection()) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT u.id,u.name,u.email,s.csrf_hash
            FROM dbo.AppSessions s JOIN dbo.AppUsers u ON u.id=s.user_id
            WHERE s.token_hash=? AND s.expires_at>SYSUTCDATETIME()
        """, digest(token))
        row = cursor.fetchone()
    if row is None:
        raise HTTPException(status_code=401, detail="Session expired or invalid")
    return public_user(row), row[3]

@app.get("/health/live")
def live():
    return {"status": "ok"}

@app.get("/health/ready")
def ready():
    try:
        with closing(get_connection()) as conn:
            conn.cursor().execute("SELECT 1").fetchone()
        return {"status": "ready"}
    except Exception:
        raise HTTPException(status_code=503, detail="Database unavailable")

@app.post("/auth/register", status_code=201)
def register(body: RegisterBody, request: Request, response: Response):
    ensure_origin(request)
    email = str(body.email).strip().lower()
    name = body.name.strip()
    if not name:
        raise HTTPException(status_code=422, detail="Name is required")
    hashed_password = password_hasher.hash(body.password)
    with closing(get_connection()) as conn:
        try:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO dbo.AppUsers (name,email,password_hash) OUTPUT INSERTED.id VALUES (?,?,?)",
                name, email, hashed_password
            )
            user_id = cursor.fetchone()[0]
            conn.commit()
        except pyodbc.IntegrityError:
            conn.rollback()
            raise HTTPException(status_code=409, detail="Account already exists")
        except Exception:
            conn.rollback()
            raise
    return start_session(response, {"id": user_id, "name": name, "email": email})

@app.post("/auth/login")
def login(body: LoginBody, request: Request, response: Response):
    ensure_origin(request)
    email = str(body.email).strip().lower()
    with closing(get_connection()) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id,name,email,password_hash FROM dbo.AppUsers WHERE email=?", email)
        row = cursor.fetchone()
    # Verify against a dummy hash if unknown to reduce account enumeration timing differences.
    if row is None:
        try:
            password_hasher.verify(DUMMY_HASH, body.password)
        except (VerifyMismatchError, VerificationError):
            pass
        raise HTTPException(status_code=401, detail="Invalid email or password")
    try:
        password_hasher.verify(row[3], body.password)
    except (VerifyMismatchError, VerificationError):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return start_session(response, public_user(row))

DUMMY_HASH = password_hasher.hash("not-a-real-password-for-dummy-verification")

@app.get("/auth/me")
def me(ordering_session: str | None = Cookie(default=None)):
    user, csrf_hash = require_session(ordering_session)
    # CSRF token is returned only on login/register. After reload, obtain a fresh
    # token via the dedicated rotation endpoint below.
    return {"user": user}

@app.post("/auth/csrf")
def rotate_csrf(request: Request, ordering_session: str | None = Cookie(default=None)):
    ensure_origin(request)
    user, _ = require_session(ordering_session)
    new_token = secrets.token_urlsafe(32)
    with closing(get_connection()) as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE dbo.AppSessions SET csrf_hash=? WHERE token_hash=?", digest(new_token), digest(ordering_session))
        conn.commit()
    return {"csrfToken": new_token}

@app.post("/auth/logout")
def logout(request: Request, response: Response,
           ordering_session: str | None = Cookie(default=None),
           x_csrf_token: str | None = Header(default=None)):
    ensure_origin(request)
    _, expected_hash = require_session(ordering_session)
    if not x_csrf_token or not hmac.compare_digest(digest(x_csrf_token), expected_hash):
        raise HTTPException(status_code=403, detail="Invalid CSRF token")
    with closing(get_connection()) as conn:
        conn.cursor().execute("DELETE FROM dbo.AppSessions WHERE token_hash=?", digest(ordering_session))
        conn.commit()
    response.delete_cookie(SESSION_COOKIE, path="/", secure=COOKIE_SECURE, httponly=True, samesite="lax")
    return {"message": "Logged out"}
