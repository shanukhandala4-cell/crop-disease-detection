import os, re, io, json, time, uuid, base64
import requests
import numpy as np
import tensorflow as tf
from PIL import Image
from dotenv import load_dotenv
import db
import calc
import crop_extra
import disease_guide
from flask import Flask, request, jsonify, render_template, session, redirect

BASE = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE, ".env"))

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-change-me")
db.init()

API_KEY = os.environ.get("GEMINI_API_KEY", "")
CITY = os.environ.get("DEFAULT_CITY", "Bhopal")
LAT = float(os.environ.get("DEFAULT_LAT", 23.2599))
LON = float(os.environ.get("DEFAULT_LON", 77.4126))

model = tf.keras.models.load_model(os.path.join(BASE, "crop_model.h5"), compile=False)
with open(os.path.join(BASE, "class_names.json"), encoding="utf-8") as f:
    class_names = json.load(f)

# ---- Do model: v2 (naya, 113 classes, crop_model.h5) aur v1 (purana, 38 classes, crop_model_v1.h5, zyada sateek) ----
CROP_IDX = {}
for _i, _n in class_names.items():
    CROP_IDX.setdefault(_n.split("___")[0], []).append(int(_i))
model_v1, class_names_v1, OLD_IDX, V1_CROPS = None, {}, [], {}
_p1, _c1 = os.path.join(BASE, "crop_model_v1.h5"), os.path.join(BASE, "class_names_v1.json")
if os.path.exists(_p1) and os.path.exists(_c1):
    try:
        model_v1 = tf.keras.models.load_model(_p1, compile=False)
        with open(_c1, encoding="utf-8") as f:
            class_names_v1 = json.load(f)
        _old = set(class_names_v1.values())
        OLD_IDX = [int(i) for i, n in class_names.items() if n in _old]
        for _i, _n in class_names_v1.items():
            V1_CROPS.setdefault(_n.split("___")[0], []).append(int(_i))
        print(f"Dual-model mode: v1 ({len(class_names_v1)} classes) + v2 ({len(class_names)} classes)")
    except Exception as e:
        print("v1 model load failed, single-model mode:", e)
        model_v1 = None
else:
    print("Single-model mode (crop_model_v1.h5 / class_names_v1.json not found)")
CROP_MIN, CONF_OK, CONF_REJECT_V1 = 0.45, 60.0, 40.0
# v2 kisi nayi fasal (jaise gehun) ko chune, par v1 kisi purani fasal par itna pakka ho -> dono me matbhed, user se fasal poochho
DISAGREE_V1 = 0.90
with open(os.path.join(BASE, "disease_info.json"), encoding="utf-8") as f:
    disease_info = json.load(f)

import new_crops
new_crops.apply(disease_info)          # nayi fasalon ka data judta hai (disease_info.json badalni nahi padti)

# Har class ka f1-score (validation report se): kam bharosemand bimariyon par chetavni dikhane ke liye
try:
    with open(os.path.join(BASE, "class_reliability.json"), encoding="utf-8") as f:
        RELIABILITY = json.load(f)
except OSError:
    RELIABILITY = {"overall_accuracy": None, "f1": {}}

FIELDS = ["plant_name", "disease_name", "daily_need", "home_remedy", "shop_medicine"]
HI_SYN = {"टमाटर": "tomato", "आलू": "potato", "स्ट्रॉबेरी": "strawberry", "मक्का": "corn", "सेब": "apple",
          "अंगूर": "grape", "संतरा": "orange", "आड़ू": "peach", "शिमला मिर्च": "pepper",
          "सोयाबीन": "soybean", "कद्दू": "squash", "चेरी": "cherry", "पानी": "water"}

# ---------------- Gemini (requests only, model auto-discovery) ----------------
GBASE = "https://generativelanguage.googleapis.com/v1beta"
_gm = {"models": None, "bad": {}}

def candidates():
    """Fast (lite) flash models pehle. Jo model timeout/error de, use 10 minute ke liye skip karte hain."""
    if _gm["models"] is None:
        if not API_KEY:
            return []
        names = []
        env = os.environ.get("GEMINI_MODEL", "").strip()
        if env:
            names.append(env)
        try:
            r = requests.get(f"{GBASE}/models", headers={"x-goog-api-key": API_KEY}, params={"pageSize": 100}, timeout=5)
            r.raise_for_status()
            ok = [m["name"].split("/")[-1] for m in r.json().get("models", [])
                  if "generateContent" in m.get("supportedGenerationMethods", [])]
            ver = lambda n: float((re.search(r"gemini-(\d+(?:\.\d+)?)", n) or [0, 0])[1])
            plain = [n for n in ok if re.fullmatch(r"gemini-[\d.]+-flash(-lite)?", n)]
            names += sorted([n for n in plain if n.endswith("-lite")], key=ver, reverse=True)
            names += sorted([n for n in plain if not n.endswith("-lite")], key=ver, reverse=True)
        except Exception as e:
            print("ListModels failed:", e)
            return []
        _gm["models"] = names
        print("Gemini candidates:", names[:5])
    now = time.time()
    return [n for n in _gm["models"] if _gm["bad"].get(n, 0) < now]

