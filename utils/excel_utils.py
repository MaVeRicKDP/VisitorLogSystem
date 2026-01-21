import os
import sqlite3
from datetime import datetime
import pandas as pd

# ----------------------------
# Production-safe DB location
# ----------------------------
APP_DIR = os.path.join(os.environ.get("APPDATA", "."), "VisitorLogSystem")
os.makedirs(APP_DIR, exist_ok=True)
DB_PATH = os.path.join(APP_DIR, "visitors.db")

# Roles & permissions
FULL_PERMS = {
    "can_view": True,
    "can_add": True,
    "can_edit": True,
    "can_delete": True,
    "can_reports": True,
    "can_manage_users": True
}

GUARD_DEFAULT = {
    "can_view": True,
    "can_add": True,
    "can_edit": False,
    "can_delete": False,
    "can_reports": False,
    "can_manage_users": False
}


def _connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def now_str():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def ensure_db(_db_dir="db"):
    """
    Creates DB + tables if not exist.
    Kept same signature so main.py won't break.
    """
    conn = _connect()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        username TEXT PRIMARY KEY,
        password TEXT NOT NULL,
        role TEXT NOT NULL,
        can_view INTEGER DEFAULT 0,
        can_add INTEGER DEFAULT 0,
        can_edit INTEGER DEFAULT 0,
        can_delete INTEGER DEFAULT 0,
        can_reports INTEGER DEFAULT 0,
        can_manage_users INTEGER DEFAULT 0
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS visitors (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        contact TEXT NOT NULL,
        purpose TEXT NOT NULL,
        added_by TEXT NOT NULL,
        entry_time TEXT NOT NULL,
        exit_time TEXT DEFAULT ''
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS settings (
        key TEXT PRIMARY KEY,
        value TEXT NOT NULL
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS audit_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ts TEXT NOT NULL,
        username TEXT NOT NULL,
        action TEXT NOT NULL,
        details TEXT DEFAULT ''
    )
    """)

    # Indexes (speed)
    cur.execute("CREATE INDEX IF NOT EXISTS idx_visitors_entry_time ON visitors(entry_time)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_visitors_exit_time ON visitors(exit_time)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_users_role ON users(role)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_audit_ts ON audit_logs(ts)")

    conn.commit()
    conn.close()

    # Keep old return signature (even if not used anymore)
    users_path = os.path.join("db", "users.xlsx")
    visitors_path = os.path.join("db", "visitors.xlsx")
    return users_path, visitors_path


# ----------------------------
# Audit Logging (never crash)
# ----------------------------
def log_action(username: str, action: str, details: str = ""):
    try:
        conn = _connect()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO audit_logs(ts, username, action, details) VALUES(?,?,?,?)",
            (now_str(), str(username), str(action), str(details))
        )
        conn.commit()
        conn.close()
    except Exception:
        pass


# ----------------------------
# Settings helpers
# ----------------------------
def set_setting(key: str, value: str):
    conn = _connect()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO settings(key,value) VALUES(?,?)
        ON CONFLICT(key) DO UPDATE SET value=excluded.value
    """, (str(key), str(value)))
    conn.commit()
    conn.close()


def get_setting(key: str, default: str = "") -> str:
    conn = _connect()
    cur = conn.cursor()
    cur.execute("SELECT value FROM settings WHERE key=?", (str(key),))
    row = cur.fetchone()
    conn.close()
    return str(row["value"]) if row else default


def verify_pin(pin: str) -> bool:
    return str(pin).strip() == get_setting("recovery_pin", "")


# ----------------------------
# First-run setup helpers
# ----------------------------
def has_any_user() -> bool:
    conn = _connect()
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM users LIMIT 1")
    ok = cur.fetchone() is not None
    conn.close()
    return ok


def create_superadmin(username: str, password: str, recovery_pin: str) -> bool:
    """
    Create superadmin on first install. No dummy users.
    """
    u = str(username).strip()
    p = str(password).strip()
    rp = str(recovery_pin).strip()

    if not u or not p or not rp:
        return False

    conn = _connect()
    cur = conn.cursor()

    cur.execute("SELECT 1 FROM users WHERE username=?", (u,))
    if cur.fetchone():
        conn.close()
        return False

    cur.execute("""
        INSERT INTO users(username,password,role,can_view,can_add,can_edit,can_delete,can_reports,can_manage_users)
        VALUES(?,?,?,?,?,?,?,?,?)
    """, (u, p, "superadmin", 1, 1, 1, 1, 1, 1))

    conn.commit()
    conn.close()

    set_setting("recovery_pin", rp)
    log_action(u, "SETUP_SUPERADMIN", "Initial setup completed")
    return True


def _role_full_access(role: str) -> bool:
    return role in ("admin", "superadmin")


# ----------------------------
# Users
# ----------------------------
def load_users(_ignored=None) -> pd.DataFrame:
    conn = _connect()
    df = pd.read_sql_query("SELECT * FROM users ORDER BY role DESC, username ASC", conn).fillna("")
    conn.close()
    return df


