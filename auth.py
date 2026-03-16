# auth.py
import os
import json
import hashlib
import secrets
from typing import Optional, Dict
from pathlib import Path

from dotenv import load_dotenv
load_dotenv()

# Try to import pymongo. If it's missing, we'll use file fallback.
try:
    from pymongo import MongoClient, errors as pymongo_errors
except Exception:
    MongoClient = None
    pymongo_errors = None

# Config
USERS_FILE = Path(__file__).parent / "users.json"
SALT_LEN = 16
MONGODB_URI = os.getenv("MONGODB_URI", "").strip()
MONGODB_DBNAME = os.getenv("MONGODB_DBNAME", "skillsync").strip()

# ---- file helpers (fallback) ----
def _ensure_users_file():
    if not USERS_FILE.exists():
        USERS_FILE.write_text(json.dumps({"users": []}, indent=2), encoding="utf-8")

def _load_users_from_file() -> Dict:
    _ensure_users_file()
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def _save_users_to_file(data: Dict):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

# ---- password helpers ----
def _hash_password(password: str, salt: Optional[str] = None) -> Dict[str, str]:
    if salt is None:
        salt = secrets.token_hex(SALT_LEN)
    hashed = hashlib.sha256((salt + password).encode("utf-8")).hexdigest()
    return {"salt": salt, "hash": hashed}

def _verify_password(password: str, salt: str, hashed: str) -> bool:
    return _hash_password(password, salt)["hash"] == hashed

# ---- Mongo connection (lazy init, tolerant) ----
_client = None
_users_col = None
_using_mongo = False

def _init_mongo():
    global _client, _users_col, _using_mongo
    if _client is not None or MongoClient is None or not MONGODB_URI:
        return

    try:
        # Create client with short server selection timeout so import doesn't hang
        _client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=5000, tls=True)
        # Quick ping to verify connection
        _client.admin.command("ping")
        db = _client[MONGODB_DBNAME]
        _users_col = db["users"]
        # Ensure an index on email for uniqueness (safe-guard)
        try:
            _users_col.create_index("email", unique=True)
        except Exception:
            pass
        _using_mongo = True
        print("[auth] Connected to MongoDB (users collection).")
    except Exception as e:
        # Connection failed — fall back to file-based users
        _client = None
        _users_col = None
        _using_mongo = False
        print(f"[auth] MongoDB connection failed: {repr(e)} — falling back to users.json file.")

# Initialize on import (non-blocking fallback thanks to short timeout)
_init_mongo()

# ---- Storage helpers that choose backend ----
def _find_user_in_storage(email: str) -> Optional[Dict]:
    email = email.strip().lower()
    _init_mongo()
    if _using_mongo and _users_col is not None:
        try:
            doc = _users_col.find_one({"email": email})
            return doc
        except Exception as e:
            print("[auth] Mongo read error:", e)
            # fallback to file if mongo fails at runtime
    # file fallback
    data = _load_users_from_file()
    for u in data.get("users", []):
        if u.get("email") == email:
            return u
    return None

def _insert_user_in_storage(user_doc: Dict) -> bool:
    """Returns True on success, False on duplicate or error."""
    email = user_doc.get("email", "").strip().lower()
    _init_mongo()
    if _using_mongo and _users_col is not None:
        try:
            _users_col.insert_one(user_doc)
            return True
        except Exception as e:
            # duplicate or write error
            print("[auth] Mongo insert error:", e)
            return False
    # file fallback: load, append, save
    data = _load_users_from_file()
    users = data.get("users", [])
    if any(u.get("email") == email for u in users):
        return False
    users.append(user_doc)
    data["users"] = users
    _save_users_to_file(data)
    return True

# ---- Public API: create_user, authenticate, get_user ----
def create_user(email: str, password: str, full_name: str = "") -> bool:
    """Create a new user. Returns False if email already exists."""
    email = email.strip().lower()
    if _find_user_in_storage(email):
        return False
    pw = _hash_password(password)
    user = {
        "email": email,
        "full_name": full_name,
        "salt": pw["salt"],
        "password_hash": pw["hash"],
        "role": "user"
    }
    return _insert_user_in_storage(user)

def authenticate(email: str, password: str) -> bool:
    email = email.strip().lower()
    user = _find_user_in_storage(email)
    if not user:
        return False
    salt = user.get("salt")
    hashed = user.get("password_hash")
    if not salt or not hashed:
        # legacy compatibility: some existing file might have "password" key; try that
        legacy_pw = user.get("password")
        if legacy_pw:
            # legacy stored plaintext? not recommended
            return legacy_pw == password
        return False
    return _verify_password(password, salt, hashed)

def get_user(email: str) -> Optional[Dict]:
    return _find_user_in_storage(email)

# ---- Streamlit UI helpers (same as yours) ----
def login_form(key: str = "auth") -> Optional[str]:
    """Renders login / signup UI. Returns logged-in user's email or None.
       Stores login state in st.session_state['auth_user']."""
    import streamlit as st  # local import so module can be used without Streamlit if needed

    if "auth_user" not in st.session_state:
        st.session_state.auth_user = None

    st.write("## 🔐 Sign in to continue")
    cols = st.columns(2)
    with cols[0]:
        mode = st.radio("Mode", ["Login", "Sign up"], key=f"{key}_mode", horizontal=True)

    if mode == "Sign up":
        with st.form(f"{key}_signup_form"):
            full_name = st.text_input("Full name")
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            password2 = st.text_input("Confirm password", type="password")
            submitted = st.form_submit_button("Create account")
            if submitted:
                if not email or not password:
                    st.error("Please enter an email and password.")
                elif password != password2:
                    st.error("Passwords do not match.")
                else:
                    ok = create_user(email, password, full_name)
                    if ok:
                        st.success("Account created — you can now log in.")
                    else:
                        st.warning("An account with this email already exists.")
        return None

    # Login mode
    with st.form(f"{key}_login_form"):
        email = st.text_input("Email", key=f"{key}_email")
        password = st.text_input("Password", type="password", key=f"{key}_password")
        submitted = st.form_submit_button("Login")
        if submitted:
            if authenticate(email, password):
                st.session_state.auth_user = email.strip().lower()
                st.success("Logged in successfully")
                return st.session_state.auth_user
            else:
                st.error("Invalid credentials")
                return None

    if st.session_state.get("auth_user"):
        st.info(f"Already logged in as {st.session_state.auth_user}")
        return st.session_state.auth_user

    return None

def logout():
    import streamlit as st
    st.session_state.auth_user = None
    # rerun caller app
    try:
        st.experimental_rerun()
    except Exception:
        pass