def gemini(prompt, timeout=15):
    if time.time() < _gm.get("off", 0):
        return None
    cs = candidates()
    if not cs:
        _gm["off"] = time.time() + 60
        return None
    m = cs[0]
    try:
        r = requests.post(f"{GBASE}/models/{m}:generateContent",
                          headers={"x-goog-api-key": API_KEY, "Content-Type": "application/json"},
                          json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=(5, timeout))
        j = r.json()
        if "error" in j:
            print("Gemini error:", m, r.status_code, j["error"].get("message"))
            if r.status_code in (400, 401, 403):
                _gm["off"] = time.time() + 120
            else:
                _gm["bad"][m] = time.time() + 600
            return None
        return j["candidates"][0]["content"]["parts"][0]["text"].replace("*", "").strip()
    except requests.exceptions.Timeout:
        print("Gemini timeout on", m, "- will try another model next time")
        _gm["bad"][m] = time.time() + 600
        return None
    except Exception as e:
        print("Gemini exception:", e)
        return None

# ---------------- Helpers ----------------
def pretty(s):
    return re.sub(r"\s+", " ", s.replace("_", " ")).strip()

def get_info(cls):
    plant, _, dis = cls.partition("___")
    info = {"plant_name": pretty(plant), "disease_name": pretty(dis) or "Unknown",
            "daily_need": "Keep soil moist and give good sunlight.",
            "home_remedy": "Remove affected leaves; avoid overhead watering.",
            "shop_medicine": "Ask your nearest agri shop."}
    if isinstance(disease_info.get(cls), dict):
        info.update(disease_info[cls])
    return info

_cam = {}      # har model ke liye alag Grad-CAM model

def heatmap_b64(arr, idx, mdl=None):
    """Grad-CAM: model ne patte ka kaunsa hissa dekha. Fail ho to None (app crash nahi hoga)."""
    mdl = mdl or model
    st = _cam.setdefault(id(mdl), {"gm": None, "failed": False})
    if st["failed"]:
        return None
    try:
        if st["gm"] is None:
            st["gm"] = tf.keras.models.Model(mdl.inputs, [mdl.get_layer("out_relu").output, mdl.output])
        x = tf.convert_to_tensor(arr)
        with tf.GradientTape() as tape:
            conv, preds = st["gm"](x, training=False)
            score = preds[:, idx]
        grads = tape.gradient(score, conv)
        w = tf.reduce_mean(grads, axis=(1, 2))[0]
        cam = tf.nn.relu(tf.reduce_sum(conv[0] * w, axis=-1)).numpy()
        cam = cam / (cam.max() + 1e-8)
        cam = np.array(Image.fromarray((cam * 255).astype("uint8")).resize((224, 224), Image.BICUBIC)) / 255.0
        heat = np.stack([cam, 1 - np.abs(2 * cam - 1), 1 - cam], axis=-1) * 255
        out = (0.55 * arr[0] * 255 + 0.45 * heat).clip(0, 255).astype("uint8")
        buf = io.BytesIO()
        Image.fromarray(out).save(buf, format="PNG")
        return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
    except Exception as e:
        print("Grad-CAM failed:", e)
        st["failed"] = True
        return None

def _within(p, ix, names, used, mdl):
    """Sirf ek fasal ki classes ke beech faisla (probability dobara 100% me normalize karke)."""
    q = p[ix] / max(float(p[ix].sum()), 1e-9)
    order = np.argsort(q)[::-1][:3]
    items = [(names[str(ix[int(j)])], float(q[j])) for j in order]
    return {"cls": items[0][0], "conf": items[0][1] * 100, "items": items, "used": used, "cam": (mdl, ix[int(order[0])])}

