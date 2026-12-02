import os, sqlite3
from datetime import datetime, timezone

# Local par database project folder me banta hai. Azure par DATA_DIR (jaise /home/data) me, taaki restart par na mite.
DATA_DIR = os.environ.get("DATA_DIR") or os.path.dirname(os.path.abspath(__file__))
os.makedirs(DATA_DIR, exist_ok=True)
DB = os.path.join(DATA_DIR, "krishi.db")

def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def run(sql, args=(), fetch=None):
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    try:
        cur = c.execute(sql, args)
        c.commit()
        if fetch == "one":
            r = cur.fetchone()
            return dict(r) if r else None
        if fetch == "all":
            return [dict(r) for r in cur.fetchall()]
        return cur.lastrowid
    finally:
        c.close()

def init():
    c = sqlite3.connect(DB)
    c.executescript("""
    CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY AUTOINCREMENT, sub TEXT UNIQUE, email TEXT, name TEXT, picture TEXT, created TEXT);
    CREATE TABLE IF NOT EXISTS scans(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, class_name TEXT, plant TEXT, disease TEXT,
        confidence REAL, lat REAL, lon REAL, place TEXT, top3 TEXT, image TEXT, advice_en TEXT, advice_hi TEXT, created TEXT);
    CREATE TABLE IF NOT EXISTS posts(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, title TEXT, body TEXT, crop TEXT, image TEXT, created TEXT);
    CREATE TABLE IF NOT EXISTS comments(id INTEGER PRIMARY KEY AUTOINCREMENT, post_id INTEGER, user_id INTEGER, body TEXT, created TEXT);
    CREATE TABLE IF NOT EXISTS feedback(id INTEGER PRIMARY KEY AUTOINCREMENT, scan_id INTEGER, user_id INTEGER, class_name TEXT,
        confidence REAL, helpful INTEGER, note TEXT, image TEXT, reviewed INTEGER DEFAULT 0, correct_class TEXT, created TEXT);
    """)
    try:
        c.execute("ALTER TABLE users ADD COLUMN is_expert INTEGER DEFAULT 0")
    except sqlite3.OperationalError:
        pass
    try:
        c.execute("ALTER TABLE posts ADD COLUMN place TEXT")
    except sqlite3.OperationalError:
        pass
    c.commit(); c.close()

def upsert_user(sub, email, name, picture):
    u = run("SELECT id FROM users WHERE sub=?", (sub,), "one")
    if u:
        run("UPDATE users SET email=?, name=?, picture=? WHERE id=?", (email, name, picture, u["id"]))
        return u["id"]
    return run("INSERT INTO users(sub,email,name,picture,created) VALUES(?,?,?,?,?)", (sub, email, name, picture, now()))

def get_user(uid):
    return run("SELECT * FROM users WHERE id=?", (uid,), "one")

def add_scan(uid, cls, plant, disease, conf, lat, lon, place, top3, image):
    return run("INSERT INTO scans(user_id,class_name,plant,disease,confidence,lat,lon,place,top3,image,created) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
               (uid, cls, plant, disease, conf, lat, lon, place, top3, image, now()))

def get_scan(sid):
    return run("SELECT * FROM scans WHERE id=?", (sid,), "one")

def user_scans(uid):
    return run("SELECT * FROM scans WHERE user_id=? ORDER BY id DESC", (uid,), "all")

def delete_scan(sid, uid):
    s = run("SELECT image FROM scans WHERE id=? AND user_id=?", (sid, uid), "one")
    if not s:
        return None
    run("DELETE FROM scans WHERE id=?", (sid,))
    return s["image"] or ""

def set_advice(sid, lang, text):
    col = "advice_hi" if lang == "hi" else "advice_en"
    run(f"UPDATE scans SET {col}=? WHERE id=?", (text, sid))

def add_feedback(uid, sid, cls, conf, helpful, note, image):
    return run("INSERT INTO feedback(scan_id,user_id,class_name,confidence,helpful,note,image,created) VALUES(?,?,?,?,?,?,?,?)",
               (sid, uid, cls, conf, 1 if helpful else 0, note, image, now()))

# ---------------- Community ----------------
def list_posts(crop="", q="", limit=30):
    sql = ("SELECT p.*, u.name, u.is_expert, (SELECT COUNT(*) FROM comments c WHERE c.post_id=p.id) AS n "
           "FROM posts p JOIN users u ON u.id=p.user_id WHERE 1=1")
    args = []
    if crop:
        sql += " AND p.crop=?"; args.append(crop)
    if q:
        sql += " AND (p.title LIKE ? OR p.body LIKE ?)"; args += [f"%{q}%", f"%{q}%"]
    return run(sql + " ORDER BY p.id DESC LIMIT ?", args + [limit], "all")

def get_post(pid):
    return run("SELECT p.*, u.name, u.is_expert FROM posts p JOIN users u ON u.id=p.user_id WHERE p.id=?", (pid,), "one")

def add_post(uid, title, body, crop, image, place=""):
    return run("INSERT INTO posts(user_id,title,body,crop,image,place,created) VALUES(?,?,?,?,?,?,?)", (uid, title, body, crop, image, place, now()))

def delete_post(pid, uid=None):
    p = run("SELECT image, user_id FROM posts WHERE id=?", (pid,), "one")
    if not p or (uid is not None and p["user_id"] != uid):
        return None
    run("DELETE FROM comments WHERE post_id=?", (pid,))
    run("DELETE FROM posts WHERE id=?", (pid,))
    return p["image"] or ""

def post_comments(pid):
    return run("SELECT c.*, u.name, u.is_expert FROM comments c JOIN users u ON u.id=c.user_id WHERE c.post_id=? ORDER BY c.id", (pid,), "all")

def add_comment(pid, uid, body):
    return run("INSERT INTO comments(post_id,user_id,body,created) VALUES(?,?,?,?)", (pid, uid, body, now()))

def delete_comment(cid, uid=None):
    c = run("SELECT user_id FROM comments WHERE id=?", (cid,), "one")
    if not c or (uid is not None and c["user_id"] != uid):
        return False
    run("DELETE FROM comments WHERE id=?", (cid,))
    return True