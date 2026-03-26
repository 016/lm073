import hashlib
import json
import os
import sqlite3
import subprocess
import tarfile
import tempfile
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from core.repository import add_job_item, create_job, finish_job, now_iso


VIDEO_EXTENSIONS = {".mp4", ".mov", ".m4v", ".mkv"}
SUBTITLE_EXTENSIONS = {".srt", ".ass", ".vtt"}
COVER_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
PSD_EXTENSIONS = {".psd"}
APPLE_JUNK_NAMES = {".DS_Store"}


@dataclass
class ArchiveCandidate:
    video_code: str
    video_name: str
    video_stem: str
    source_output: str
    channel_code: str
    category_code: str
    topic_code: str
    topic_dir: str
    backup_dir: str
    video_mtime: str
    matched_files: List[Tuple[str, str]]
    delete_candidates: List[str]
    note: str


def is_ignored_name(name: str) -> bool:
    return name in APPLE_JUNK_NAMES or name.startswith("._")


def should_skip_directory(dirname: str) -> bool:
    lower_name = dirname.lower()
    return (
        lower_name.endswith(".fcpbundle")
        or (lower_name.startswith("lm") and lower_name.endswith(".common"))
        or (lower_name.startswith("lm") and lower_name.endswith("_common"))
    )


def resolve_scan_skip_paths(settings: Dict[str, object], source_root: Path) -> Tuple[Path, ...]:
    project_root = Path(str(settings.get("project_root", source_root.parent)))
    skip_roots: List[Path] = []
    for raw_path in settings.get("scan_skip_paths", []):
        if not isinstance(raw_path, str) or not raw_path.strip():
            continue
        expanded = os.path.expandvars(raw_path.replace("${PROJECT_ROOT}", str(project_root)))
        path = Path(expanded)
        if not path.is_absolute():
            path = source_root / path
        skip_roots.append(path.resolve())
    return tuple(sorted(set(skip_roots)))


def should_skip_path(path: Path, skip_roots: Sequence[Path]) -> bool:
    resolved = path.resolve()
    for root in skip_roots:
        try:
            resolved.relative_to(root)
            return True
        except ValueError:
            continue
    return False


def path_size_bytes(path: Path) -> int:
    if not path.exists():
        return 0
    return int(path.stat().st_size)


def sum_matched_file_sizes(matches: Sequence[Tuple[str, str]]) -> int:
    total = 0
    for path, _ in matches:
        total += path_size_bytes(Path(path))
    return total


def extract_numeric_code(stem: str) -> Optional[List[str]]:
    import re

    match = re.match(r"^(?:lm)?(\d+(?:[._]\d+)+)", stem, re.IGNORECASE)
    if not match:
        return None
    return re.split(r"[._]", match.group(1))


def path_with_lm(code_parts: Sequence[str], take: int) -> str:
    if not code_parts or len(code_parts) < take:
        return ""
    if take == 1:
        return f"lm{code_parts[0]}"
    return f"lm{code_parts[0]}." + ".".join(code_parts[1:take])


def determine_topic_codes(topic_dir: Path, code_parts: Sequence[str]) -> Tuple[str, str, str]:
    import re

    topic_name = topic_dir.name
    parent_name = topic_dir.parent.name if topic_dir.parent != topic_dir else ""
    grand_name = topic_dir.parent.parent.name if topic_dir.parent.parent != topic_dir.parent else ""

    channel_code = ""
    category_code = ""
    topic_code = ""

    if re.match(r"^lm\d+$", grand_name):
        channel_code = grand_name
    elif re.match(r"^lm\d+$", parent_name):
        channel_code = parent_name
    elif code_parts:
        channel_code = path_with_lm(code_parts, 1)

    if re.match(r"^lm\d+\.\d+$", parent_name):
        category_code = parent_name
    elif len(code_parts) >= 2:
        category_code = path_with_lm(code_parts, 2)

    if re.match(r"^(?:lm)?\d+(?:\.\d+){2,}$", topic_name):
        topic_code = topic_name if topic_name.startswith("lm") else f"lm{topic_name}"
    elif len(code_parts) >= 3:
        topic_code = path_with_lm(code_parts, 3)

    return channel_code, category_code, topic_code