def decide(arr, crop=None):
    """Do-stage faisla.
    Step 1: v2 (naya model) patte ki FASAL ka andaza lagata hai (us fasal ki saari classes ki probability jodkar).
    Step 2: agar wo purani 14 fasalon me se hai aur v1 maujood hai, to bimari v1 (specialist) batata hai.
    Step 3: agar v2 nayi fasal (jaise Wheat) bole par v1 kisi purani fasal (jaise Tomato) par bahut pakka ho,
            to dono model ki raay alag hai: app user se fasal poochhti hai (ask_crop).
    crop diya ho (user ne chuna) to sirf usi fasal ki classes me jawab milta hai, v1 me ho to v1 se."""
    pB = model.predict(arr, verbose=0)[0]
    pA = model_v1.predict(arr, verbose=0)[0] if (model_v1 is not None and OLD_IDX) else None
    if crop:
        if pA is not None and crop in V1_CROPS:
            return _within(pA, V1_CROPS[crop], class_names_v1, "v1", model_v1)
        if crop in CROP_IDX:
            return _within(pB, CROP_IDX[crop], class_names, "v2", model)
    mass = {c: float(pB[ix].sum()) for c, ix in CROP_IDX.items()}
    best_crop = max(mass, key=mass.get)
    if pA is not None:
        a0 = int(np.argmax(pA))
        p1, c1 = float(pA[a0]), class_names_v1[str(a0)].split("___")[0]
        if float(pB[OLD_IDX].sum()) >= 0.5:
            if p1 * 100 >= CONF_REJECT_V1:
                order = np.argsort(pA)[::-1][:3]
                items = [(class_names_v1[str(int(i))], float(pA[i])) for i in order]
                return {"cls": items[0][0], "conf": items[0][1] * 100, "items": items, "used": "v1", "cam": (model_v1, a0)}
        elif p1 >= DISAGREE_V1 and c1 != best_crop:
            return {"ask_crop": True, "options": [c1, best_crop]}
    if mass[best_crop] < CROP_MIN:                       # koi fasal pehchani hi nahi: patta nahi ya photo saaf nahi
        return {"reject": True, "conf": float(np.max(pB)) * 100}
    return _within(pB, CROP_IDX[best_crop], class_names, "v2", model)

def crop_label(c):
    """Fasal ka naam English + Hindi me (uski kisi bhi class ki jaankari se)."""
    ix = CROP_IDX.get(c) or V1_CROPS.get(c) or []
    names = class_names if c in CROP_IDX else class_names_v1
    g = get_info(names[str(ix[0])]) if ix else {"plant_name": pretty(c)}
    hi = g.get("plant_name_hi") or CROP_HI.get(c, g["plant_name"])
    return {"key": c, "name": g["plant_name"], "name_hi": hi}

CROP_HI = {"Wheat": "गेहूँ", "Rice": "धान", "Sugarcane": "गन्ना", "Okra": "भिंडी", "Guava": "अमरूद", "Mango": "आम",
           "Cotton": "कपास", "Chilli": "मिर्च", "Brinjal": "बैंगन", "Pomegranate": "अनार", "Soybean": "सोयाबीन"}

# ---------------- Routes ----------------
def L(d):
    return "hi" if (d or {}).get("lang") == "hi" else "en"

def offline_advice(info, lang):
    if lang == "hi":
        return (f"{info.get('plant_name_hi', info['plant_name'])} में {info.get('disease_name_hi', info['disease_name'])} पाया गया है। "
                f"{info.get('home_remedy_hi', info['home_remedy'])} {info.get('shop_medicine_hi', info['shop_medicine'])}")
    return f"{info['plant_name']}: {info['disease_name']} needs prompt action. {info['home_remedy']} {info['shop_medicine']}"

TIPS = [
    (("water", "irrigat", "पानी", "सिंचाई"),
     "Water crops early in the morning at the base of the plant. This reduces fungal disease.",
     "फसल को सुबह जल्दी, पौधे की जड़ के पास पानी दें। इससे फफूंद रोग कम होते हैं।"),
    (("yellow", "पीले", "पीला", "पीली"),
     "Yellow leaves can mean too much or too little water, a nutrient shortage, or a virus. Check soil moisture first, then scan a leaf.",
     "पत्ते पीले होने का कारण ज़्यादा या कम पानी, पोषक तत्वों की कमी या विषाणु हो सकता है। पहले मिट्टी की नमी जाँचें, फिर पत्ता स्कैन करें।"),
    (("insect", "pest", "bug", "worm", "कीड़", "कीट", "इल्ली"),
     "Spray neem oil (3 to 5 ml per litre of water) in the evening and remove badly affected leaves.",
     "शाम को नीम का तेल (3 से 5 मिली प्रति लीटर पानी) छिड़कें और ज़्यादा खराब पत्ते हटा दें।"),
    (("fertili", "urea", "खाद", "उर्वरक", "यूरिया"),
     "Apply fertilizer based on a soil test. Split nitrogen into two or three doses instead of one large dose.",
     "खाद मिट्टी की जाँच के अनुसार डालें। नाइट्रोजन को एक बार में न डालकर दो-तीन बार में दें।"),
    (("soil", "मिट्टी"),
     "Most crops grow best in well-drained, loamy soil. Adding compost improves poor soil.",
     "ज़्यादातर फसलें अच्छे जल-निकास वाली दोमट मिट्टी में बेहतर उगती हैं। कमज़ोर मिट्टी में कंपोस्ट डालें।"),
]
STOP = {"the", "how", "what", "why", "for", "are", "can", "and", "with", "from", "does", "have", "get", "this", "that"}

