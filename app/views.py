import json
from pathlib import Path

from flask import Blueprint, current_app, g, redirect, render_template, request, session, url_for, flash

from core.i18n import translate
from core.repository import (
    bulk_delete_issues,
    bulk_delete_jobs,
    bulk_delete_videos,
    bulk_update_issues,
    bulk_update_videos,
    get_overview_stats,
    list_jobs,
    list_video_files,
    list_issues,
    list_recent_jobs,
    list_videos,
)


main_bp = Blueprint("main", __name__)
VIDEO_STATUS_BUTTONS = [
    ("", "filter.all"),
    ("scanned", "status.scanned"),
    ("approved", "status.approved"),
    ("ignored", "status.ignored"),
    ("archived", "status.archived"),
    ("failed", "status.failed"),
]
ISSUE_STATUS_BUTTONS = [
    ("", "filter.all"),
    ("open", "status.open"),
    ("approved_delete", "status.approved_delete"),
    ("ignored", "status.ignored"),
    ("deleted", "status.deleted"),
    ("failed", "status.failed"),
]
JOB_STATUS_BUTTONS = [
    ("", "filter.all"),
    ("success", "status.success"),
    ("partial_failed", "status.partial_failed"),
    ("failed", "status.failed"),
]


def release_request_db() -> None:
    db = g.pop("db", None)
    if db is not None:
        try:
            db.close()
        except Exception as exc:  # noqa: BLE001
            current_app.logger.warning("提前关闭数据库连接失败: %s", exc)


def build_display_path(file_path: str, topic_dir: str) -> str:
    file_obj = Path(file_path)
    if topic_dir:
        try:
            return str(file_obj.relative_to(Path(topic_dir))).replace("\\", "/")
        except ValueError:
            pass
    return str(file_obj)


def ui_text(key: str, default: str | None = None, **kwargs) -> str:
    return translate(getattr(g, "current_lang", session.get("lang")), key, default=default, **kwargs)


@main_bp.before_request
def require_login():
    if request.endpoint in ("auth.login", "static"):
        return None
    if not session.get("authenticated"):
        return redirect(url_for("auth.login"))
    return None


@main_bp.route("/")
def dashboard():
    stats = get_overview_stats(g.db)
    jobs = list_recent_jobs(g.db, limit=8)
    parsed_jobs = []
    for row in jobs:
        item = dict(row)
        item["summary"] = json.loads(item["summary_json"])
        parsed_jobs.append(item)
    return render_template("dashboard.html", stats=stats, jobs=parsed_jobs)


@main_bp.route("/videos")
def videos():
    status = request.args.get("status") or None
    search = (request.args.get("search") or "").strip()
    rows = [dict(row) for row in list_videos(g.db, status=status, search=search or None)]
    file_map = list_video_files(g.db, [int(row["id"]) for row in rows])
    for row in rows:
        grouped_files = []
        grouped_data = {}
        for file_row in file_map.get(int(row["id"]), []):
            file_type = file_row["file_type"]
            if file_type not in grouped_data:
                grouped_data[file_type] = {
                    "type": file_type,
                    "label_key": f"file_type.{file_type}",
                    "items": [],
                }
                grouped_files.append(grouped_data[file_type])
            grouped_data[file_type]["items"].append(
                {
                    "display_path": build_display_path(file_row["file_path"], row.get("topic_dir", "")),
                    "full_path": file_row["file_path"],
                    "size_bytes": int(file_row["size_bytes"]),
                }
            )
        row["matched_files"] = grouped_files
    return render_template(
        "videos.html",
        videos=rows,
        current_status=status,
        current_search=search,
        status_buttons=VIDEO_STATUS_BUTTONS,
    )


@main_bp.route("/videos/status", methods=["POST"])
def update_videos():
    video_ids = [int(item) for item in request.form.getlist("video_ids") if item]
    target_status = request.form.get("target_status", "scanned")
    current_status = request.form.get("current_status") or None
    current_search = (request.form.get("current_search") or "").strip() or None
    count = bulk_update_videos(g.db, video_ids, target_status)
    release_request_db()
    flash(ui_text("flash.videos_status_updated", count=count, status_label=ui_text(f"status.{target_status}", default=target_status)), "success")
    return redirect(url_for("main.videos", status=current_status, search=current_search), code=303)


@main_bp.route("/videos/delete", methods=["POST"])
def delete_videos():
    video_ids = [int(item) for item in request.form.getlist("video_ids") if item]
    current_status = request.form.get("current_status") or None
    current_search = (request.form.get("current_search") or "").strip() or None
    count = bulk_delete_videos(g.db, video_ids)
    release_request_db()
    flash(ui_text("flash.videos_deleted", count=count), "success")
    return redirect(url_for("main.videos", status=current_status, search=current_search), code=303)


@main_bp.route("/issues")
def issues():
    issue_type = request.args.get("issue_type") or None
    status = request.args.get("status") or None
    search = (request.args.get("search") or "").strip()
    rows = [dict(row) for row in list_issues(g.db, issue_type=issue_type, status=status, search=search or None)]
    return render_template(
        "issues.html",
        issues=rows,
        current_issue_type=issue_type,
        current_status=status,
        current_search=search,
        status_buttons=ISSUE_STATUS_BUTTONS,
    )


@main_bp.route("/issues/status", methods=["POST"])
def update_issues():
    issue_ids = [int(item) for item in request.form.getlist("issue_ids") if item]
    target_status = request.form.get("target_status", "open")
    current_issue_type = request.form.get("current_issue_type") or None
    current_status = request.form.get("current_status") or None
    current_search = (request.form.get("current_search") or "").strip() or None
    count = bulk_update_issues(g.db, issue_ids, target_status)
    release_request_db()
    flash(ui_text("flash.issues_status_updated", count=count, status_label=ui_text(f"status.{target_status}", default=target_status)), "success")
    return redirect(url_for("main.issues", issue_type=current_issue_type, status=current_status, search=current_search), code=303)


@main_bp.route("/issues/delete", methods=["POST"])
def delete_issues():
    issue_ids = [int(item) for item in request.form.getlist("issue_ids") if item]
    current_issue_type = request.form.get("current_issue_type") or None
    current_status = request.form.get("current_status") or None
    current_search = (request.form.get("current_search") or "").strip() or None
    count = bulk_delete_issues(g.db, issue_ids)
    release_request_db()
    flash(ui_text("flash.issues_deleted", count=count), "success")
    return redirect(url_for("main.issues", issue_type=current_issue_type, status=current_status, search=current_search), code=303)


@main_bp.route("/jobs")
def jobs():
    rows = []
    status = request.args.get("status") or None
    search = (request.args.get("search") or "").strip()
    for row in list_jobs(g.db, status=status, search=search or None, limit=50):
        item = dict(row)
        item["summary"] = json.loads(item["summary_json"])
        rows.append(item)
    return render_template("jobs.html", jobs=rows, current_status=status, current_search=search, status_buttons=JOB_STATUS_BUTTONS)


@main_bp.route("/jobs/delete", methods=["POST"])
def delete_jobs():
    job_ids = [int(item) for item in request.form.getlist("job_ids") if item]
    current_status = request.form.get("current_status") or None
    current_search = (request.form.get("current_search") or "").strip() or None
    count = bulk_delete_jobs(g.db, job_ids)
    release_request_db()
    flash(ui_text("flash.jobs_deleted", count=count), "success")
    return redirect(url_for("main.jobs", status=current_status, search=current_search), code=303)