def get_output_anchor(path: Path, stop_root: Path) -> Optional[Path]:
    current = path.parent
    stop_root = stop_root.resolve()
    while current != current.parent:
        if current.name == "output":
            return current
        if current.resolve() == stop_root:
            break
        current = current.parent
    return None


def collect_matching_files(root: Path, extensions: Iterable[str], suffix_code: str,
                           dotted_code: str, underscored_code: str, file_type: str,
                           skip_roots: Sequence[Path]) -> List[Tuple[str, str]]:
    if not root.exists():
        return []
    matches: List[Tuple[str, str]] = []
    extensions_set = {ext.lower() for ext in extensions}
    for dirpath, dirnames, filenames in os.walk(root):
        current_dir = Path(dirpath)
        if should_skip_path(current_dir, skip_roots):
            dirnames[:] = []
            continue
        dirnames[:] = [
            name for name in dirnames
            if not should_skip_directory(name)
            and not is_ignored_name(name)
            and not should_skip_path(current_dir / name, skip_roots)
        ]
        rel_dir = str(current_dir.relative_to(root)).replace("\\", "/")
        for filename in filenames:
            if is_ignored_name(filename):
                continue
            path = current_dir / filename
            ext = path.suffix.lower()
            if ext not in extensions_set:
                continue
            stem = path.stem.lower()
            rel_path = f"{rel_dir}/{filename}" if rel_dir != "." else filename
            rel_path_lower = rel_path.lower()
            if (
                underscored_code.lower() in stem
                or dotted_code.lower() in stem
                or f"/{suffix_code.lower()}/" in f"/{rel_path_lower}/"
            ):
                matches.append((str(path), file_type))
    return sorted(set(matches))


def build_backup_dir(settings: Dict[str, object], candidate_time: datetime, channel_code: str,
                     category_code: str, topic_code: str, video_stem: str) -> Path:
    backup_root = Path(str(settings["backup_root"]))
    result = backup_root / candidate_time.strftime("%Y") / candidate_time.strftime("%m")
    if channel_code:
        result = result / channel_code
    if category_code:
        result = result / category_code
    if topic_code:
        result = result / topic_code
    return result / video_stem


def gather_related_files(settings: Dict[str, object], candidate_path: Path, topic_dir: Path,
                         skip_roots: Sequence[Path]) -> Tuple[List[Tuple[str, str]], List[str]]:
    code_parts = extract_numeric_code(candidate_path.stem)
    if not code_parts:
        return [], []
    dotted_code = ".".join(code_parts)
    underscored_code = "_".join(code_parts)
    suffix_code = ".".join(code_parts[1:]) if len(code_parts) > 1 else dotted_code

    cover_extensions = {ext.lower() for ext in settings.get("cover_extensions", list(COVER_EXTENSIONS))}
    subtitle_extensions = {ext.lower() for ext in settings.get("subtitle_extensions", list(SUBTITLE_EXTENSIONS))}
    video_extensions = {ext.lower() for ext in settings.get("video_extensions", list(VIDEO_EXTENSIONS))}

    matches: List[Tuple[str, str]] = [(str(candidate_path), "output")]
    for root in [topic_dir / "cover", topic_dir / "pic" / "cover"]:
        matches.extend(collect_matching_files(root, cover_extensions, suffix_code, dotted_code, underscored_code, "cover", skip_roots))
    for root in [topic_dir / "subtitle"]:
        matches.extend(collect_matching_files(root, subtitle_extensions, suffix_code, dotted_code, underscored_code, "subtitle", skip_roots))
    for root in [topic_dir / "resource" / "video", topic_dir / "resource" / "pic", topic_dir / "video"]:
        matches.extend(collect_matching_files(root, video_extensions | cover_extensions, suffix_code, dotted_code, underscored_code, "resource", skip_roots))

    unique_matches = sorted(set(matches))
    delete_candidates = sorted({path for path, _ in unique_matches})
    return unique_matches, delete_candidates


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def run_openssl(password: str, decrypt: bool, source_path: Path, target_path: Path) -> None:
    cmd = ["openssl", "enc"]
    if decrypt:
        cmd.append("-d")
    cmd.extend([
        "-aes-256-cbc",
        "-pbkdf2",
        "-salt",
        "-in",
        str(source_path),
        "-out",
        str(target_path),
        "-pass",
        f"pass:{password}",
    ])
    subprocess.run(cmd, check=True)