@app.route("/")
def home():
    return render_template("index.html", lat=LAT, lon=LON, city=CITY)

@app.route("/predict", methods=["POST"])
def predict():
    f = request.files.get("file")
    if not f or f.filename == "":
        return jsonify({"error_code": "no_image"})
    try:
        raw = Image.open(f).convert("RGB")
        img = raw.resize((224, 224))
        arr = np.expand_dims(np.array(img, dtype=np.float32) / 255.0, axis=0)
        crop = (request.form.get("crop") or "").strip() or None
        if crop and crop not in CROP_IDX and crop not in V1_CROPS:
            crop = None
        d = decide(arr, crop)
        if d.get("ask_crop"):
            return jsonify({"ask_crop": True, "options": [crop_label(c) for c in d["options"]],
                            "all": [crop_label(c) for c in sorted(set(CROP_IDX) | set(V1_CROPS))]})
        if d.get("reject"):
            return jsonify({"error_code": "unclear", "confidence": f"{d['conf']:.1f}"})
        cls, conf = d["cls"], d["conf"]
        info = get_info(cls)
        info["class_name"] = cls
        info["confidence"] = f"{conf:.2f}%"
        info["model_used"] = d["used"]
        info["crop_confirmed"] = bool(crop)
        info["low_conf"] = conf < CONF_OK
        info["top3"] = []
        for c, pr in d["items"]:
            g = get_info(c)
            info["top3"].append({"plant": g["plant_name"], "disease": g["disease_name"],
                                 "plant_hi": g.get("plant_name_hi", g["plant_name"]),
                                 "disease_hi": g.get("disease_name_hi", g["disease_name"]),
                                 "pct": round(pr * 100, 1)})
        info["heatmap"] = heatmap_b64(arr, d["cam"][1], d["cam"][0])
        info["advice_en"] = offline_advice(info, "en")
        info["advice_hi"] = offline_advice(info, "hi")
        u = current_user()
        image = save_image(raw, "scans") if u else None
        place = (request.form.get("place") or "")[:80]
        info["scan_id"] = db.add_scan(u["id"] if u else None, cls, info["plant_name"], info["disease_name"], conf,
                                      request.form.get("lat", type=float), request.form.get("lon", type=float),
                                      place, json.dumps(info["top3"]), image)
        info["saved"] = bool(u)
        info["f1"] = RELIABILITY["f1"].get(cls) if d["used"] == "v2" else None      # report v2 model ki hai
        return jsonify(info)
    except Exception as e:
        print("Predict error:", e)
        return jsonify({"error_code": "server"})

@app.route("/advice", methods=["POST"])
def advice():
    """Diagnosis turant dikhta hai; AI salah yahan alag se (background me) aati hai."""
    d = request.get_json(silent=True) or {}
    cls = d.get("className")
    if cls not in class_names.values():
        return jsonify({"text": "", "source": "none"})
    lang, info = L(d), get_info(cls)
    ask = "Reply in simple Hindi (Devanagari)." if lang == "hi" else "Reply in English."
    text = gemini(f"Act as an expert agronomist. A farmer's {info['plant_name']} crop has "
                  f"'{info['disease_name']}'. Give 2-3 sentences of practical advice. {ask}", timeout=20)
    if text:
        u = current_user()
        try:
            sid = int(d.get("scanId") or 0)
        except (TypeError, ValueError):
            sid = 0
        s = db.get_scan(sid) if (u and sid) else None
        if s and s["user_id"] == u["id"]:
            db.set_advice(sid, lang, text)
        return jsonify({"text": text, "source": "ai"})
    return jsonify({"text": offline_advice(info, lang), "source": "offline"})

