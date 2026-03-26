# Storage Layout Adaptation

[中文版本 / Chinese](storage-layout-adaptation.zh.md)

This guide answers one question:

What should you change if your NAS layout differs from the author’s layout?

It is not the main deployment guide. For normal setup, start with [Docker Deployment](docker-deployment.en.md).

## 1. First Decide: Config Change or Code Change

Use config only when:

- the directory tree is basically the same
- only the absolute paths differ
- you still use the same folder meanings such as `output`, `subtitle`, `cover`, and resource folders

You need code changes when:

- your exported videos are not under `output`
- your subtitles, covers, or resources live in different folders
- your video naming convention is different
- your archive output layout should be different

## 2. If You Follow the Author’s Layout

If your NAS already follows the same shape, you can use the project almost directly.

The project currently assumes:

- finished videos are under `output`
- covers are under `cover` or `pic/cover`
- subtitles are under `subtitle`
- resources are under `resource/video`, `resource/pic`, or `video`
- `.fcpbundle` and `*_common` should always be ignored

In that case, you usually only need to update:

- `source_root`
- `backup_root`
- `database_path`
- `archive_password`
- `auth.password_hash`

Files:

- [`config/app.example.json`](../config/app.example.json)
- [`config/app.json`](../config/app.json)

## 3. If Only the Paths Differ

Do not patch the code first.

Change these config fields instead:

```json
{
  "database_path": "/app/runtime/db/app.db",
  "source_root": "/nas/FCP/eeTable 2024",
  "backup_root": "/nas/ee_backup/FCP_backup"
}
```

Also check:

- `min_age_days`
- `video_skip_prefixes`
- `auth.secret_key`
- `auth.password_hash`

## 4. If the Folder Structure Differs

Most structural changes belong in:

- [`core/archive_engine.py`](../core/archive_engine.py)

Use this map:

- `should_skip_directory`
  - change which directories are ignored
- `get_output_anchor`
  - change how exported videos are located
- `extract_numeric_code`
  - change how the video code is parsed from filenames
- `collect_matching_files`
  - change folder scanning and extension matching
- `gather_related_files`
  - change how covers, subtitles, and resources are associated
- `build_backup_dir`
  - change the archive output directory shape
- `scan_to_database`
  - understand the full scan pipeline
- `apply_changes`
  - understand how approved records are processed

## 5. Typical Change Scenarios

### Exported videos are not under `output`

Start here:

- `get_output_anchor`
- `scan_to_database`

### Filenames are not like `802_4_5_11_xxx.mp4`

Start here:

- `extract_numeric_code`

### Covers, subtitles, and resources use different folders

Start here:

- `collect_matching_files`
- `gather_related_files`

### Archive output directory should look different

Start here:

- `build_backup_dir`

## 6. When the Database Schema Needs Changes

Most layout changes do not require database changes.

Only consider schema changes when you truly need:

- new states
- new issue types
- new stored metadata

Main file:

- [`core/schema.sql`](../core/schema.sql)

## 7. If the UI Needs Different Display

If the scan logic is already correct and you only want to change presentation, look here:

- [`app/views.py`](../app/views.py)
- [`web/templates/videos.html`](../web/templates/videos.html)
- [`web/templates/issues.html`](../web/templates/issues.html)
- [`web/templates/dashboard.html`](../web/templates/dashboard.html)
- [`web/templates/jobs.html`](../web/templates/jobs.html)

For CSS only:

- [`web/static/css/app.css`](../web/static/css/app.css)

## 8. A Minimal Prompt for AI

If you want AI to help with layout adaptation, tell it the structure first and keep the request small.

Example:

```text
This is a Flask + SQLite NAS archive tool.
Please read core/archive_engine.py first.
My export folder is XXX, subtitle folder is XXX, cover folder is XXX.
My filename format is XXX.
Please make the smallest maintainable change to adapt the scan logic.
Do not refactor the whole project.
```

## 9. Keep It Simple

Rules worth keeping:

- if only paths differ, change config only
- if directory meaning differs, patch `archive_engine.py`
- do not over-generalize into a complex DSL too early
- keep `.fcpbundle` and `*_common` as hard safety boundaries
