import sqlite3
from typing import Optional
from pathlib import Path

from flask import Flask, g, request, session

from app.auth import auth_bp
from app.views import main_bp
from core.db import get_connection, init_database
from core.i18n import normalize_lang, translate
from core.repository import get_overview_stats
from core.settings import load_settings


def create_app(config_path: Optional[str] = None) -> Flask:
    settings = load_settings(config_path)
    init_database(settings["database_path"])

    project_root = Path(__file__).resolve().parent.parent
    app = Flask(
        __name__,
        template_folder=str(project_root / "web" / "templates"),
        static_folder=str(project_root / "web" / "static"),
    )
    app.config["SECRET_KEY"] = settings["auth"]["secret_key"]
    app.config["SETTINGS"] = settings
    app.config["APP_HOST"] = settings.get("app_host", "127.0.0.1")
    app.config["APP_PORT"] = int(settings.get("app_port", 18080))

    @app.before_request
    def open_db() -> None:
        g.current_lang = normalize_lang(session.get("lang"))
        g.db = get_connection(app.config["SETTINGS"]["database_path"])

    @app.teardown_appcontext
    def close_db(exception: Optional[Exception]) -> None:
        db = g.pop("db", None)
        if db is not None:
            try:
                db.close()
            except sqlite3.Error as exc:
                app.logger.warning("关闭数据库连接失败: %s", exc)

    @app.context_processor
    def inject_i18n():
        current_lang = getattr(g, "current_lang", normalize_lang(session.get("lang")))
        nav_counts = {"video_scanned": 0, "issue_open": 0}
        if session.get("authenticated") and hasattr(g, "db"):
            stats = get_overview_stats(g.db)
            nav_counts = {
                "video_scanned": int(stats.get("video_scanned", 0)),
                "issue_open": int(stats.get("issue_open", 0)),
            }

        def t(key: str, default: Optional[str] = None, **kwargs) -> str:
            return translate(current_lang, key, default=default, **kwargs)

        def status_text(value: str) -> str:
            return t(f"status.{value}", default=value)

        def issue_type_text(value: str) -> str:
            return t(f"issue_type.{value}", default=value)

        def job_type_text(value: str) -> str:
            return t(f"job_type.{value}", default=value)

        def file_type_text(value: str) -> str:
            return t(f"file_type.{value}", default=value)

        def format_bytes(value: int | None) -> str:
            size = int(value or 0)
            units = ["B", "KB", "MB", "GB", "TB"]
            amount = float(size)
            unit_index = 0
            while amount >= 1024 and unit_index < len(units) - 1:
                amount /= 1024
                unit_index += 1
            if unit_index == 0:
                return f"{int(amount)} {units[unit_index]}"
            return f"{amount:.1f} {units[unit_index]}"

        def status_meta(value: str):
            icon_map = {
                "scanned": "◌",
                "open": "◌",
                "approved": "✓",
                "success": "✓",
                "ignored": "⊝",
                "archived": "▣",
                "deleted": "▣",
                "approved_delete": "△",
                "failed": "!",
                "partial_failed": "⚠",
                "": "•",
            }
            theme_map = {
                "scanned": "pending",
                "open": "pending",
                "approved": "approved",
                "success": "approved",
                "ignored": "ignored",
                "archived": "archived",
                "deleted": "archived",
                "approved_delete": "warning",
                "failed": "failed",
                "partial_failed": "warning",
                "": "neutral",
            }
            return {
                "value": value,
                "label": status_text(value) if value else t("filter.all"),
                "icon": icon_map.get(value, "•"),
                "theme": theme_map.get(value, "neutral"),
            }

        return {
            "t": t,
            "current_lang": current_lang,
            "status_text": status_text,
            "status_meta": status_meta,
            "issue_type_text": issue_type_text,
            "job_type_text": job_type_text,
            "file_type_text": file_type_text,
            "format_bytes": format_bytes,
            "request_path": request.full_path.rstrip("?"),
            "nav_counts": nav_counts,
        }

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    return app
