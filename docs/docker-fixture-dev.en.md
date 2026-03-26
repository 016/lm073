# Docker Fixture Development Workflow

[中文版本 / Chinese](docker-fixture-dev.zh.md)

This guide is for development and UI testing only.

Use it when you want to:

- reset the fixture dataset
- run the web app in Docker
- reproduce a full `scan -> approve -> apply` cycle
- avoid mixing host paths and container paths

Do not use this guide as your real deployment guide. For production-like usage, read [Docker Deployment](docker-deployment.en.md).

## Core Rule

For fixture-based testing, keep every runtime step inside the same Docker container:

- `reset_fixture.py`
- `scan.py`
- `apply.py`
- the web app itself

Why this matters:

- `scan.py` writes absolute paths into the database
- `apply.py` later reads the same database
- if you mix host execution and container execution, the stored paths become inconsistent

For this workflow, `/app/fixtures/...` is the only valid path semantics.

Related files:

- [`config/app.fixture.json`](../config/app.fixture.json)
- [`scripts/reset_fixture.py`](../scripts/reset_fixture.py)
- [`scripts/reset_runtime.py`](../scripts/reset_runtime.py)
- [`scripts/scan.py`](../scripts/scan.py)
- [`scripts/apply.py`](../scripts/apply.py)
- [`docker/Dockerfile`](../docker/Dockerfile)

## 1. Build the Image

```bash
docker build -t fcp-archive-web:1.0 -f docker/Dockerfile .
```

## 2. Start the Development Container

```bash
docker run -d \
  --name fcp-archive-web-dev \
  --restart unless-stopped \
  -p 18080:18080 \
  -e APP_CONFIG_PATH=/app/config/app.fixture.json \
  -e APP_DEV_RELOAD=1 \
  -v /Users/lee/eeBox/eeProject/lm073:/app \
  fcp-archive-web:1.0 \
  python /app/app.py
```

The important part is that the container runs with:

- `APP_CONFIG_PATH=/app/config/app.fixture.json`

## 3. Reset the Fixture Data

Run inside the container:

```bash
docker exec fcp-archive-web-dev python /app/scripts/reset_fixture.py
```

This recreates:

- `fixtures/source`
- `fixtures/backup`
- `fixtures/db/fixture.db`

## 4. Run Scan Inside the Container

```bash
docker exec fcp-archive-web-dev python /app/scripts/scan.py
```

Expected minimum result:

- 1 pending video
- 1 PSD issue

## 5. Open the UI and Verify

Open:

- `http://localhost:18080/`

Default password:

- `dp_1234`

Expected path style in the UI:

- `/app/fixtures/...`

## 6. Approve Data from the UI

In the UI:

- mark the demo video as `approved`
- mark the PSD issue as `approved_delete`

Useful pages:

- `http://localhost:18080/videos`
- `http://localhost:18080/issues`

## 7. Run Apply Inside the Container

```bash
docker exec fcp-archive-web-dev python /app/scripts/apply.py
```

Expected result after apply:

- the video becomes `archived`, or disappears from the default list
- the PSD issue becomes `deleted`, or disappears from the default list
- files are written under `fixtures/backup`
- related source files are removed from `fixtures/source`

## 8. Start Another Test Round

If you want a clean round again:

```bash
docker exec fcp-archive-web-dev python /app/scripts/reset_fixture.py
docker exec fcp-archive-web-dev python /app/scripts/scan.py
```

## 9. Common Commands

View logs:

```bash
docker logs -f fcp-archive-web-dev
```

Stop and remove the container:

```bash
docker rm -f fcp-archive-web-dev
```

Restart a full test round:

```bash
docker rm -f fcp-archive-web-dev

docker run -d \
  --name fcp-archive-web-dev \
  --restart unless-stopped \
  -p 18080:18080 \
  -e APP_CONFIG_PATH=/app/config/app.fixture.json \
  -e APP_DEV_RELOAD=1 \
  -v /Users/lee/eeBox/eeProject/lm073:/app \
  fcp-archive-web:1.0 \
  python /app/app.py

docker exec fcp-archive-web-dev python /app/scripts/reset_fixture.py
docker exec fcp-archive-web-dev python /app/scripts/scan.py
```

## 10. Common Mistakes

### Running fixture scripts on the host

Do not run these directly on the host for this workflow:

- `reset_fixture.py`
- `scan.py`
- `apply.py`

### Mixing host paths and container paths

Do not mix:

- host absolute paths
- `/app/fixtures/...` paths from the container

### Expecting apply to approve data automatically

`apply.py` does not approve anything for you.

You still need to approve:

- videos in `Videos`
- PSD issues in `Issues`
