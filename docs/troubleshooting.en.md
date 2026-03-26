# Troubleshooting

This guide covers the most common issues.

## The UI Does Not Open

Check:

1. is Flask running
2. is the port listening
3. is reverse proxy configured correctly
4. is the Docker container healthy

For local testing, try:

- `http://127.0.0.1:18080`

## Login Fails

Common causes:

1. wrong `auth.password_hash`
2. wrong config file loaded
3. service not restarted after config change

Generate a new hash:

```bash
python3 scripts/hash_password.py 'new-password'
```

## No Videos Are Found

Check:

1. `source_root` is correct
2. the file is really under an `output` directory
3. the file is older than `min_age_days`
4. the file is not skipped by `_` prefix
5. the parent directory is not filtered out

Related file:

- [`core/archive_engine.py`](../core/archive_engine.py)

## Video Is Found but Cover or Subtitle Is Missing

This usually means your storage layout does not match the current scan logic.

Look at:

- [`core/archive_engine.py`](../core/archive_engine.py)

Main functions:

- `gather_related_files`
- `collect_matching_files`

## PSD Does Not Show Up in Issues

Check:

1. file extension is really `.psd`
2. file is under the scan root
3. the directory is not skipped

## Apply Does Not Do Anything

Common causes:

1. no videos are marked as `approved`
2. no PSD issues are marked as `approved_delete`
3. scheduled job did not run
4. insufficient write permission

## Archive Succeeds but Source Files Stay There

Check:

1. did the apply job really finish successfully
2. were archive and checksum files created
3. does the process/container have write access to the source path

## Docker UI Works but NAS Scan Finds Nothing

The most common cause is a mount mismatch.

Check:

1. host path exists
2. mount path in `docker-compose.yml` is correct
3. `source_root` points to the container path, not the host path

## Database Looks Broken

First back up:

- `runtime/db/app.db`

Then:

1. stop the service
2. back up the database
3. rebuild if needed
4. run `scan` again

## When You Actually Need AI to Change the Code

If the issue is:

- wrong path
- wrong password
- missing Docker mount

do not change code first.

If the issue is:

- different folder layout
- different naming pattern
- different matching rules

then ask AI to modify:

- [`core/archive_engine.py`](../core/archive_engine.py)
