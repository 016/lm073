# Docker Deployment

This guide explains how to deploy Video Production Archive Tool with Docker.

## When Docker Is Recommended

Docker is recommended when:

- you want dependency isolation
- you want a fixed Python/runtime version
- you already use Docker or Synology Container Manager
- you want easier rollback and migration

## Related Files

- [`docker/Dockerfile`](../docker/Dockerfile)
- [`docker/docker-compose.yml`](../docker/docker-compose.yml)
- [`config/app.example.json`](../config/app.example.json)

## 1. Prepare the Config

```bash
cp config/app.example.json config/app.json
```

Then update at least:

- `database_path`
- `source_root`
- `backup_root`
- `archive_password`
- `auth.secret_key`
- `auth.password_hash`

## 2. Mounting Principles

The container should at least mount:

1. config
2. runtime
3. source directory
4. backup directory

Recommended:

- config as read-only
- runtime as writable
- source can be read-only for scan-only testing
- source must be writable if apply will delete files
- backup must be writable

## 3. Build and Start

```bash
docker compose -f docker/docker-compose.yml up -d --build
```

## 4. Check Logs

```bash
docker compose -f docker/docker-compose.yml logs -f
```

## 5. Initialize the Database

```bash
docker exec fcp-archive-web python /app/scripts/reset_runtime.py
```

## 6. Run a Manual Scan

```bash
docker exec fcp-archive-web python /app/scripts/scan.py
```

## 7. Web Access

The app listens on port `18080` inside the container.

You can:

- publish the port directly for testing
- or place Nginx in front of it

## 8. Recommended Real Deployment

On Synology, a practical setup is:

1. run the web app in Docker
2. schedule scan/apply through Task Scheduler
3. reverse proxy through existing Nginx

## 9. Before Production Use

Verify at least:

- the UI opens
- login works
- scan finds candidates
- apply does not touch shared/common folders
- `.fcpbundle` is skipped

## 10. Common Mistakes

- do not commit plain text passwords
- do not treat `runtime/db/app.db` as source config
- do not enable scheduled jobs before one manual validation pass
