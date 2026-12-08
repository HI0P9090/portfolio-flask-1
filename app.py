import re

from flask import Flask, flash, redirect, render_template, url_for
from markupsafe import Markup, escape

import config
import store
from admin import bp as admin_bp

app = Flask(__name__)
app.config.update(
    SECRET_KEY=config.SECRET_KEY,
    ADMIN_PASSWORD=config.ADMIN_PASSWORD,
    MAX_CONTENT_LENGTH=8 * 1024 * 1024,  # biggest upload accepted: 8 MB
    SESSION_COOKIE_SAMESITE="Lax",
)

slug = config.ADMIN_SLUG.strip("/")
assert slug and slug != "static", "Set ADMIN_SLUG in config.py to a hard-to-guess word."
app.register_blueprint(admin_bp, url_prefix=f"/{slug}")

NAV = [
    {"href": "#about", "label": "About"},
    {"href": "#skills", "label": "Skills & Cert"},
    {"href": "#projects", "label": "Projects"},
    {"href": "#contacts", "label": "Contacts"},
]


@app.template_filter("rich")
def rich(text):
    """Escape the text, then turn **word** into bold."""
    safe = str(escape(text))
    return Markup(re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", safe))


@app.errorhandler(413)
def too_large(_err):
    flash("That file is too big (8 MB max).", "error")
    return redirect(url_for("admin.dashboard"))


@app.route("/")
def index():
    content = store.load()
    return render_template(
        "index.html",
        about=content["about"],
        nav=NAV,
        skills=content["skills"],
        certificates=content["certificates"],
        projects=content["projects"],
        contact=content["contact"],
    )


if __name__ == "__main__":
    print(f"\n  Public site : http://127.0.0.1:5000/")
    print(f"  Admin side  : http://127.0.0.1:5000/{slug}/\n")
    app.run(debug=True)