def normalize_rel_path(path: Path, root: Path) -> str:
    return str(path.relative_to(root)).replace("\\", "/")


def logical_rel_path(path: Path, root: Path) -> str:
    try:
        return normalize_rel_path(path, root)
    except ValueError:
        pass

    root_name = root.name
    parts = list(path.parts)
    if root_name in parts:
        index = parts.index(root_name)
        return "/".join(parts[index + 1:])
    return str(path).replace("\\", "/")


def choose_preferred_row(rows: Sequence[sqlite3.Row], source_root: Path, current_path: str, status_keep: Sequence[str]) -> Optional[sqlite3.Row]:
    if not rows:
        return None
    current_logical = logical_rel_path(Path(current_path), source_root)

    def priority(row: sqlite3.Row) -> Tuple[int, int, int]:
        row_status = row["status"]
        row_path = str(row["source_output"] if "source_output" in row.keys() else row["path"])
        logical_match = int(logical_rel_path(Path(row_path), source_root) == current_logical)
        exact_match = int(row_path == current_path)
        status_match = int(row_status in status_keep)
        return (status_match, logical_match, exact_match)

    return sorted(rows, key=priority, reverse=True)[0]


def add_files_to_tar(tar_path: Path, files: Sequence[Path], source_root: Path) -> None:
    with tarfile.open(tar_path, "w") as tar:
        for file_path in files:
            tar.add(file_path, arcname=normalize_rel_path(file_path, source_root), recursive=False)


def cleanup_empty_dirs(paths: Sequence[Path], stop_dirs: Sequence[Path]) -> None:
    stop_set = {path.resolve() for path in stop_dirs}
    visited = set()
    for original in paths:
        current = original.parent.resolve()
        while current not in stop_set and current not in visited:
            visited.add(current)
            try:
                current.rmdir()
            except OSError:
                break
            current = current.parent


def scan_to_database(conn: sqlite3.Connection, settings: Dict[str, object]) -> Dict[str, int]:
    source_root = Path(str(settings["source_root"])).resolve()
    if not source_root.exists():
        raise FileNotFoundError(f"源目录不存在: {source_root}")

    job_id = create_job(conn, "scan")
    now = datetime.now().astimezone()
    threshold = now - timedelta(days=int(settings["min_age_days"]))
    scan_time = now_iso()
    skip_roots = resolve_scan_skip_paths(settings, source_root)
    video_skip_prefixes = tuple(settings.get("video_skip_prefixes", []))
    video_extensions = {ext.lower() for ext in settings.get("video_extensions", list(VIDEO_EXTENSIONS))}

    conn.execute("UPDATE videos SET is_present = 0")
    conn.execute("UPDATE issues SET is_present = 0")
    conn.commit()

    video_count = 0
    anomaly_count = 0
    psd_count = 0

    for dirpath, dirnames, filenames in os.walk(source_root):
        current_dir = Path(dirpath)
        if should_skip_path(current_dir, skip_roots):
            dirnames[:] = []
            continue
        dirnames[:] = [
            name for name in dirnames
            if not should_skip_directory(name)
            and not is_ignored_name(name)
            and not should_skip_path(current_dir / name, skip_roots)
        ]
        for filename in filenames:
            if is_ignored_name(filename):
                continue
            path = current_dir / filename
            ext = path.suffix.lower()

            if ext in PSD_EXTENSIONS:
                psd_count += 1
                upsert_issue(
                    conn,
                    "psd",
                    str(path),
                    None,
                    "发现 PSD 文件，待人工确认是否删除",
                    path_size_bytes(path),
                    scan_time,
                    source_root,
                )
                continue

            output_anchor = get_output_anchor(path, source_root)
            if output_anchor is None or ext not in video_extensions:
                continue

            if any(path.stem.startswith(prefix) for prefix in video_skip_prefixes):
                continue
            code_parts = extract_numeric_code(path.stem)
            if not code_parts:
                anomaly_count += 1
                upsert_issue(
                    conn,
                    "anomaly",
                    str(path),
                    None,
                    "无法从导出文件名中提取视频编号",
                    path_size_bytes(path),
                    scan_time,
                    source_root,
                )
                continue

            mtime = datetime.fromtimestamp(path.stat().st_mtime).astimezone()
            if mtime > threshold:
                continue

            topic_dir = output_anchor.parent
            channel_code, category_code, topic_code = determine_topic_codes(topic_dir, code_parts)
            matches, delete_candidates = gather_related_files(settings, path, topic_dir, skip_roots)
            matched_total_size_bytes = sum_matched_file_sizes(matches)
            note_parts: List[str] = []
            if not any(file_type == "cover" for _, file_type in matches):
                note_parts.append("未匹配到封面")
            if not any(file_type == "subtitle" for _, file_type in matches):
                note_parts.append("未匹配到字幕")
            if not any(file_type == "resource" for _, file_type in matches):
                note_parts.append("未匹配到素材")
            note = " | ".join(note_parts)
            backup_dir = build_backup_dir(settings, mtime, channel_code, category_code, topic_code, path.stem)
            video_id = upsert_video(
                conn=conn,
                source_output=str(path),
                source_root=source_root,
                data={
                    "video_code": ".".join(code_parts),
                    "video_name": path.name,
                    "video_stem": path.stem,
                    "channel_code": channel_code,
                    "category_code": category_code,
                    "topic_code": topic_code,
                    "topic_dir": str(topic_dir),
                    "backup_dir": str(backup_dir),
                    "video_mtime": mtime.isoformat(timespec="seconds"),
                    "note": note,
                    "matched_file_count": len(matches),
                    "matched_total_size_bytes": matched_total_size_bytes,
                    "delete_candidate_count": len(delete_candidates),
                    "last_scan_at": scan_time,
                },
            )
            replace_video_files(conn, video_id, matches)
            add_job_item(conn, job_id, "video", video_id, "success", f"扫描候选: {path.name}")
            video_count += 1

    summary = {
        "video_count": video_count,
        "anomaly_count": anomaly_count,
        "psd_count": psd_count,
    }
    finish_job(conn, job_id, "success", summary)
    return summary


