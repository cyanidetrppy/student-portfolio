"""Portfolio with an admin page (Flask).

Run locally:   pip install -r requirements.txt  ->  python app.py
Public site:   http://127.0.0.1:5000/
Admin page:    http://127.0.0.1:5000/admin   (first password: admin123 -> change it after logging in)
"""
import io
import json
import os
import secrets
import time
import uuid
import zipfile
from functools import wraps

from flask import (Flask, abort, flash, redirect, render_template, request,
                   send_file, session, url_for)
from PIL import Image
from werkzeug.security import check_password_hash, generate_password_hash

BASE = os.path.dirname(os.path.abspath(__file__))
CONTENT_FILE = os.path.join(BASE, "content.json")
ADMIN_FILE = os.path.join(BASE, "admin.json")
KEY_FILE = os.path.join(BASE, "secret.key")
ASSETS = os.path.join(BASE, "static", "assets")
PAGES = [("index", "Home"), ("about", "About"), ("skills", "Skills"),
         ("projects", "Projects"), ("contact", "Contact")]
LEVELS = ["Beginner", "Intermediate", "Moderate", "Advanced", "Expert"]
ALLOWED_EXT = {".jpg", ".jpeg", ".png", ".webp", ".gif"}


def _secret_key():
    if os.environ.get("SECRET_KEY"):
        return os.environ["SECRET_KEY"]
    if not os.path.exists(KEY_FILE):
        with open(KEY_FILE, "w") as f:
            f.write(secrets.token_hex(32))
    return open(KEY_FILE).read().strip()