@app.route("/search", methods=["POST"])
def search():
    d = request.get_json(silent=True) or {}
    lang, query = L(d), (d.get("query") or "").strip()
    if not query:
        return jsonify({"answer": "", "source": "none", "matches": []})
    q = query.lower()
    for h, e in HI_SYN.items():
        if h in q:
            q += " " + e
    words = []
    for w in re.findall(r"[a-z]+|[\u0900-\u097F]+", q):
        if w in STOP or (w.isascii() and len(w) < 3):
            continue
        words.append(w[:-1] if w.isascii() and len(w) > 4 and w.endswith("s") else w)
    matches = []
    for c in class_names.values():
        g = get_info(c)
        hay = f"{g['plant_name']} {g['disease_name']} {c} {g.get('plant_name_hi','')} {g.get('disease_name_hi','')}".lower()
        if any(w in hay for w in words):
            matches.append({"plant": g["plant_name"], "disease": g["disease_name"], "remedy": g["home_remedy"],
                            "plant_hi": g.get("plant_name_hi", g["plant_name"]),
                            "disease_hi": g.get("disease_name_hi", g["disease_name"])})
    ask = ("Reply in simple Hindi (Devanagari)." if lang == "hi" else "Reply in English.")
    ans = gemini(f"Act as an expert Indian agronomist. A farmer asks: '{query}'. Answer practically in 2-3 sentences. {ask}", timeout=15)
    if ans:
        return jsonify({"answer": ans, "source": "ai", "matches": matches[:6]})
    for keys, en, hi in TIPS:
        if any(k in q for k in keys):
            return jsonify({"answer": hi if lang == "hi" else en, "source": "offline", "matches": matches[:6]})
    default = ("सही सलाह के लिए प्रभावित पत्ते की फोटो स्कैन बटन से लें।" if lang == "hi"
               else "For an accurate answer, scan a photo of the affected leaf using the scan button.")
    return jsonify({"answer": default, "source": "offline", "matches": matches[:6]})

# ---------------- Auth, history, feedback ----------------
ADMIN_EMAILS = [e.strip().lower() for e in os.environ.get("ADMIN_EMAILS", "").split(",") if e.strip()]

def current_user():
    uid = session.get("uid")
    return db.get_user(uid) if uid else None

def save_image(img, sub):
    folder = os.path.join(BASE, "static", "uploads", sub)
    os.makedirs(folder, exist_ok=True)
    name = uuid.uuid4().hex + ".jpg"
    im = img.copy()
    im.thumbnail((900, 900))
    im.save(os.path.join(folder, name), "JPEG", quality=85)
    return f"uploads/{sub}/{name}"

@app.route("/auth/google", methods=["POST"])
def auth_google():
    cred = (request.get_json(silent=True) or {}).get("credential", "")
    cid = os.environ.get("GOOGLE_CLIENT_ID", "")
    try:
        r = requests.get("https://oauth2.googleapis.com/tokeninfo", params={"id_token": cred}, timeout=8)
        j = r.json()
        ok = (r.status_code == 200 and cid and j.get("aud") == cid and str(j.get("email_verified")).lower() == "true"
              and j.get("iss") in ("accounts.google.com", "https://accounts.google.com"))
        if not ok:
            print("Google token rejected:", j.get("error_description") or j.get("aud"))
            return jsonify({"ok": False}), 401
        session["uid"] = db.upsert_user(j["sub"], j.get("email", ""), j.get("name", ""), j.get("picture", ""))
        return jsonify({"ok": True})
    except Exception as e:
        print("Auth error:", e)
        return jsonify({"ok": False}), 500

@app.route("/auth/logout", methods=["POST"])
def auth_logout():
    session.clear()
    return jsonify({"ok": True})

@app.route("/api/me")
def api_me():
    u = current_user()
    return jsonify({"logged_in": bool(u), "name": u["name"] if u else "", "email": u["email"] if u else "",
                    "picture": u["picture"] if u else "", "client_id": os.environ.get("GOOGLE_CLIENT_ID", ""),
                    "is_admin": bool(u and u["email"].lower() in ADMIN_EMAILS)})

@app.route("/history")
def history_page():
    return render_template("history.html")

@app.route("/report/<int:sid>")
def report_page(sid):
    return render_template("report.html", sid=sid)

@app.route("/api/history")
def api_history():
    u = current_user()
    if not u:
        return jsonify([]), 401
    out = []
    for s in db.user_scans(u["id"]):
        g = get_info(s["class_name"])
        out.append({"id": s["id"], "plant": g["plant_name"], "plant_hi": g.get("plant_name_hi", g["plant_name"]),
                    "disease": g["disease_name"], "disease_hi": g.get("disease_name_hi", g["disease_name"]),
                    "confidence": s["confidence"], "place": s["place"], "created": s["created"],
                    "image": "/static/" + s["image"] if s["image"] else ""})
    return jsonify(out)

@app.route("/api/report/<int:sid>")
def api_report(sid):
    u, s = current_user(), db.get_scan(sid)
    if not u or not s or s["user_id"] != u["id"]:
        return jsonify({"error": "not_found"}), 404
    g = get_info(s["class_name"])
    g.update(confidence=s["confidence"], place=s["place"], created=s["created"],
             image="/static/" + s["image"] if s["image"] else "", top3=json.loads(s["top3"] or "[]"),
             advice_en=s["advice_en"] or offline_advice(g, "en"), advice_hi=s["advice_hi"] or offline_advice(g, "hi"))
    return jsonify(g)

