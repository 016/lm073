# Configuration Guide

This guide explains how to adapt the project to your own folders and runtime environment.

## Config Files

Default config:

- [`config/app.json`](../config/app.json)

Example config:

- [`config/app.example.json`](../config/app.example.json)

## The 3 Most Important Paths

### `source_root`

Your main video source directory.

Example:

```json
"source_root": "/volume1/FCP/eeTable 2024"
```

### `backup_root`

Where encrypted archive packages will be written.

Example:

```json
"backup_root": "/volume1/ee_backup/FCP_backup"
```

### `database_path`

SQLite database file.

Example:

```json
"database_path": "/app/runtime/db/app.db"
```

## Archive Behavior

### `archive_password`

Password used for the encrypted archive package.

Current implementation uses:

- `tar`
- `openssl enc -aes-256-cbc -pbkdf2`

### `min_age_days`

Only videos older than this threshold become candidates.

Example:

```json
"min_age_days": 14
```

### `skip_prefixes`

Video files with these prefixes are skipped.

Example:

```json
"skip_prefixes": ["_"]
```

## Authentication Settings

### `auth.secret_key`

Flask session secret key.

### `auth.password_hash`

The stored login password hash.

Do not store plain text passwords.

Generate a hash with:

```bash
python3 scripts/hash_password.py 'your-new-password'
```

## How to Switch Config Files

Default:

- `config/app.json`

Custom config:

```bash
APP_CONFIG_PATH=config/app.fixture.json python3 scripts/scan.py
```

## What Most Users Need to Change

Usually only these values:

- `source_root`
- `backup_root`
- `database_path`
- `archive_password`
- `auth.password_hash`

## How to Validate Your Config

Recommended order:

1. `python3 scripts/reset_runtime.py`
2. `python3 scripts/scan.py`
3. open the UI and inspect the candidate list
4. only then add Synology scheduled jobs

## When Config Is Not Enough

If your folder layout differs in structure, not just path, you may need code changes.

See:

- [Storage Layout Adaptation](storage-layout-adaptation.en.md)