def apply_changes(conn: sqlite3.Connection, settings: Dict[str, object]) -> Dict[str, int]:
    job_id = create_job(conn, "apply")
    approved_videos = conn.execute(
        "SELECT * FROM videos WHERE status = 'approved' AND is_present = 1 ORDER BY id ASC"
    ).fetchall()
    approved_psd = conn.execute(
        "SELECT * FROM issues WHERE issue_type = 'psd' AND status = 'approved_delete' ORDER BY id ASC"
    ).fetchall()

    success_count = 0
    failed_count = 0
    psd_deleted_count = 0
    source_root = Path(str(settings["source_root"])).resolve()

    for row in approved_videos:
        video_id = int(row["id"])
        conn.execute("UPDATE videos SET status = 'archiving', updated_at = ? WHERE id = ?", (now_iso(), video_id))
        conn.commit()
        try:
            files = conn.execute(
                "SELECT file_path, file_type FROM video_files WHERE video_id = ? ORDER BY id ASC",
                (video_id,),
            ).fetchall()
            file_paths = [Path(item["file_path"]) for item in files if Path(item["file_path"]).exists()]
            if not file_paths:
                raise FileNotFoundError("未找到可归档文件")

            backup_dir = Path(row["backup_dir"])
            backup_dir.mkdir(parents=True, exist_ok=True)
            encrypted_path = backup_dir / "archive.tar.enc"
            manifest_path = backup_dir / "manifest.json"
            sha_path = backup_dir / "sha256.txt"

            with tempfile.TemporaryDirectory() as temp_dir:
                temp_root = Path(temp_dir)
                source_tar = temp_root / "archive.tar"
                verify_tar = temp_root / "verify.tar"
                add_files_to_tar(source_tar, file_paths, source_root)
                source_sha = file_sha256(source_tar)
                run_openssl(str(settings["archive_password"]), False, source_tar, encrypted_path)
                run_openssl(str(settings["archive_password"]), True, encrypted_path, verify_tar)
                verify_sha = file_sha256(verify_tar)
                if source_sha != verify_sha:
                    raise RuntimeError("归档包校验失败")

            archive_sha = file_sha256(encrypted_path)
            sha_path.write_text(f"{archive_sha}  archive.tar.enc\n", encoding="utf-8")

            deleted_files: List[str] = []
            for file_path in file_paths:
                file_path.unlink()
                deleted_files.append(str(file_path))

            cleanup_empty_dirs(file_paths, [Path(row["topic_dir"]).resolve(), source_root])

            manifest = {
                "generated_at": now_iso(),
                "video_id": video_id,
                "source_output": row["source_output"],
                "archive_path": str(encrypted_path),
                "archive_sha256": archive_sha,
                "deleted_files": deleted_files,
            }
            manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

            conn.execute(
                """
                UPDATE videos
                SET status = 'archived', is_present = 0, last_apply_at = ?, updated_at = ?
                WHERE id = ?
                """,
                (now_iso(), now_iso(), video_id),
            )
            conn.commit()
            add_job_item(conn, job_id, "video", video_id, "success", f"归档完成: {row['video_name']}")
            success_count += 1
        except Exception as exc:  # noqa: BLE001
            conn.execute(
                "UPDATE videos SET status = 'failed', note = ?, updated_at = ? WHERE id = ?",
                (str(exc), now_iso(), video_id),
            )
            conn.commit()
            add_job_item(conn, job_id, "video", video_id, "failed", str(exc))
            failed_count += 1

    for row in approved_psd:
        issue_id = int(row["id"])
        try:
            path = Path(row["path"])
            if path.exists():
                path.unlink()
            conn.execute(
                """
                UPDATE issues
                SET status = 'deleted', is_present = 0, last_action_at = ?, updated_at = ?
                WHERE id = ?
                """,
                (now_iso(), now_iso(), issue_id),
            )
            conn.commit()
            add_job_item(conn, job_id, "issue", issue_id, "success", f"已删除 PSD: {row['path']}")
            psd_deleted_count += 1
        except Exception as exc:  # noqa: BLE001
            conn.execute(
                """
                UPDATE issues
                SET status = 'failed', last_action_at = ?, updated_at = ?
                WHERE id = ?
                """,
                (now_iso(), now_iso(), issue_id),
            )
            conn.commit()
            add_job_item(conn, job_id, "issue", issue_id, "failed", str(exc))
            failed_count += 1

    status = "success"
    if failed_count > 0 and (success_count > 0 or psd_deleted_count > 0):
        status = "partial_failed"
    elif failed_count > 0:
        status = "failed"

    summary = {
        "archived_videos": success_count,
        "deleted_psd": psd_deleted_count,
        "failed_count": failed_count,
    }
    finish_job(conn, job_id, status, summary)
    return summary