@app.route("/api/scan/<int:sid>", methods=["DELETE"])
def api_delete_scan(sid):
    u = current_user()
    if not u:
        return jsonify({"ok": False}), 401
    path = db.delete_scan(sid, u["id"])
    if path:
        try:
            os.remove(os.path.join(BASE, "static", path))
        except OSError:
            pass
    return jsonify({"ok": path is not None})

@app.route("/api/feedback", methods=["POST"])
def api_feedback():
    cls = request.form.get("class_name", "")
    if cls not in class_names.values():
        return jsonify({"ok": False}), 400
    helpful = request.form.get("helpful") == "yes"
    img = None
    f = request.files.get("file")
    if not helpful and f:
        try:
            img = save_image(Image.open(f).convert("RGB"), "feedback")
        except Exception as e:
            print("Feedback image error:", e)
    u = current_user()
    db.add_feedback(u["id"] if u else None, request.form.get("scan_id", type=int), cls,
                    request.form.get("confidence", type=float), helpful, (request.form.get("note") or "")[:200], img)
    return jsonify({"ok": True})

def offline_reply(q, lang):
    ql = q.lower()
    for keys, en, hi in TIPS:
        if any(k in ql for k in keys):
            return hi if lang == "hi" else en
    for h, e in HI_SYN.items():
        if h in ql:
            ql += " " + e
    words = [w for w in re.findall(r"[a-z]+|[\u0900-\u097F]+", ql) if w not in STOP and (not w.isascii() or len(w) > 2)]
    best, top = None, 0
    for c in class_names.values():
        if "healthy" in c.lower():
            continue
        g = get_info(c)
        hay = f"{g['plant_name']} {g['disease_name']} {g.get('plant_name_hi', '')} {g.get('disease_name_hi', '')}".lower()
        score = sum(1 for w in set(words) if w in hay)
        if score > top:
            best, top = g, score
    if best:
        g = best
        if lang == "hi":
            return f"{g.get('plant_name_hi', g['plant_name'])} - {g.get('disease_name_hi', g['disease_name'])}: {g.get('home_remedy_hi', g['home_remedy'])}"
        return f"{g['plant_name']} - {g['disease_name']}: {g['home_remedy']}"
    return ("अभी AI उपलब्ध नहीं है। सही सलाह के लिए प्रभावित पत्ते की फोटो स्कैन करें।" if lang == "hi"
            else "The AI is not available right now. For accurate advice, scan a photo of the affected leaf.")

@app.route("/chat", methods=["POST"])
def chat():
    d = request.get_json(silent=True) or {}
    lang = L(d)
    msgs = [m for m in (d.get("messages") or [])[-8:] if isinstance(m, dict) and m.get("text")]
    if not msgs or msgs[-1].get("role") != "user":
        return jsonify({"text": "", "source": "none"})
    ctx = ""
    if d.get("cls") in class_names.values():
        g = get_info(d["cls"])
        ctx = f"The farmer just scanned a leaf and the app found: {g['plant_name']} - {g['disease_name']}. "
    convo = "\n".join(("Farmer: " if m.get("role") == "user" else "Assistant: ") + str(m["text"])[:500] for m in msgs)
    ask = "Reply in simple Hindi (Devanagari)." if lang == "hi" else "Reply in simple English."
    text = gemini("You are a friendly expert Indian agronomist inside a crop disease detection app. " + ctx +
                  "Answer practically in 3 to 5 short sentences without markdown. If the question is not about farming, politely say you can only help with farming. "
                  + ask + "\n\nConversation:\n" + convo + "\nAssistant:", timeout=20)
    if text:
        return jsonify({"text": text, "source": "ai"})
    return jsonify({"text": offline_reply(str(msgs[-1]["text"])[:500], lang), "source": "offline"})

# ---------------- Community ----------------
def post_json(p, full=False):
    d = {"id": p["id"], "title": p["title"], "crop": p["crop"], "created": p["created"],
         "author": (p["name"] or "").split(" ")[0] or "User", "expert": bool(p.get("is_expert")),
         "image": "/static/" + p["image"] if p["image"] else "", "n": p.get("n", 0), "place": p.get("place") or ""}
    if full:
        d["body"] = p["body"]
    else:
        d["snippet"] = (p["body"] or "")[:140]
    return d

@app.route("/community")
def community_page():
    return render_template("community.html")

@app.route("/community/<int:pid>")
def post_page(pid):
    return render_template("post.html", pid=pid)

@app.route("/api/posts")
def api_posts():
    rows = db.list_posts(request.args.get("crop", ""), request.args.get("q", "").strip()[:60], min(request.args.get("limit", 30, type=int), 50))
    return jsonify([post_json(p) for p in rows])

