"""The admin side. Only reachable at the secret link set in config.py."""
import hmac
import re
import secrets
import time
from pathlib import Path

from flask import (
    Blueprint, abort, current_app, flash, redirect, render_template,
    request, session, url_for,
)
from werkzeug.utils import secure_filename

import store

bp = Blueprint("admin", __name__)

UPLOAD_DIR = store.BASE_DIR / "static" / "uploads"
ALLOWED_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp"}



# Helpers

def password_enabled():
    return bool(current_app.config.get("ADMIN_PASSWORD"))


def back(anchor):
    return redirect(url_for("admin.dashboard") + "#" + anchor)


def clean(value, maxlen=200):
    return (value or "").strip()[:maxlen]


def clean_url(value):
    """Return a safe web address, "" for blank, or None if it isn't acceptable."""
    value = clean(value, 500)
    if not value:
        return ""
    if re.match(r"^https?://", value, re.I):
        return value
    if re.match(r"^[a-z][a-z0-9+.\-]*:", value, re.I):  # javascript:, data:, ...
        return None
    return "https://" + value


def looks_like_image(head):
    return (
        head.startswith(b"\x89PNG\r\n\x1a\n")
        or head[:3] == b"\xff\xd8\xff"
        or head[:6] in (b"GIF87a", b"GIF89a")
        or (head[:4] == b"RIFF" and head[8:12] == b"WEBP")
    )


def save_image(file):
    """Save an uploaded picture. Returns 'uploads/<name>', or None if nothing was chosen."""
    if not file or not file.filename:
        return None
    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED_EXT:
        raise ValueError("Please choose a PNG, JPG, GIF or WEBP picture.")
    head = file.stream.read(16)
    file.stream.seek(0)
    if not looks_like_image(head):
        raise ValueError("That file doesn't look like a real picture.")
    stem = secure_filename(Path(file.filename).stem)[:40] or "image"
    name = f"{store.new_id()}-{stem}{ext}"
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    file.save(UPLOAD_DIR / name)
    return f"uploads/{name}"


def delete_image(rel_path):
    """Delete a picture, but only ones that were uploaded through the admin."""
    if not rel_path or not rel_path.startswith("uploads/"):
        return
    target = (store.BASE_DIR / "static" / rel_path).resolve()
    if UPLOAD_DIR.resolve() in target.parents and target.is_file():
        target.unlink()



# Access control + CSRF protection

@bp.before_request
def guard():
    session.setdefault("csrf", secrets.token_hex(16))
    if request.method == "POST":
        sent = request.form.get("csrf", "").encode()
        if not hmac.compare_digest(sent, session["csrf"].encode()):
            abort(400)
    if request.endpoint != "admin.login" and password_enabled() and not session.get("admin"):
        return redirect(url_for("admin.login"))


@bp.after_request
def no_cache_no_index(resp):
    resp.headers["Cache-Control"] = "no-store"
    resp.headers["X-Robots-Tag"] = "noindex, nofollow"
    resp.headers["Referrer-Policy"] = "no-referrer"
    return resp


@bp.context_processor
def inject_csrf():
    return {"csrf": session.get("csrf", "")}


@bp.route("/login", methods=["GET", "POST"])
def login():
    if not password_enabled():
        return redirect(url_for("admin.dashboard"))
    if request.method == "POST":
        sent = request.form.get("password", "").encode()
        real = current_app.config["ADMIN_PASSWORD"].encode()
        if hmac.compare_digest(sent, real):
            session.clear()
            session["csrf"] = secrets.token_hex(16)
            session["admin"] = True
            return redirect(url_for("admin.dashboard"))
        time.sleep(1)  # slows down password guessing
        flash("Wrong password.", "error")
    return render_template("admin/login.html")


@bp.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("admin.login") if password_enabled() else url_for("index"))



# Dashboard

@bp.get("/")
def dashboard():
    content = store.load()
    return render_template(
        "admin/dashboard.html",
        about=content["about"],
        skills=content["skills"],
        certs=content["certificates"],
        projects=content["projects"],
        contact=content["contact"],
        statuses=store.STATUSES,
        password_enabled=password_enabled(),
    )



# About

@bp.post("/about")
def about_save():
    f = request.form
    paragraphs = [clean(p, 3000) for p in f.getlist("paragraph")]

    removed = f.get("remove", "")
    if removed.isdigit() and int(removed) < len(paragraphs):
        del paragraphs[int(removed)]
        message = "Paragraph removed."
    else:
        message = "About section saved."

    if f.get("action") == "add":
        paragraphs.append("")  # a blank box to type in; blanks never show on the site
        message = "New paragraph box added. Type in it, then press Save."
    else:
        paragraphs = [p for p in paragraphs if p]

    with store.edit() as d:
        a = d["about"]
        a["greeting"] = clean(f.get("greeting"), 80)
        a["short_name"] = clean(f.get("short_name"), 60) or a["short_name"]
        a["full_name"] = clean(f.get("full_name"), 80) or a["full_name"]
        a["role"] = clean(f.get("role"), 100) or a["role"]
        a["tag"] = clean(f.get("tag"), 60) or a["tag"]
        a["paragraphs"] = paragraphs
    flash(message, "ok")
    return back("about")



