# Quick Start

This guide is for first-time users who want the shortest path to a working setup.

## What You Will Get

After this guide, you will be able to:

- start the web UI
- log in
- run a scan
- see pending videos and PSD issues

## Prerequisites

You need:

- Python 3.8 or newer
- an environment that can access your NAS folders
- a writable path for SQLite and runtime files

If you want Docker first, read [Docker Deployment](docker-deployment.en.md).

## 1. Install Dependencies

```bash
cd /path/to/lm073
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 2. Review the Config

Default config:

- [`config/app.json`](../config/app.json)

Demo config:

- [`config/app.fixture.json`](../config/app.fixture.json)

If you want to connect your own NAS, read:

- [Configuration Guide](configuration.en.md)

## 3. Initialize the Runtime State

```bash
python3 scripts/reset_runtime.py
```

This will recreate a clean local runtime database.

## 4. Start the Web App

```bash
python3 app.py
```

Default URL:

- `http://127.0.0.1:18080`

## 5. Login

Default demo password:

- `dp_1234`

To generate your own password hash:

```bash
python3 scripts/hash_password.py 'your-new-password'
```

Then replace:

- `auth.password_hash`

in:

- [`config/app.json`](../config/app.json)

## 6. Reset the Demo Data

```bash
python3 scripts/reset_fixture.py
APP_CONFIG_PATH=config/app.fixture.json python3 scripts/scan.py
```

You should then see:

- 1 pending video
- 1 PSD issue

## 7. Run a Scan Manually

```bash
python3 scripts/scan.py
```

With another config:

```bash
APP_CONFIG_PATH=config/app.fixture.json python3 scripts/scan.py
```

## 8. Run Apply Manually

Apply only processes:

- videos marked as `approved`
- PSD issues marked as `approved_delete`

```bash
python3 scripts/apply.py
```

## 9. Recommended Real Usage

For a real NAS setup:

1. configure your own source, backup, and database paths
2. start the web UI
3. run one manual scan
4. verify the matching result
5. then add scheduled scan/apply jobs on Synology

## Next Reading

- [Configuration Guide](configuration.en.md)
- [Docker Deployment](docker-deployment.en.md)
- [Synology Deployment](synology-deployment.en.md)
- [Troubleshooting](troubleshooting.en.md)
