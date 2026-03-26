from flask import Blueprint, current_app, flash, redirect, render_template, request, session, url_for

from core.i18n import normalize_lang, translate
from core.security import verify_password


auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        password = request.form.get("password", "")
        stored_hash = current_app.config["SETTINGS"]["auth"]["password_hash"]
        if verify_password(password, stored_hash):
            session["authenticated"] = True
            return redirect(url_for("main.dashboard"))
        flash(translate(normalize_lang(session.get("lang")), "flash.invalid_password"), "danger")
    return render_template("login.html")


@auth_bp.route("/logout", methods=["POST"])
def logout():
    current_lang = session.get("lang")
    session.clear()
    if current_lang:
        session["lang"] = current_lang
    return redirect(url_for("auth.login"))


@auth_bp.route("/lang/<lang>")
def set_language(lang: str):
    session["lang"] = normalize_lang(lang)
    next_path = request.args.get("next", "")
    if next_path.startswith("/"):
        return redirect(next_path)
    if session.get("authenticated"):
        return redirect(url_for("main.dashboard"))
    return redirect(url_for("auth.login"))
