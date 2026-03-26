import json
import sqlite3
from collections import defaultdict
from typing import Dict, Iterable, List, Optional, Sequence


def now_iso() -> str:
    from datetime import datetime

    return datetime.now().astimezone().isoformat(timespec="seconds")


def create_job(conn: sqlite3.Connection, job_type: str, status: str = "running") -> int:
    started_at = now_iso()
    cursor = conn.execute(
        """
        INSERT INTO jobs (job_type, status, started_at, summary_json)
        VALUES (?, ?, ?, ?)
        """,
        (job_type, status, started_at, "{}"),
    )
    conn.commit()
    return int(cursor.lastrowid)


def finish_job(conn: sqlite3.Connection, job_id: int, status: str, summary: Dict[str, object]) -> None:
    conn.execute(
        """
        UPDATE jobs
        SET status = ?, finished_at = ?, summary_json = ?
        WHERE id = ?
        """,
        (status, now_iso(), json.dumps(summary, ensure_ascii=False), job_id),
    )
    conn.commit()


def add_job_item(conn: sqlite3.Connection, job_id: int, item_type: str, item_ref_id: Optional[int], status: str, message: str) -> None:
    conn.execute(
        """
        INSERT INTO job_items (job_id, item_type, item_ref_id, status, message, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (job_id, item_type, item_ref_id, status, message, now_iso()),
    )
    conn.commit()


def get_overview_stats(conn: sqlite3.Connection) -> Dict[str, int]:
    queries = {
        "video_scanned": "SELECT COUNT(*) FROM videos WHERE status = 'scanned' AND is_present = 1",
        "video_approved": "SELECT COUNT(*) FROM videos WHERE status = 'approved' AND is_present = 1",
        "video_archived": "SELECT COUNT(*) FROM videos WHERE status = 'archived'",
        "issue_open": "SELECT COUNT(*) FROM issues WHERE status = 'open' AND is_present = 1",
        "issue_psd_pending": "SELECT COUNT(*) FROM issues WHERE issue_type = 'psd' AND status = 'approved_delete' AND is_present = 1",
        "issue_anomaly_open": "SELECT COUNT(*) FROM issues WHERE issue_type = 'anomaly' AND is_present = 1",
        "job_failed": "SELECT COUNT(*) FROM jobs WHERE status IN ('failed', 'partial_failed')",
    }
    result: Dict[str, int] = {}
    for key, sql in queries.items():
        result[key] = int(conn.execute(sql).fetchone()[0])
    return result


def list_recent_jobs(conn: sqlite3.Connection, limit: int = 10) -> List[sqlite3.Row]:
    return conn.execute(
        """
        SELECT *
        FROM jobs
        ORDER BY id DESC
        LIMIT ?
        """,
        (limit,),
    ).fetchall()


def list_jobs(conn: sqlite3.Connection, status: Optional[str] = None, search: Optional[str] = None, limit: int = 50) -> List[sqlite3.Row]:
    sql = """
        SELECT *
        FROM jobs
        WHERE 1 = 1
    """
    params: List[object] = []
    if status:
        sql += " AND status = ?"
        params.append(status)
    if search:
        sql += " AND (CAST(id AS TEXT) LIKE ? OR job_type LIKE ? OR status LIKE ? OR summary_json LIKE ?)"
        keyword = f"%{search}%"
        params.extend([keyword, keyword, keyword, keyword])
    sql += " ORDER BY id DESC LIMIT ?"
    params.append(limit)
    return conn.execute(sql, params).fetchall()


def list_videos(conn: sqlite3.Connection, status: Optional[str] = None, search: Optional[str] = None) -> List[sqlite3.Row]:
    sql = """
        SELECT *
        FROM videos
        WHERE 1 = 1
    """
    params: List[object] = []
    if status:
        sql += " AND status = ?"
        params.append(status)
    if search:
        sql += " AND (video_name LIKE ? OR video_code LIKE ? OR topic_code LIKE ? OR topic_dir LIKE ? OR source_output LIKE ?)"
        keyword = f"%{search}%"
        params.extend([keyword, keyword, keyword, keyword, keyword])
    sql += " ORDER BY video_mtime DESC, id DESC"
    return conn.execute(sql, params).fetchall()


def list_video_files(conn: sqlite3.Connection, video_ids: Sequence[int]) -> Dict[int, List[sqlite3.Row]]:
    if not video_ids:
        return {}
    placeholders = ",".join(["?"] * len(video_ids))
    rows = conn.execute(
        f"""
        SELECT *
        FROM video_files
        WHERE video_id IN ({placeholders})
        ORDER BY
          CASE file_type
            WHEN 'output' THEN 1
            WHEN 'cover' THEN 2
            WHEN 'subtitle' THEN 3
            WHEN 'resource' THEN 4
            ELSE 5
          END,
          file_path ASC
        """,
        list(video_ids),
    ).fetchall()
    grouped: Dict[int, List[sqlite3.Row]] = defaultdict(list)
    for row in rows:
        grouped[int(row["video_id"])].append(row)
    return dict(grouped)


def list_issues(conn: sqlite3.Connection, issue_type: Optional[str] = None, status: Optional[str] = None,
                search: Optional[str] = None) -> List[sqlite3.Row]:
    sql = """
        SELECT issues.*, videos.video_name
        FROM issues
        LEFT JOIN videos ON videos.id = issues.related_video_id
        WHERE 1 = 1
    """
    params: List[object] = []
    if issue_type:
        sql += " AND issues.issue_type = ?"
        params.append(issue_type)
    if status:
        sql += " AND issues.status = ?"
        params.append(status)
    if search:
        sql += " AND (issues.path LIKE ? OR issues.message LIKE ? OR COALESCE(videos.video_name, '') LIKE ?)"
        keyword = f"%{search}%"
        params.extend([keyword, keyword, keyword])
    sql += " ORDER BY issues.id DESC"
    return conn.execute(sql, params).fetchall()


def bulk_update_videos(conn: sqlite3.Connection, video_ids: Sequence[int], status: str) -> int:
    if not video_ids:
        return 0
    placeholders = ",".join(["?"] * len(video_ids))
    params: List[object] = [status, now_iso(), *video_ids]
    conn.execute(
        f"""
        UPDATE videos
        SET status = ?, updated_at = ?
        WHERE id IN ({placeholders})
        """,
        params,
    )
    conn.commit()
    return len(video_ids)


def bulk_update_issues(conn: sqlite3.Connection, issue_ids: Sequence[int], status: str) -> int:
    if not issue_ids:
        return 0
    placeholders = ",".join(["?"] * len(issue_ids))
    params: List[object] = [status, now_iso(), now_iso(), *issue_ids]
    conn.execute(
        f"""
        UPDATE issues
        SET status = ?, updated_at = ?, last_action_at = ?
        WHERE id IN ({placeholders})
        """,
        params,
    )
    conn.commit()
    return len(issue_ids)


def bulk_delete_videos(conn: sqlite3.Connection, video_ids: Sequence[int]) -> int:
    if not video_ids:
        return 0
    placeholders = ",".join(["?"] * len(video_ids))
    conn.execute(f"DELETE FROM videos WHERE id IN ({placeholders})", list(video_ids))
    conn.commit()
    return len(video_ids)


def bulk_delete_issues(conn: sqlite3.Connection, issue_ids: Sequence[int]) -> int:
    if not issue_ids:
        return 0
    placeholders = ",".join(["?"] * len(issue_ids))
    conn.execute(f"DELETE FROM issues WHERE id IN ({placeholders})", list(issue_ids))
    conn.commit()
    return len(issue_ids)


def bulk_delete_jobs(conn: sqlite3.Connection, job_ids: Sequence[int]) -> int:
    if not job_ids:
        return 0
    placeholders = ",".join(["?"] * len(job_ids))
    conn.execute(f"DELETE FROM jobs WHERE id IN ({placeholders})", list(job_ids))
    conn.commit()
    return len(job_ids)
