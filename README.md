# Video Production Archive Tool

Video Production Archive Tool is a lightweight web console for reviewing and archiving finished videos, subtitles, covers, and creator assets stored on a NAS.

`视频创作归档工具` 是一个面向 NAS 场景的轻量级 Web 工具，用来审核并归档视频成品、字幕、封面和创作素材。

[Read in Chinese / 查看中文](README.zh.md)

## What This Repo Is For

This project is designed for a simple workflow:

- scan NAS folders on a schedule
- review candidates from a web UI
- archive approved videos
- delete approved PSD files
- keep runtime state in SQLite

The recommended first deployment is:

- one Flask container
- one SQLite database
- scheduled `scan` and `apply` jobs
- LAN-only access behind your existing reverse proxy if needed

## Documentation

- [Docker Deployment](docs/docker-deployment.en.md) / [Docker 部署指南](docs/docker-deployment.zh.md)
- [Docker Fixture Development Workflow](docs/docker-fixture-dev.en.md) / [Docker fixture 开发测试流程](docs/docker-fixture-dev.zh.md)
- [Storage Layout Adaptation](docs/storage-layout-adaptation.en.md) / [存储结构适配说明](docs/storage-layout-adaptation.zh.md)

## Quick Start

For real usage, start with Docker deployment:

```bash
cp config/app.example.json config/app.json
docker compose -f docker/docker-compose.yml up -d --build
docker exec fcp-archive-web python /app/scripts/reset_runtime.py
docker exec fcp-archive-web python /app/scripts/scan.py
```

Then open:

- `http://127.0.0.1:18080`

Default demo password:

- `dp_1234`

Before real deployment, make sure you replace:

- `auth.secret_key`
- `auth.password_hash`
- `archive_password`

If you want a repeatable development dataset instead of your real NAS folders, use:

- [Docker Fixture Development Workflow](docs/docker-fixture-dev.en.md)

If your NAS layout differs from the author’s assumptions, use:

- [Storage Layout Adaptation](docs/storage-layout-adaptation.en.md)

## Key Files

- Web app entry: [`app.py`](app.py)
- Flask routes: [`app/views.py`](app/views.py)
- Auth logic: [`app/auth.py`](app/auth.py)
- Archive engine: [`core/archive_engine.py`](core/archive_engine.py)
- SQLite schema: [`core/schema.sql`](core/schema.sql)
- Default config: [`config/app.example.json`](config/app.example.json)
- Fixture config: [`config/app.fixture.json`](config/app.fixture.json)
- Docker template: [`docker/docker-compose.yml`](docker/docker-compose.yml)

## Safety Boundaries

- `.fcpbundle` is always ignored
- `*_common` folders are always ignored
- videos must be marked as `approved` before archiving
- PSD files must be marked as `approved_delete` before deletion
- this project is intended for LAN use

## License

License is not added yet in this workspace snapshot.