@app.route("/api/posts", methods=["POST"])
def api_new_post():
    u = current_user()
    if not u:
        return jsonify({"ok": False, "error": "login"}), 401
    title, body = (request.form.get("title") or "").strip()[:120], (request.form.get("body") or "").strip()[:2000]
    crop = request.form.get("crop", "")
    place = (request.form.get("place") or "").strip()[:80]
    if not title or not body or not place:
        return jsonify({"ok": False, "error": "empty"}), 400
    if crop and crop not in {get_info(c)["plant_name"] for c in class_names.values()}:
        crop = ""
    img = None
    f = request.files.get("file")
    if f and f.filename:
        try:
            img = save_image(Image.open(f).convert("RGB"), "posts")
        except Exception:
            pass
    return jsonify({"ok": True, "id": db.add_post(u["id"], title, body, crop, img, place)})

@app.route("/api/posts/<int:pid>")
def api_post(pid):
    p = db.get_post(pid)
    if not p:
        return jsonify({"error": "not_found"}), 404
    u = current_user()
    d = post_json(p, full=True)
    d["mine"] = bool(u and u["id"] == p["user_id"])
    d["comments"] = [{"id": c["id"], "body": c["body"], "created": c["created"], "author": (c["name"] or "").split(" ")[0] or "User",
                      "expert": bool(c["is_expert"]), "mine": bool(u and u["id"] == c["user_id"])} for c in db.post_comments(pid)]
    return jsonify(d)

@app.route("/api/posts/<int:pid>", methods=["DELETE"])
def api_del_post(pid):
    u = current_user()
    img = db.delete_post(pid, u["id"]) if u else None
    if img:
        try:
            os.remove(os.path.join(BASE, "static", img))
        except OSError:
            pass
    return jsonify({"ok": img is not None})

@app.route("/api/posts/<int:pid>/comments", methods=["POST"])
def api_comment(pid):
    u = current_user()
    if not u:
        return jsonify({"ok": False, "error": "login"}), 401
    body = ((request.get_json(silent=True) or {}).get("body") or "").strip()[:1000]
    if not body or not db.get_post(pid):
        return jsonify({"ok": False}), 400
    db.add_comment(pid, u["id"], body)
    return jsonify({"ok": True})

@app.route("/api/comments/<int:cid>", methods=["DELETE"])
def api_del_comment(cid):
    u = current_user()
    return jsonify({"ok": bool(u and db.delete_comment(cid, u["id"]))})

# ---------------- Calculator ----------------
@app.route("/calculator")
def calculator_page():
    return render_template("calculator.html")

@app.route("/api/calc/options")
def api_calc_options():
    crops = {}
    for cls in class_names.values():
        g = get_info(cls)
        n = g["plant_name"]
        c = crops.setdefault(n, {"key": n, "name": n, "name_hi": g.get("plant_name_hi", n), "emoji": CROP_META.get(n, ("🌱",))[0],
                                 "woody": n in calc.WOODY, "ppa": calc.default_ppa(n), "nutrition": n in calc.NPK, "conditions": []})
        if "healthy" not in cls.lower():
            c["conditions"].append({"cls": cls, "name": g["disease_name"], "name_hi": g.get("disease_name_hi", g["disease_name"])})
    return jsonify(sorted(crops.values(), key=lambda c: c["name"]))

@app.route("/api/calc", methods=["POST"])
def api_calc():
    d = request.get_json(silent=True) or {}
    try:
        crop, cls, stage = d.get("crop", ""), d.get("cls", ""), d.get("stage", "medium")
        if crop not in {get_info(c)["plant_name"] for c in class_names.values()}:
            return jsonify({"error": "crop"}), 400
        if cls and (cls not in class_names.values() or get_info(cls)["plant_name"] != crop):
            return jsonify({"error": "condition"}), 400
        ppa = float(d.get("ppa") or 0) or calc.default_ppa(crop)
        if d.get("mode") == "area":
            factor = {"acre": 1.0, "hectare": calc.ACRE_PER_HA, "bigha": float(d.get("bigha") or 0.25)}.get(d.get("unit"), 1.0)
            if not ppa:
                return jsonify({"error": "ppa"}), 400
            plants = float(d.get("area") or 0) * factor * ppa
        else:
            plants = float(d.get("plants") or 0)
        if not (0 < plants <= 5_000_000):
            return jsonify({"error": "qty"}), 400
        return jsonify(calc.compute(crop, cls, stage, round(plants), ppa if d.get("ppa") else None))
    except (TypeError, ValueError):
        return jsonify({"error": "qty"}), 400

