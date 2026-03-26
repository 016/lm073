# Synology Deployment

This guide is for Synology NAS users.

## Recommended Setup

Recommended combination:

- run the web app in Docker
- use Synology Task Scheduler for scan/apply
- reverse proxy through your existing Nginx

## Why This Setup

- Docker keeps dependencies isolated
- Flask as a service fits container deployment well
- Task Scheduler fits periodic scan/apply jobs
- no extra always-on worker process is needed

## 1. Suggested Paths

Prepare at least:

1. source directory
2. backup directory
3. project runtime directory

The runtime directory should contain:

- `config/app.json`
- `runtime/db/app.db`

## 2. Suggested Mounts

Recommended mounts:

- `/volume1/FCP` -> `/nas/FCP`
- `/volume1/ee_backup` -> `/nas/ee_backup`
- project directory -> `/app`

## 3. Important Config Checks

In Synology deployment, verify:

- `source_root`
- `backup_root`
- `database_path`
- `auth.password_hash`

These must match container paths, not host paths.

## 4. Initialization Order

Recommended order:

1. start the container
2. initialize the database
3. run one manual scan
4. inspect the UI
5. only then add scheduled tasks

## 5. Task Scheduler Jobs

### Scan job

Run every 2 hours:

```bash
docker exec fcp-archive-web python /app/scripts/scan.py
```

### Apply job

Run every 2 hours, 10 minutes after scan:

```bash
docker exec fcp-archive-web python /app/scripts/apply.py
```

## 6. Why Not Use Synology System Python First

Even if Synology already has Python, the first release is still better in Docker because:

- dependency versions are more predictable
- Flask fits container deployment better
- mount scope is easier to control
- rollback and migration are easier

## 7. Reverse Proxy Advice

Keep the UI LAN-only if possible.

Then use the internal single-password login as the second layer of protection.

## 8. Production Checklist

Before production, verify:

- container restart policy is enabled
- UI is reachable
- login works
- candidates are visible
- `approved` and `approved_delete` can be set from the UI
- scheduled jobs run successfully

## 9. Upgrade Advice

Before upgrading:

1. back up `config/app.json`
2. back up `runtime/db/app.db`
3. rebuild the image
4. run one manual scan
5. then resume scheduled jobs