def upsert_video(conn: sqlite3.Connection, source_output: str, source_root: Path, data: Dict[str, object]) -> int:
    now = now_iso()
    source_output_path = Path(source_output)
    logical_output = logical_rel_path(source_output_path, source_root)
    matching_rows = []
    for row in conn.execute("SELECT id, status, source_output FROM videos").fetchall():
        row_path = Path(row["source_output"])
        if row["source_output"] == source_output or logical_rel_path(row_path, source_root) == logical_output:
            matching_rows.append(row)
    existing = choose_preferred_row(matching_rows, source_root, source_output, ("approved", "ignored"))
    if existing:
        current_status = existing["status"]
        next_status = current_status if current_status in ("approved", "ignored") else "scanned"
        conn.execute(
            """
            UPDATE videos
            SET video_code = ?, video_name = ?, video_stem = ?, source_output = ?, channel_code = ?, category_code = ?, topic_code = ?,
                topic_dir = ?, backup_dir = ?, video_mtime = ?, status = ?, note = ?, matched_file_count = ?,
                matched_total_size_bytes = ?,
                delete_candidate_count = ?, is_present = 1, last_scan_at = ?, updated_at = ?
            WHERE id = ?
            """,
            (
                data["video_code"],
                data["video_name"],
                data["video_stem"],
                source_output,
                data["channel_code"],
                data["category_code"],
                data["topic_code"],
                data["topic_dir"],
                data["backup_dir"],
                data["video_mtime"],
                next_status,
                data["note"],
                data["matched_file_count"],
                data["matched_total_size_bytes"],
                data["delete_candidate_count"],
                data["last_scan_at"],
                now,
                existing["id"],
            ),
        )
        duplicate_ids = [int(row["id"]) for row in matching_rows if int(row["id"]) != int(existing["id"])]
        if duplicate_ids:
            placeholders = ",".join(["?"] * len(duplicate_ids))
            conn.execute(f"DELETE FROM videos WHERE id IN ({placeholders})", duplicate_ids)
        conn.commit()
        return int(existing["id"])

    cursor = conn.execute(
        """
        INSERT INTO videos (
            video_code, video_name, video_stem, source_output, channel_code, category_code, topic_code, topic_dir,
            backup_dir, video_mtime, status, note, matched_file_count, matched_total_size_bytes, delete_candidate_count, is_present,
            last_scan_at, created_at, updated_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'scanned', ?, ?, ?, ?, 1, ?, ?, ?)
        """,
        (
            data["video_code"],
            data["video_name"],
            data["video_stem"],
            source_output,
            data["channel_code"],
            data["category_code"],
            data["topic_code"],
            data["topic_dir"],
            data["backup_dir"],
            data["video_mtime"],
            data["note"],
            data["matched_file_count"],
            data["matched_total_size_bytes"],
            data["delete_candidate_count"],
            data["last_scan_at"],
            now,
            now,
        ),
    )
    conn.commit()
    return int(cursor.lastrowid)


