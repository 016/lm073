# Storage Layout Adaptation

This guide is about adapting the code when your storage layout differs from the project assumptions.

This project currently assumes:

- final videos are under `output`
- covers are under `cover` or `pic/cover`
- subtitles are under `subtitle`
- resources are under `resource/video`, `resource/pic`, or `video`
- `.DS_Store` and `._xxx` may exist
- `.fcpbundle` and `*_common` should be ignored

If your structure is different, start with these code locations.

## 1. Which Directories Are Ignored

File:

- [`core/archive_engine.py`](../core/archive_engine.py)

Function:

- `should_skip_directory`

## 2. How Exported Videos Are Found

File:

- [`core/archive_engine.py`](../core/archive_engine.py)

Functions:

- `get_output_anchor`
- `scan_to_database`

Current rule:

- only videos under an `output` directory are treated as export candidates

## 3. How Video Codes Are Parsed

File:

- [`core/archive_engine.py`](../core/archive_engine.py)

Function:

- `extract_numeric_code`

Current pattern:

- `802_4_5_11_xxx.mp4`

If your naming scheme differs, change this function first.

## 4. How Covers, Subtitles, and Resources Are Matched

File:

- [`core/archive_engine.py`](../core/archive_engine.py)

Functions:

- `gather_related_files`
- `collect_matching_files`

This is where the app decides:

- which folders to scan
- which extensions count as cover files
- which extensions count as subtitles
- which extensions count as resources
- how to match files back to a video code

## 5. Archive Output Path

File:

- [`core/archive_engine.py`](../core/archive_engine.py)

Function:

- `build_backup_dir`

Current layout:

- `backup_root/YYYY/MM/channel/category/topic/video_stem/`

## 6. Database Structure

File:

- [`core/schema.sql`](../core/schema.sql)

In most cases, changing scan rules does not require schema changes.

## 7. UI Display Logic

Files:

- [`app/views.py`](../app/views.py)
- [`web/templates/videos.html`](../web/templates/videos.html)
- [`web/templates/issues.html`](../web/templates/issues.html)

## 8. A Short Prompt for AI

If you want AI to adapt the project, tell it:

1. my export directory is not named `output`
2. my filenames are not like `802_4_5_11_xxx`
3. my cover/subtitle/resource layout is:
4. please update:
   - `core/archive_engine.py`
   - optionally `core/schema.sql`
   - optionally `web/templates/videos.html`

## Keep It Simple

If only the paths differ, change config only.

If only directory names differ, change the scan logic in `archive_engine.py`.

Do not over-generalize the matching rules too early.
