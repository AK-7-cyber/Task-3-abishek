# 🔐 DecodeLabs Secure Auth API

**Project 3 — Secure Authentication System**
Industrial Training Kit · Batch 2026 · Powered by DecodeLabs

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-009688.svg?logo=fastapi&logoColor=white)
![Argon2id](https://img.shields.io/badge/Hashing-Argon2id-orange.svg)
![JWT](https://img.shields.io/badge/Auth-JWT-black.svg)

A backend service that implements modern, stateless authentication: **Argon2id** password hashing, **JWT** tokens, and a genuinely protected API route. Builds on Projects 1 & 2 — same FastAPI + SQLAlchemy foundation, now with real security.

---

## 🎯 Project Goal

Protect API routes using modern security standards:
- Hash user passwords before saving them (never store plain text)
- Generate a JWT on login
- Create a protected route that requires a valid token

---

## 🛠️ Tech Stack

| Tool | Purpose |
|---|---|
| FastAPI | Web framework / routing |
| SQLAlchemy + SQLite | Persistence (same pattern as Project 2) |
| **argon2-cffi** | Password hashing — Argon2id, the OWASP-recommended algorithm |
| **PyJWT** | Signs and verifies JSON Web Tokens |
| **python-dotenv** | Loads the secret signing key from a local `.env` file, never hardcoded |

---

## 📁 Project Structure

```
decodelabs-auth-api/
├── main.py                 # App entry point, custom 404 handler
├── database.py               # DB engine + session setup
├── models.py                   # User table — stores hashed_password, never plain text
├── schemas.py                    # Pydantic schemas (register/login/token shapes)
├── security.py                     # Argon2id hashing + JWT creation/verification
├── auth.py                           # "The Bouncer" — the dependency that protects routes
├── routers/
│   ├── __init__.py
│   └── auth.py                        # /register, /login, /me (protected)
├── requirements.txt
├── .env.example                       # Template — safe to commit
├── .gitignore                          # Keeps your real .env out of git
└── README.md
```

---

## 🚀 Getting Started

### Step 1 — Place the folder and open a terminal inside it
```
C:\Users\KiTE\Desktop\DecodeLabs\Project 3\decodelabs-auth-api
```
Confirm you're in the right place:
```powershell
Get-ChildItem
```

### Step 2 — Create and activate a virtual environment
```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

### Step 3 — Install dependencies
```powershell
pip install -r requirements.txt
```

### Step 4 — Create your real `.env` file

Copy `.env.example` to a new file named exactly `.env`, then replace the placeholder with a real random secret. In PowerShell, you can generate one and write the file in one go:
```powershell
$secret = -join ((48..57)+(97..102) | Get-Random -Count 64 | ForEach-Object {[char]$_})
"JWT_SECRET=$secret`nJWT_EXPIRE_MINUTES=60" | Set-Content .env
Get-Content .env
```
**Never commit `.env` to GitHub** — `.gitignore` already excludes it. Only `.env.example` (with a placeholder) should be committed.

### Step 5 — Run the server
```powershell
uvicorn main:app --reload
```

### Step 6 — Test the full auth flow

Open **http://127.0.0.1:8000/docs**. Try this exact sequence:

1. **`POST /register`** — create a user with a name, email, and password (8+ characters).
2. **`POST /register`** again with the same email → should return `409 Conflict`.
3. **`POST /login`** with the wrong password → should return `401 Unauthorized`.
4. **`POST /login`** with the correct password → returns a `Token` object with an `access_token`. Copy that token value.
5. **`GET /me`** without authorizing first → should return `401` ("Not authenticated"). This proves the route is genuinely protected.
6. Click the green **Authorize** button at the top right of `/docs`, paste your token, click Authorize, close the dialog.
7. **`GET /me`** again → now returns `200` with your user details. The `hashed_password` is never included in any response.

---

## 📡 API Endpoints

| Method | Endpoint | Protected? | Description | Success | Failure |
|---|---|---|---|---|---|
| `POST` | `/register` | No | Create a new user | `201` | `409` if email exists |
| `POST` | `/login` | No | Exchange credentials for a JWT | `200` | `401` if wrong credentials |
| `GET` | `/me` | **Yes** | Returns the logged-in user | `200` | `401` if token missing/invalid/expired |

### Example: full login flow

```bash
curl -X POST http://127.0.0.1:8000/login \
  -H "Content-Type: application/json" \
  -d '{"email": "asha@example.com", "password": "StrongPassword123"}'
```
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer"
}
```

```bash
curl http://127.0.0.1:8000/me \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIs..."
```

---

## 🧠 What This Project Demonstrates

- **Hashing, not encryption** — passwords are run through Argon2id (memory_cost=64MB, time_cost=3), a one-way process. There's no way to recover the original password, even for us.
- **Stateless authentication** — after login, the server doesn't remember the session. Every request proves identity fresh, via the signed token itself.
- **The Authentication vs. Authorization distinction** — `401 Unauthorized` means "I don't know who you are" (missing/invalid/expired token); this project doesn't yet implement `403 Forbidden` (permissions), which is a natural next step.
- **Secrets management** — the JWT signing key lives only in `.env`, which is git-ignored. `.env.example` documents what's needed without exposing the real value.
- **Defense in depth** — the `/login` route gives the same error for "wrong password" and "no such user," so an attacker can't use it to discover which emails are registered.

---

## 🔭 Future Improvements

- [ ] Add role-based access control (Admin vs. User) → introduces `403 Forbidden`
- [ ] Add token refresh (short-lived access tokens + longer-lived refresh tokens)
- [ ] Add rate limiting on `/login` to slow down brute-force attempts
- [ ] Add logout / token revocation (e.g., a denylist)

---

## 👤 Author

Backend Development Trainee — DecodeLabs Industrial Training Kit, Batch 2026