def replace_video_files(conn: sqlite3.Connection, video_id: int, matches: Sequence[Tuple[str, str]]) -> None:
    now = now_iso()
    conn.execute("DELETE FROM video_files WHERE video_id = ?", (video_id,))
    for path, file_type in matches:
        file_path = Path(path)
        stat = file_path.stat() if file_path.exists() else None
        conn.execute(
            """
            INSERT INTO video_files (video_id, file_path, file_type, size_bytes, mtime, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                video_id,
                path,
                file_type,
                stat.st_size if stat else 0,
                datetime.fromtimestamp(stat.st_mtime).astimezone().isoformat(timespec="seconds") if stat else None,
                now,
                now,
            ),
        )
    conn.commit()


def upsert_issue(conn: sqlite3.Connection, issue_type: str, path: str, related_video_id: Optional[int],
                 message: str, impact_size_bytes: int, scan_time: str, source_root: Path) -> int:
    now = now_iso()
    path_obj = Path(path)
    logical_path = logical_rel_path(path_obj, source_root)
    matching_rows = []
    for row in conn.execute("SELECT id, status, path FROM issues WHERE issue_type = ?", (issue_type,)).fetchall():
        row_path = Path(row["path"])
        if row["path"] == path or logical_rel_path(row_path, source_root) == logical_path:
            matching_rows.append(row)
    existing = choose_preferred_row(matching_rows, source_root, path, ("approved_delete", "ignored", "deleted"))
    if existing:
        current_status = existing["status"]
        next_status = current_status if current_status in ("approved_delete", "ignored", "deleted") else "open"
        conn.execute(
            """
            UPDATE issues
            SET path = ?, related_video_id = ?, message = ?, impact_size_bytes = ?, status = ?, is_present = 1, last_scan_at = ?, updated_at = ?
            WHERE id = ?
            """,
            (path, related_video_id, message, impact_size_bytes, next_status, scan_time, now, existing["id"]),
        )
        duplicate_ids = [int(row["id"]) for row in matching_rows if int(row["id"]) != int(existing["id"])]
        if duplicate_ids:
            placeholders = ",".join(["?"] * len(duplicate_ids))
            conn.execute(f"DELETE FROM issues WHERE id IN ({placeholders})", duplicate_ids)
        conn.commit()
        return int(existing["id"])
    cursor = conn.execute(
        """
        INSERT INTO issues (
            issue_type, path, related_video_id, message, impact_size_bytes, status, is_present, last_scan_at, created_at, updated_at
        )
        VALUES (?, ?, ?, ?, ?, 'open', 1, ?, ?, ?)
        """,
        (issue_type, path, related_video_id, message, impact_size_bytes, scan_time, now, now),
    )
    conn.commit()
    return int(cursor.lastrowid)