app = Flask(__name__)
app.secret_key = _secret_key()
app.config.update(MAX_CONTENT_LENGTH=25 * 1024 * 1024,
                  SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")


# ---------- storage ----------
def _write_json(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    os.replace(tmp, path)


def load_content():
    with open(CONTENT_FILE, encoding="utf-8") as f:
        return json.load(f)


def load_admin():
    if not os.path.exists(ADMIN_FILE):
        pw = os.environ.get("ADMIN_PASSWORD", "admin123")
        _write_json(ADMIN_FILE, {"hash": generate_password_hash(pw),
                                 "default": "ADMIN_PASSWORD" not in os.environ})
    with open(ADMIN_FILE) as f:
        return json.load(f)


def clean(value, limit):
    return (value or "").strip()[:limit]


def group_skills(data):
    groups = {}
    for s in data["skills"]:
        groups.setdefault(s["group"], {"title": s["group"], "skills": [], "notes": []})["skills"].append(s)
    for n in data["notes"]:
        groups.setdefault(n["group"], {"title": n["group"], "skills": [], "notes": []})["notes"].append(n["text"])
    return list(groups.values())


# ---------- public pages ----------
def render_public(page, export=False):
    if export:
        link = lambda p: "index.html" if p == "index" else p + ".html"
        asset = lambda f: "assets/" + f
        css = "style.css"
    else:
        link = lambda p: url_for("public", page=p)
        asset = lambda f: url_for("static", filename="assets/" + f)
        css = url_for("static", filename="style.css")
    data = load_content()
    labels = dict(PAGES)
    return render_template(page + ".html", link=link, asset=asset, css=css, nav=PAGES,
                           active=page, title=labels[page], site=data["site"], data=data,
                           groups=group_skills(data))


@app.route("/", defaults={"page": "index"})
@app.route("/<page>")
def public(page):
    if page not in dict(PAGES):
        abort(404)
    return render_public(page)


# ---------- admin helpers ----------
def csrf_token():
    if "csrf" not in session:
        session["csrf"] = secrets.token_hex(16)
    return session["csrf"]


app.jinja_env.globals["csrf_token"] = csrf_token


@app.before_request
def check_csrf():
    if request.method == "POST" and request.path.startswith("/admin"):
        if not secrets.compare_digest(request.form.get("csrf_token", ""), session.get("csrf", "x")):
            abort(400, "Invalid form token. Go back, refresh the page and try again.")


def login_required(fn):
    @wraps(fn)
    def wrapper(*a, **kw):
        if not session.get("admin"):
            return redirect(url_for("admin_login"))
        return fn(*a, **kw)
    return wrapper


def save_image(file_storage):
    """Validate and store an uploaded image. Returns the new file name or None."""
    if not file_storage or not file_storage.filename:
        return None
    if os.path.splitext(file_storage.filename)[1].lower() not in ALLOWED_EXT:
        raise ValueError("Only JPG, PNG, WEBP or GIF images are allowed.")
    try:
        img = Image.open(file_storage.stream)
        img.load()
    except Exception:
        raise ValueError("That file is not a valid image.")
    img.thumbnail((1600, 1600))
    name = uuid.uuid4().hex[:12] + ".jpg"
    os.makedirs(ASSETS, exist_ok=True)
    img.convert("RGB").save(os.path.join(ASSETS, name), quality=85, optimize=True)
    return name


_attempts = {}


# ---------- admin pages ----------
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    ip = request.remote_addr
    tries, first = _attempts.get(ip, (0, time.time()))
    if time.time() - first > 300:
        tries, first = 0, time.time()
    if request.method == "POST":
        if tries >= 5:
            flash("Too many attempts. Try again in 5 minutes.", "error")
        elif check_password_hash(load_admin()["hash"], request.form.get("password", "")):
            _attempts.pop(ip, None)
            session.clear()
            session["admin"] = True
            return redirect(url_for("admin_dashboard"))
        else:
            _attempts[ip] = (tries + 1, first)
            flash("Wrong password.", "error")
    return render_template("admin/login.html")


@app.route("/admin/logout", methods=["POST"])
def admin_logout():
    session.clear()
    return redirect(url_for("admin_login"))


@app.route("/admin")
@login_required
def admin_dashboard():
    d = load_content()
    return render_template("admin/dashboard.html", d=d, default_pw=load_admin().get("default"))


@app.route("/admin/about", methods=["GET", "POST"])
@login_required
def admin_about():
    d = load_content()
    if request.method == "POST":
        titles, texts = request.form.getlist("title"), request.form.getlist("text")
        d["about"] = [{"title": clean(t, 80), "text": clean(x, 600)}
                      for t, x in zip(titles, texts) if clean(t, 80)]
        _write_json(CONTENT_FILE, d)
        flash("About page saved.", "ok")
        return redirect(url_for("admin_about"))
    return render_template("admin/about.html", d=d)


@app.route("/admin/skills", methods=["GET", "POST"])
@login_required
def admin_skills():
    d = load_content()
    if request.method == "POST":
        f = request.form
        skills = []
        for g, n, l, p in zip(f.getlist("group"), f.getlist("name"), f.getlist("level"), f.getlist("percent")):
            if clean(n, 60):
                try:
                    pct = max(0, min(100, int(p)))
                except ValueError:
                    pct = 50
                skills.append({"group": clean(g, 60) or "Skills", "name": clean(n, 60),
                               "level": l if l in LEVELS else "Moderate", "percent": pct})
        notes = [{"group": clean(g, 60) or "Skills", "text": clean(t, 500)}
                 for g, t in zip(f.getlist("note_group"), f.getlist("note_text")) if clean(t, 500)]
        d["skills"], d["notes"] = skills, notes
        _write_json(CONTENT_FILE, d)
        flash("Skills page saved.", "ok")
        return redirect(url_for("admin_skills"))
    return render_template("admin/skills.html", d=d, levels=LEVELS)


@app.route("/admin/projects", methods=["GET", "POST"])
@login_required
def admin_projects():
    d = load_content()
    if request.method == "POST":
        f = request.form
        files = request.files.getlist("image_file")
        rows = list(zip(f.getlist("title"), f.getlist("purpose"), f.getlist("tools"),
                        f.getlist("contribution"), f.getlist("caption"), f.getlist("image_existing")))
        projects, errors = [], []
        for i, (t, pu, to, co, ca, im) in enumerate(rows):
            if not clean(t, 100):
                continue
            image = clean(im, 100)
            try:
                new = save_image(files[i]) if i < len(files) else None
                image = new or image
            except ValueError as e:
                errors.append(f"{clean(t, 100)}: {e}")
            projects.append({"title": clean(t, 100), "purpose": clean(pu, 400), "tools": clean(to, 300),
                             "contribution": clean(co, 600),
                             "caption": clean(ca, 100) or "Project showcase using VMware", "image": image})
        d["projects"] = projects
        _write_json(CONTENT_FILE, d)
        for e in errors:
            flash(e, "error")
        flash("Projects saved.", "ok")
        return redirect(url_for("admin_projects"))
    return render_template("admin/projects.html", d=d)


@app.route("/admin/password", methods=["GET", "POST"])
@login_required
def admin_password():
    if request.method == "POST":
        a = load_admin()
        new = request.form.get("new", "")
        if not check_password_hash(a["hash"], request.form.get("current", "")):
            flash("Current password is wrong.", "error")
        elif len(new) < 8:
            flash("New password must be at least 8 characters.", "error")
        elif new != request.form.get("confirm", ""):
            flash("New passwords do not match.", "error")
        else:
            _write_json(ADMIN_FILE, {"hash": generate_password_hash(new), "default": False})
            flash("Password changed.", "ok")
            return redirect(url_for("admin_dashboard"))
    return render_template("admin/password.html")


@app.route("/admin/export")
@login_required
def admin_export():
    """Download a static copy of the site (for GitHub Pages)."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        with app.test_request_context():
            for p, _ in PAGES:
                z.writestr("index.html" if p == "index" else p + ".html", render_public(p, export=True))
        z.write(os.path.join(BASE, "static", "style.css"), "style.css")
        for name in os.listdir(ASSETS):
            z.write(os.path.join(ASSETS, name), "assets/" + name)
    buf.seek(0)
    return send_file(buf, as_attachment=True, download_name="portfolio-static-site.zip",
                     mimetype="application/zip")


if __name__ == "__main__":
    app.run(debug=False)