def save_users(_ignored, df: pd.DataFrame, actor: str = "system"):
    """
    Upsert users from a DataFrame, enforce admin/superadmin full perms.
    """
    conn = _connect()
    cur = conn.cursor()

    for _, r in df.iterrows():
        username = str(r["username"]).strip()
        password = str(r["password"]).strip()
        role = str(r["role"]).strip().lower()

        if role in ("admin", "superadmin"):
            perms = FULL_PERMS
        else:
            perms = {k: int(str(r.get(k, 0)).strip() in ("1", "True", "true")) for k in GUARD_DEFAULT.keys()}

        cur.execute("""
            INSERT INTO users(username,password,role,can_view,can_add,can_edit,can_delete,can_reports,can_manage_users)
            VALUES(?,?,?,?,?,?,?,?,?)
            ON CONFLICT(username) DO UPDATE SET
                password=excluded.password,
                role=excluded.role,
                can_view=excluded.can_view,
                can_add=excluded.can_add,
                can_edit=excluded.can_edit,
                can_delete=excluded.can_delete,
                can_reports=excluded.can_reports,
                can_manage_users=excluded.can_manage_users
        """, (
            username, password, role,
            int(perms["can_view"]), int(perms["can_add"]), int(perms["can_edit"]),
            int(perms["can_delete"]), int(perms["can_reports"]), int(perms["can_manage_users"])
        ))

    conn.commit()
    conn.close()
    log_action(actor, "USERS_UPDATED", "Users/permissions updated")


def delete_user(username: str, actor: str = "system") -> bool:
    u = str(username).strip()
    if not u:
        return False

    conn = _connect()
    cur = conn.cursor()

    cur.execute("SELECT role FROM users WHERE username=?", (u,))
    row = cur.fetchone()
    if not row:
        conn.close()
        return False

    # Protect last superadmin
    if str(row["role"]).lower() == "superadmin":
        cur.execute("SELECT COUNT(*) AS c FROM users WHERE role='superadmin'")
        c = int(cur.fetchone()["c"])
        if c <= 1:
            conn.close()
            return False

    cur.execute("DELETE FROM users WHERE username=?", (u,))
    ok = cur.rowcount > 0
    conn.commit()
    conn.close()

    if ok:
        log_action(actor, "USER_DELETED", f"Deleted user: {u}")
    return ok


def validate_login(_ignored, username, password):
    u = str(username).strip()
    p = str(password).strip()

    conn = _connect()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username=? AND password=?", (u, p))
    row = cur.fetchone()
    conn.close()

    if not row:
        log_action(u or "unknown", "LOGIN_FAIL", "Invalid credentials")
        return None

    role = str(row["role"]).lower().strip()

    if _role_full_access(role):
        perms = FULL_PERMS.copy()
    else:
        perms = {k: bool(int(row[k])) for k in GUARD_DEFAULT.keys()}

    log_action(u, "LOGIN_SUCCESS", f"role={role}")
    return {"username": row["username"], "role": role, "perms": perms}


def reset_password(_ignored, username, new_password, actor: str = "system") -> bool:
    u = str(username).strip()
    npw = str(new_password).strip()
    if not u or not npw:
        return False

    conn = _connect()
    cur = conn.cursor()
    cur.execute("UPDATE users SET password=? WHERE username=?", (npw, u))
    ok = cur.rowcount > 0
    conn.commit()
    conn.close()

    if ok:
        log_action(actor, "PASSWORD_RESET", f"Reset password for {u}")
    return ok


# ----------------------------
# Visitors
# ----------------------------
def add_visitor(_ignored, name, contact, purpose, added_by):
    n = str(name).strip()
    c = str(contact).strip()
    p = str(purpose).strip()

    if not n or not c or not p:
        raise ValueError("Name/Contact/Purpose required")

    conn = _connect()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO visitors(name,contact,purpose,added_by,entry_time,exit_time)
        VALUES(?,?,?,?,?,?)
    """, (n, c, p, str(added_by).strip(), now_str(), ""))
    conn.commit()
    conn.close()

    log_action(added_by, "ADD_VISITOR", f"{n} | {c} | {p}")


def mark_exit(_ignored, visitor_id: int, actor: str = "system") -> bool:
    conn = _connect()
    cur = conn.cursor()
    cur.execute("SELECT exit_time,name FROM visitors WHERE id=?", (int(visitor_id),))
    row = cur.fetchone()
    if not row:
        conn.close()
        return False
    if str(row["exit_time"]).strip() != "":
        conn.close()
        return False

    cur.execute("UPDATE visitors SET exit_time=? WHERE id=?", (now_str(), int(visitor_id)))
    conn.commit()
    ok = cur.rowcount > 0
    conn.close()

    if ok:
        log_action(actor, "MARK_EXIT", f"id={visitor_id} name={row['name']}")
    return ok


def active_visitors(_ignored):
    conn = _connect()
    df = pd.read_sql_query("""
        SELECT id,name,contact,purpose,added_by,entry_time,exit_time
        FROM visitors
        WHERE TRIM(IFNULL(exit_time,'')) = ''
        ORDER BY datetime(entry_time) DESC
    """, conn).fillna("")
    conn.close()
    return df


def load_visitors(_ignored):
    conn = _connect()
    df = pd.read_sql_query("""
        SELECT id,name,contact,purpose,added_by,entry_time,exit_time
        FROM visitors
        ORDER BY datetime(entry_time) DESC
    """, conn).fillna("")
    conn.close()
    return df


# ----------------------------
# Audit Logs retrieval
# ----------------------------
def load_audit_logs(limit: int = 300) -> pd.DataFrame:
    conn = _connect()
    df = pd.read_sql_query("""
        SELECT ts, username, action, details
        FROM audit_logs
        ORDER BY datetime(ts) DESC
        LIMIT ?
    """, conn, params=(int(limit),)).fillna("")
    conn.close()
    return df
