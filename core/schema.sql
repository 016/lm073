PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS videos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    video_code TEXT,
    video_name TEXT NOT NULL,
    video_stem TEXT NOT NULL,
    source_output TEXT NOT NULL UNIQUE,
    channel_code TEXT,
    category_code TEXT,
    topic_code TEXT,
    topic_dir TEXT,
    backup_dir TEXT,
    video_mtime TEXT,
    status TEXT NOT NULL DEFAULT 'scanned',
    note TEXT NOT NULL DEFAULT '',
    matched_file_count INTEGER NOT NULL DEFAULT 0,
    matched_total_size_bytes INTEGER NOT NULL DEFAULT 0,
    delete_candidate_count INTEGER NOT NULL DEFAULT 0,
    is_present INTEGER NOT NULL DEFAULT 1,
    last_scan_at TEXT,
    last_apply_at TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS video_files (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    video_id INTEGER NOT NULL,
    file_path TEXT NOT NULL,
    file_type TEXT NOT NULL,
    size_bytes INTEGER NOT NULL DEFAULT 0,
    mtime TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(video_id, file_path),
    FOREIGN KEY(video_id) REFERENCES videos(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS issues (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    issue_type TEXT NOT NULL,
    path TEXT NOT NULL,
    related_video_id INTEGER,
    message TEXT NOT NULL,
    impact_size_bytes INTEGER NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'open',
    is_present INTEGER NOT NULL DEFAULT 1,
    last_scan_at TEXT,
    last_action_at TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(issue_type, path),
    FOREIGN KEY(related_video_id) REFERENCES videos(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_type TEXT NOT NULL,
    status TEXT NOT NULL,
    started_at TEXT NOT NULL,
    finished_at TEXT,
    summary_json TEXT NOT NULL DEFAULT '{}'
);

CREATE TABLE IF NOT EXISTS job_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id INTEGER NOT NULL,
    item_type TEXT NOT NULL,
    item_ref_id INTEGER,
    status TEXT NOT NULL,
    message TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    FOREIGN KEY(job_id) REFERENCES jobs(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_videos_status_present ON videos(status, is_present);
CREATE INDEX IF NOT EXISTS idx_issues_type_status_present ON issues(issue_type, status, is_present);
CREATE INDEX IF NOT EXISTS idx_jobs_type_started ON jobs(job_type, started_at DESC);