# Skills

@bp.post("/skills/add")
def skill_add():
    name = clean(request.form.get("name"), 60)
    group = "more" if request.form.get("group") == "more" else "core"
    if not name:
        flash("Type a skill name first.", "error")
    else:
        with store.edit() as d:
            d["skills"].append({"id": store.new_id(), "name": name, "group": group})
        flash(f"Added skill: {name}", "ok")
    return back("skills")


@bp.post("/skills/<sid>/delete")
def skill_delete(sid):
    with store.edit() as d:
        d["skills"] = [s for s in d["skills"] if s["id"] != sid]
    flash("Skill removed.", "ok")
    return back("skills")



# Certificates

def _cert_fields():
    name = clean(request.form.get("name"), 100)
    status = request.form.get("status")
    if status not in store.STATUSES:
        status = "Completed"
    return name, status


@bp.post("/certs/add")
def cert_add():
    name, status = _cert_fields()
    if not name:
        flash("Give the certificate a name.", "error")
        return back("certs")
    try:
        img = save_image(request.files.get("image"))
    except ValueError as err:
        flash(str(err), "error")
        return back("certs")
    with store.edit() as d:
        d["certificates"].append(
            {"id": store.new_id(), "name": name, "status": status, "img": img or ""}
        )
    flash(f"Added certificate: {name}", "ok")
    return back("certs")


@bp.post("/certs/<cid>/save")
def cert_save(cid):
    name, status = _cert_fields()
    if not name:
        flash("A certificate needs a name.", "error")
        return back("certs")
    try:
        new_img = save_image(request.files.get("image"))
    except ValueError as err:
        flash(str(err), "error")
        return back("certs")
    old_img = None
    with store.edit() as d:
        cert = next((c for c in d["certificates"] if c["id"] == cid), None)
        if cert is None:
            abort(404)
        cert["name"], cert["status"] = name, status
        if new_img:
            old_img, cert["img"] = cert.get("img"), new_img
    if old_img:
        delete_image(old_img)
    flash("Certificate saved.", "ok")
    return back("certs")


@bp.post("/certs/<cid>/delete")
def cert_delete(cid):
    gone = None
    with store.edit() as d:
        gone = next((c for c in d["certificates"] if c["id"] == cid), None)
        d["certificates"] = [c for c in d["certificates"] if c["id"] != cid]
    if gone:
        delete_image(gone.get("img"))
    flash("Certificate removed.", "ok")
    return back("certs")



# Projects

def _project_fields():
    f = request.form
    stack = [clean(t, 30) for t in f.get("stack", "").split(",")]
    return {
        "tag": clean(f.get("tag"), 60),
        "title": clean(f.get("title"), 100),
        "description": clean(f.get("description"), 800),
        "stack": [t for t in stack if t][:12],
        "url": clean_url(f.get("url")),
    }


@bp.post("/projects/add")
def project_add():
    p = _project_fields()
    if not p["title"]:
        flash("Give the project a name.", "error")
        return back("projects")
    if p["url"] is None:
        flash("That project link isn't a valid web address.", "error")
        return back("projects")
    with store.edit() as d:
        if not p["tag"]:
            p["tag"] = f"{len(d['projects']) + 1:02d} // Project"
        d["projects"].append({"id": store.new_id(), **p})
    flash(f"Added project: {p['title']}", "ok")
    return back("projects")


@bp.post("/projects/<pid>/save")
def project_save(pid):
    p = _project_fields()
    if not p["title"]:
        flash("A project needs a name.", "error")
        return back("projects")
    if p["url"] is None:
        flash("That project link isn't a valid web address.", "error")
        return back("projects")
    with store.edit() as d:
        proj = next((x for x in d["projects"] if x["id"] == pid), None)
        if proj is None:
            abort(404)
        proj.update(p)
    flash("Project saved.", "ok")
    return back("projects")


@bp.post("/projects/<pid>/delete")
def project_delete(pid):
    with store.edit() as d:
        d["projects"] = [x for x in d["projects"] if x["id"] != pid]
    flash("Project removed.", "ok")
    return back("projects")



# Contact (email, phone, social links)

@bp.post("/contact")
def contact_save():
    f = request.form
    email = clean(f.get("email"), 120)
    phone = clean(f.get("phone"), 40)
    if email and not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        flash("That email address doesn't look right.", "error")
        return back("contact")
    try:
        with store.edit() as d:
            c = d["contact"]
            c["email"], c["phone"] = email, phone
            for s in c["socials"]:
                url = clean_url(f.get(f"url_{s['key']}"))
                if url is None:
                    raise ValueError(f"The {s['name']} link isn't a valid web address.")
                s["url"] = url
                s["label"] = clean(f.get(f"label_{s['key']}"), 60) or s["label"]
    except ValueError as err:
        flash(str(err), "error")
        return back("contact")
    flash("Contact details saved.", "ok")
    return back("contact")
