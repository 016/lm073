# Docker Deployment

[中文版本 / Chinese](docker-deployment.zh.md)

This is the main document for real deployment.

Use this guide when you want to:

- deploy the app for normal use
- connect it to your real NAS folders
- run `scan` and `apply` on a schedule

Do not use this guide for fixture-based development testing. For that workflow, read [Docker Fixture Development Workflow](docker-fixture-dev.en.md).

## Deployment Model

The intended first version is intentionally simple:

- one web container
- one SQLite database
- one config file
- one source root mounted from the NAS
- one backup root mounted from the NAS

The current Docker example assumes:

- source mount: `/volume1/FCP` -> `/nas/FCP`
- backup mount: `/volume1/ee_backup` -> `/nas/ee_backup`
- runtime path in container: `/app/runtime`

Related files:

- [`docker/docker-compose.yml`](../docker/docker-compose.yml)
- [`docker/Dockerfile`](../docker/Dockerfile)
- [`config/app.example.json`](../config/app.example.json)
- [`config/app.json`](../config/app.json)

## 1. Prepare the Config

Create your real config first:

```bash
cp config/app.example.json config/app.json
```

Then review at least these fields:

- `database_path`
- `source_root`
- `backup_root`
- `archive_password`
- `auth.secret_key`
- `auth.password_hash`

Current example values are already aligned with the provided compose file:

```json
{
  "database_path": "/app/runtime/db/app.db",
  "source_root": "/nas/FCP/eeTable 2024",
  "backup_root": "/nas/ee_backup/FCP_backup"
}
```

Important rule:

- values in `config/app.json` must use container paths, not host paths

Generate your own password hash with:

```bash
python3 scripts/hash_password.py 'your-new-password'
```

## 2. Review the Mounts

The container needs these mounts in practice:

- config file
- runtime directory
- NAS source directory
- NAS backup directory

The current example is:

```yaml
services:
  fcp-archive-web:
    build:
      context: ..
      dockerfile: docker/Dockerfile
    container_name: fcp-archive-web
    restart: unless-stopped
    ports:
      - "18080:18080"
    command: ["gunicorn", "--bind", "0.0.0.0:18080", "wsgi:app"]
    volumes:
      - ../config/app.json:/app/config/app.json:ro
      - ../runtime:/app/runtime
      - /volume1/FCP:/nas/FCP
      - /volume1/ee_backup:/nas/ee_backup
```

Mounting rules:

- config should stay read-only
- `runtime` must be writable
- source can be read-only for scan-only validation
- source must be writable if `apply` will remove source files
- backup must be writable

## 3. Build and Start

`docker compose` is still the recommended default because it is easier to maintain.

If your environment does not provide `docker compose`, or you prefer managing the container manually, you can use `docker build + docker run` instead.

### Option A: Use docker compose

```bash
docker compose -f docker/docker-compose.yml up -d --build
```

Check logs:

```bash
docker compose -f docker/docker-compose.yml logs -f
```

### Option B: Use docker build + docker run

Build the image first:

```bash
docker build -t fcp-archive-web:latest -f docker/Dockerfile .
```

Then start the container:

```bash
docker run -d \
  --name fcp-archive-web \
  --restart unless-stopped \
  -p 18080:18080 \
  -v "$PWD/config/app.json:/app/config/app.json:ro" \
  -v "$PWD/runtime:/app/runtime" \
  -v /volume1/FCP:/nas/FCP \
  -v /volume1/ee_backup:/nas/ee_backup \
  fcp-archive-web:latest \
  gunicorn --bind 0.0.0.0:18080 wsgi:app
```

Check logs:

```bash
docker logs -f fcp-archive-web
```

If a container with the same name already exists, remove it first:

```bash
docker rm -f fcp-archive-web
```

If the UI is exposed directly, open:

- `http://127.0.0.1:18080`

## 4. Initialize the Runtime Database

For the first deployment, initialize the runtime state manually:

```bash
docker exec fcp-archive-web python /app/scripts/reset_runtime.py
```

This recreates the SQLite database under `runtime/db/app.db`.

## 5. Run the First Manual Scan

Before enabling any scheduler, run one manual scan:

```bash
docker exec fcp-archive-web python /app/scripts/scan.py
```

Then verify:

- the UI opens
- login works
- candidate videos appear
- PSD issues appear if they exist in your source tree

If scan finds nothing, first check:

- the NAS mount is correct
- `source_root` points to the container path
- your finished videos are really under an `output` directory
- your files are older than `min_age_days`

If your folder structure is different from those assumptions, jump to [Storage Layout Adaptation](storage-layout-adaptation.en.md).

## 6. Approve and Run Apply

The project does not archive files automatically just because they were found.

Rules:

- videos must be marked as `approved` from the UI
- PSD issues must be marked as `approved_delete` from the UI

Then run:

```bash
docker exec fcp-archive-web python /app/scripts/apply.py
```

Before using it against real data, confirm that:

- the backup directory is correct
- archive files are written to the expected path
- the container really has write permission if source deletion is intended

## 7. Synology Example

If you deploy on Synology, keep the same Docker container and use Task Scheduler only for periodic commands.

Recommended jobs:

```bash
docker exec fcp-archive-web python /app/scripts/scan.py
docker exec fcp-archive-web python /app/scripts/apply.py
```

Suggested timing:

- run `scan` first
- run `apply` 10 minutes later

This is simpler than trying to run the web service directly on Synology system Python.

## 8. Reverse Proxy and Access

The simplest production shape is:

- keep Flask inside Docker
- expose the port only on your LAN
- optionally place Nginx in front of it

The project is intentionally designed for LAN-only use and a single shared password.

## 9. Upgrade and Backup

Before upgrading:

1. back up `config/app.json`
2. back up `runtime/db/app.db`
3. rebuild the container
4. run one manual `scan`
5. resume scheduled jobs only after manual validation

## 10. FAQ

### The UI opens, but scan finds no NAS files

The most common reason is a mount mismatch between:

- host path in Docker
- container path in `config/app.json`

### Login fails

Usually one of these:

- wrong `auth.password_hash`
- wrong config file mounted
- service was not restarted after config changes

### Apply does nothing

Usually one of these:

- nothing was approved from the UI
- the scheduled job never ran
- the process does not have write permission

### I only want a safe development dataset

Use [Docker Fixture Development Workflow](docker-fixture-dev.en.md) instead of your real NAS folders.
