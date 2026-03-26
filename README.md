# Video Production Archive Tool

Video Production Archive Tool is a lightweight web console for archiving videos, subtitles, covers, and creator assets from a NAS.

`Video Production Archive Tool` 是一个面向 NAS 场景的轻量级 Web 工具，用来管理视频成品与视频创作相关内容的归档。

[Read in Chinese / 查看中文](README.zh.md)

It is designed for creators who:

- edit on a NAS
- store final videos, subtitles, covers, and source assets in fixed folders
- want a safer workflow than “run a script and hope nothing goes wrong”

## Features

- Scan NAS folders on a schedule
- Review videos in a web UI before archiving
- Mark PSD files for deletion from the UI
- Run archive and cleanup tasks through Synology Task Scheduler
- Store state in SQLite
- Protect access with a single-password login

## Current Status

This repository currently contains the first working project skeleton:

- Flask + Bootstrap web app
- SQLite schema
- login flow
- scan/apply CLI scripts
- Docker deployment template
- Synology-friendly structure

## Quick Start

### Local Development

```bash
cd /path/to/lm073
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 scripts/reset_runtime.py
python3 app.py
```

Open:

- `http://127.0.0.1:18080`

Default demo password:

- `dp_1234`

### Demo Data

Reset the demo fixture:

```bash
python3 scripts/reset_fixture.py
APP_CONFIG_PATH=config/app.fixture.json python3 scripts/scan.py
```

Generate a new password hash:

```bash
python3 scripts/hash_password.py 'your-new-password'
```

## Documentation

- [Quick Start](docs/quick-start.en.md)
- [Configuration Guide](docs/configuration.en.md)
- [Storage Layout Adaptation](docs/storage-layout-adaptation.en.md)
- [Docker Deployment](docs/docker-deployment.en.md)
- [Synology Deployment](docs/synology-deployment.en.md)
- [Troubleshooting](docs/troubleshooting.en.md)
- [Customization for AI / Advanced Users](docs/customization-for-ai.en.md)

## Project Structure

```text
lm073/
├── README.md
├── app.py
├── requirements.txt
├── app/
├── config/
├── core/
├── design/
├── docker/
├── docs/
├── fixtures/
├── runtime/
├── scripts/
└── web/
```

## Key Files

- Web app entry: [`app.py`](app.py)
- Flask routes: [`app/views.py`](app/views.py)
- Auth logic: [`app/auth.py`](app/auth.py)
- Archive engine: [`core/archive_engine.py`](core/archive_engine.py)
- SQLite schema: [`core/schema.sql`](core/schema.sql)
- Default config: [`config/app.example.json`](config/app.example.json)
- Runtime reset helper: [`scripts/reset_runtime.py`](scripts/reset_runtime.py)
- Web UI assets: [`web/templates/base.html`](web/templates/base.html)
- Docker template: [`docker/docker-compose.yml`](docker/docker-compose.yml)

## Intended Deployment

The recommended first version is:

- one Flask container
- one SQLite database
- Synology Task Scheduler for `scan` and `apply`
- reverse proxy through your existing Nginx

## Safety Boundaries

- `.fcpbundle` is always ignored
- `*_common` folders are always ignored
- videos must be manually marked as `approved` before archiving
- PSD files must be manually marked as `approved_delete` before deletion
- this project is intended for LAN use

## Notes for Open Source Users

- Your NAS folder structure may be different from the author’s setup
- This project supports changing root directories via config
- Matching logic is still code-based, not fully schema-driven
- Runtime data and fixture data are intentionally separated
- If your storage layout differs, see:
  - [Storage Layout Adaptation (ZH)](docs/storage-layout-adaptation.zh.md)
  - [Storage Layout Adaptation (EN)](docs/storage-layout-adaptation.en.md)

## License

License is not added yet in this workspace snapshot.

If you plan to publish this on GitHub, you should add one before release.
