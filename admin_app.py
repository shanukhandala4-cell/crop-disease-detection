"""Admin site (separate from the user site).  Run:  python3 admin_app.py   ->  http://localhost:5002
It shares krishi.db with the user site. It never logs anyone in by itself: sign in with the admin Google account on
http://localhost:5001 first; the same signed cookie (same SECRET_KEY, same host 'localhost') is then recognised here."""
import os, io, json, zipfile
from dotenv import load_dotenv
from flask import Flask, request, jsonify, render_template, session, send_file

BASE = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE, ".env"))
import db

app = Flask(__name__, static_folder=os.path.join(BASE, "static"), template_folder=os.path.join(BASE, "admin_templates"))
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-change-me")   # must be the same as the user site
ADMIN_EMAILS = [e.strip().lower() for e in os.environ.get("ADMIN_EMAILS", "").split(",") if e.strip()]
db.init()
with open(os.path.join(BASE, "class_names.json"), encoding="utf-8") as f:
    CLASSES = list(json.load(f).values())

def admin_user():
    uid = session.get("uid")
    u = db.get_user(uid) if uid else None
    return u if u and (u["email"] or "").lower() in ADMIN_EMAILS else None

def admin_only(fn):
    def wrap(*a, **k):
        if not admin_user():
            return jsonify({"error": "forbidden"}), 403
        return fn(*a, **k)
    wrap.__name__ = fn.__name__
    return wrap

def pretty(c):
    p, _, d = c.partition("___")
    return f"{p.replace('_', ' ')} - {d.replace('_', ' ') or 'healthy'}"

AREA = "COALESCE(NULLIF(place,''), CASE WHEN lat IS NOT NULL THEN printf('%.1f, %.1f', lat, lon) ELSE 'Unknown' END)"

@app.route("/")
def home():
    u = admin_user()
    return render_template("admin.html", ok=bool(u), name=(u["name"] if u else ""))

@app.route("/api/classes")
@admin_only
def api_classes():
    return jsonify([{"cls": c, "name": pretty(c)} for c in CLASSES])

@app.route("/api/stats")
@admin_only
def api_stats():
    one = lambda q: db.run(q, (), "one")
    total = one("SELECT COUNT(*) n, AVG(confidence) c FROM scans")
    return jsonify({
        "scans": total["n"], "avg_conf": round(total["c"] or 0, 1),
        "healthy": one("SELECT COUNT(*) n FROM scans WHERE class_name LIKE '%healthy%'")["n"],
        "users": one("SELECT COUNT(*) n FROM users")["n"], "posts": one("SELECT COUNT(*) n FROM posts")["n"],
        "comments": one("SELECT COUNT(*) n FROM comments")["n"],
        "fb_yes": one("SELECT COUNT(*) n FROM feedback WHERE helpful=1")["n"], "fb_no": one("SELECT COUNT(*) n FROM feedback WHERE helpful=0")["n"],
        "by_disease": db.run("SELECT plant, disease, COUNT(*) n FROM scans WHERE class_name NOT LIKE '%healthy%' GROUP BY class_name ORDER BY n DESC LIMIT 10", (), "all"),
        "area_disease": db.run(f"SELECT {AREA} area, plant || ' - ' || disease d, COUNT(*) n FROM scans WHERE class_name NOT LIKE '%healthy%' GROUP BY area, class_name ORDER BY n DESC LIMIT 300", (), "all"),
        "daily": db.run("SELECT substr(created,1,10) d, COUNT(*) n FROM scans WHERE created >= date('now','-13 days') GROUP BY d ORDER BY d", (), "all"),
    })

@app.route("/api/feedback")
@admin_only
def api_feedback():
    status = request.args.get("status", "pending")
    where = "helpful=0 AND reviewed=0" if status == "pending" else "helpful=0 AND reviewed>0"
    rows = db.run(f"SELECT * FROM feedback WHERE {where} ORDER BY id DESC LIMIT 100", (), "all")
    for r in rows:
        r["predicted"] = pretty(r["class_name"])
        r["image"] = "/static/" + r["image"] if r["image"] else ""
    return jsonify(rows)

@app.route("/api/feedback/<int:fid>", methods=["POST"])
@admin_only
def api_review(fid):
    d = request.get_json(silent=True) or {}
    row = db.run("SELECT class_name FROM feedback WHERE id=?", (fid,), "one")
    if not row:
        return jsonify({"ok": False}), 404
    act = d.get("action")
    if act == "right":
        db.run("UPDATE feedback SET reviewed=1, correct_class=? WHERE id=?", (row["class_name"], fid))
    elif act == "correct" and d.get("correct_class") in CLASSES:
        db.run("UPDATE feedback SET reviewed=1, correct_class=? WHERE id=?", (d["correct_class"], fid))
    elif act == "discard":
        db.run("UPDATE feedback SET reviewed=2 WHERE id=?", (fid,))
    else:
        return jsonify({"ok": False}), 400
    return jsonify({"ok": True})

@app.route("/export.zip")
@admin_only
def export_zip():
    """Reviewed 'No' photos, one folder per correct class: ready to add to the training dataset."""
    buf = io.BytesIO()
    n = 0
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for r in db.run("SELECT id, image, correct_class FROM feedback WHERE reviewed=1 AND image IS NOT NULL AND correct_class IS NOT NULL", (), "all"):
            path = os.path.join(BASE, "static", r["image"])
            if os.path.exists(path):
                z.write(path, f"{r['correct_class']}/fb{r['id']}_{os.path.basename(r['image'])}")
                n += 1
        z.writestr("README.txt", f"{n} reviewed images. Folder name = correct class (same names as class_names.json).\n")
    buf.seek(0)
    return send_file(buf, mimetype="application/zip", as_attachment=True, download_name="feedback_for_retraining.zip")

@app.route("/api/manage")
@admin_only
def api_manage():
    return jsonify({
        "users": db.run("SELECT u.id, u.name, u.email, u.is_expert, (SELECT COUNT(*) FROM scans s WHERE s.user_id=u.id) n FROM users u ORDER BY u.id DESC", (), "all"),
        "posts": db.run("SELECT p.id, p.title, u.name, p.created, (SELECT COUNT(*) FROM comments c WHERE c.post_id=p.id) n FROM posts p JOIN users u ON u.id=p.user_id ORDER BY p.id DESC LIMIT 50", (), "all"),
        "comments": db.run("SELECT c.id, c.post_id, substr(c.body,1,120) body, u.name FROM comments c JOIN users u ON u.id=c.user_id ORDER BY c.id DESC LIMIT 40", (), "all"),
    })

@app.route("/api/users/<int:uid>/expert", methods=["POST"])
@admin_only
def api_expert(uid):
    db.run("UPDATE users SET is_expert=? WHERE id=?", (1 if (request.get_json(silent=True) or {}).get("value") else 0, uid))
    return jsonify({"ok": True})

@app.route("/api/posts/<int:pid>", methods=["DELETE"])
@admin_only
def api_del_post(pid):
    img = db.delete_post(pid)
    if img:
        try:
            os.remove(os.path.join(BASE, "static", img))
        except OSError:
            pass
    return jsonify({"ok": img is not None})

@app.route("/api/comments/<int:cid>", methods=["DELETE"])
@admin_only
def api_del_comment(cid):
    return jsonify({"ok": db.delete_comment(cid)})

if __name__ == "__main__":
    app.run(debug=True, port=5002)