CROP_CAT = {"Tomato": "veg", "Potato": "veg", "Pepper, bell": "veg", "Squash": "veg", "Corn (maize)": "grain", "Soybean": "grain",
            "Apple": "fruit", "Blueberry": "fruit", "Cherry": "fruit", "Grape": "fruit", "Orange": "fruit", "Peach": "fruit",
            "Raspberry": "fruit", "Strawberry": "fruit"}

@app.route("/crops")
def crops_page():
    return redirect("/")

CROP_META = {  # emoji, needs cool/hill climate, planting season (en), planting season (hi)
    "Tomato": ("🍅", False, "Jun–Jul and Oct–Nov (Jan–Feb in mild regions)", "जून–जुलाई और अक्टूबर–नवंबर (हल्के मौसम वाले क्षेत्रों में जनवरी–फरवरी)"),
    "Potato": ("🥔", False, "Oct–Nov (plains)", "अक्टूबर–नवंबर (मैदानी क्षेत्र)"),
    "Corn (maize)": ("🌽", False, "Jun–Jul with the monsoon; Oct–Nov and Jan–Feb in some regions", "जून–जुलाई मानसून के साथ; कुछ क्षेत्रों में अक्टूबर–नवंबर और जनवरी–फरवरी"),
    "Pepper, bell": ("🫑", False, "Sep–Oct, also Jun–Jul and Feb–Mar", "सितंबर–अक्टूबर, साथ ही जून–जुलाई और फरवरी–मार्च"),
    "Soybean": ("🫘", False, "Jun–Jul, with the monsoon", "जून–जुलाई, मानसून के साथ"),
    "Strawberry": ("🍓", False, "Sep–Oct (plains); Feb–Mar (hills)", "सितंबर–अक्टूबर (मैदान); फरवरी–मार्च (पहाड़)"),
    "Squash": ("🎃", False, "Feb–Mar and Jun–Jul", "फरवरी–मार्च और जून–जुलाई"),
    "Grape": ("🍇", False, "Jan–Feb", "जनवरी–फरवरी"),
    "Orange": ("🍊", False, "Jul–Aug and Feb–Mar", "जुलाई–अगस्त और फरवरी–मार्च"),
    "Peach": ("🍑", True, "Dec–Jan (dormant season)", "दिसंबर–जनवरी (सुषुप्त अवस्था में)"),
    "Apple": ("🍎", True, "Dec–Feb (dormant season, hills)", "दिसंबर–फरवरी (सुषुप्त अवस्था, पहाड़ी क्षेत्र)"),
    "Cherry": ("🍒", True, "Dec–Feb (dormant season, hills)", "दिसंबर–फरवरी (सुषुप्त अवस्था, पहाड़ी क्षेत्र)"),
    "Blueberry": ("🫐", True, "Feb–Mar (cool climate, acidic soil)", "फरवरी–मार्च (ठंडी जलवायु, अम्लीय मिट्टी)"),
    "Raspberry": ("🌱", True, "Dec–Feb (dormant season)", "दिसंबर–फरवरी (सुषुप्त अवस्था)"),
}

CROP_META.update(new_crops.META)
CROP_CAT.update(new_crops.CAT)

@app.route("/weather")
def weather_page():
    return render_template("weather.html", lat=LAT, lon=LON, city=CITY)

@app.route("/crop/<path:key>")
def crop_page(key):
    return render_template("crop.html", key=key)

@app.route("/api/crops")
def api_crops():
    crops = {}
    for cls in class_names.values():
        g = get_info(cls)
        n = g["plant_name"]
        c = crops.setdefault(n, {"key": n, "name": n, "name_hi": g.get("plant_name_hi", n),
                                 "care": g["daily_need"], "care_hi": g.get("daily_need_hi", g["daily_need"]), "diseases": []})
        if "healthy" not in cls.lower():
            c["diseases"].append({"name": g["disease_name"], "name_hi": g.get("disease_name_hi", g["disease_name"]),
                                  "remedy": g["home_remedy"], "remedy_hi": g.get("home_remedy_hi", g["home_remedy"]),
                                  "medicine": g["shop_medicine"], "medicine_hi": g.get("shop_medicine_hi", g["shop_medicine"]), "cls": cls, **disease_guide.guide(cls)})
    out = []
    for n, c in sorted(crops.items()):
        emoji, cool, se, sh = CROP_META.get(n, ("🌱", False, "", ""))
        c.update(emoji=emoji, cool=cool, season=se, season_hi=sh, cat=CROP_CAT.get(n, "other"))
        x = crop_extra.EXTRA.get(n)
        if x:
            c.update(soil=x[0], soil_hi=x[1], spacing=x[2], spacing_hi=x[3], days=x[4], days_hi=x[5])
        out.append(c)
    return jsonify(out)

if __name__ == "__main__":
    app.run(debug=True, port=5001)