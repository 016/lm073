# Customization for AI / Advanced Users

This guide is for:

- users who want AI to modify the project quickly
- advanced users who want to patch the code directly

## 1. Change Directory Paths

Prefer config changes over code changes.

Files:

- [`config/app.json`](../config/app.json)
- [`config/app.example.json`](../config/app.example.json)

Most common fields:

- `source_root`
- `backup_root`
- `database_path`

## 2. Change the Login Password

File:

- [`config/app.json`](../config/app.json)

Field:

- `auth.password_hash`

Helper:

- [`scripts/hash_password.py`](../scripts/hash_password.py)

## 3. Change Scan Rules

Core file:

- [`core/archive_engine.py`](../core/archive_engine.py)

Most important functions:

- `should_skip_directory`
- `extract_numeric_code`
- `get_output_anchor`
- `collect_matching_files`
- `gather_related_files`
- `build_backup_dir`
- `scan_to_database`
- `apply_changes`

## 4. Change the Database Schema

File:

- [`core/schema.sql`](../core/schema.sql)

Only change this when you truly need:

- new states
- new issue types
- new file types
- more stored metadata

## 5. Change the UI

Files:

- [`app/views.py`](../app/views.py)
- [`web/templates/dashboard.html`](../web/templates/dashboard.html)
- [`web/templates/videos.html`](../web/templates/videos.html)
- [`web/templates/issues.html`](../web/templates/issues.html)
- [`web/templates/jobs.html`](../web/templates/jobs.html)

## 6. Change Styling

File:

- [`web/static/css/app.css`](../web/static/css/app.css)

The project currently follows a Bootstrap-based utility UI style.

## 7. Change Deployment

Files:

- [`docker/Dockerfile`](../docker/Dockerfile)
- [`docker/docker-compose.yml`](../docker/docker-compose.yml)

These are the usual files to patch for:

- base image
- mounts
- ports
- startup command

## 8. Suggested Prompt for AI

```text
This is a Flask + SQLite NAS video archive tool.
Please read core/archive_engine.py first.
My directory structure differs from the current project.
My export folder is XXX, subtitle folder is XXX, cover folder is XXX.
Please make the smallest possible change to adapt the scan logic.
Do not refactor the whole project.
```

## 9. Boundaries to Tell AI

Remind AI:

- do not change the `.fcpbundle` boundary
- do not introduce a full permission system
- do not over-abstract the matching logic
- prefer the simplest maintainable change
