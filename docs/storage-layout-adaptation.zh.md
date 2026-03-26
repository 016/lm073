# 存储结构适配说明

[English](storage-layout-adaptation.en.md)

这篇文档回答一个问题：

如果你的 NAS 目录结构和作者的不一样，到底该改配置，还是改代码？应该改哪里？

它不是主部署文档。正常部署请先看 [Docker 部署指南](docker-deployment.zh.md)。

## 1. 先判断：改配置还是改代码

下面这些情况，优先只改配置：

- 目录树整体结构没变
- 只是绝对路径不同
- 你仍然沿用了 `output`、`subtitle`、`cover`、资源目录这些含义

下面这些情况，才需要改代码：

- 成品视频不在 `output`
- 字幕、封面、素材目录命名不同
- 视频命名规则不同
- 归档输出目录结构想改

## 2. 如果你完全遵守作者的结构

如果你的 NAS 目录结构本来就和作者一致，这个项目基本可以直接用。

当前项目默认假设：

- 成品视频位于 `output`
- 封面位于 `cover` 或 `pic/cover`
- 字幕位于 `subtitle`
- 素材位于 `resource/video`、`resource/pic` 或 `video`
- `.fcpbundle` 和 `*_common` 永远忽略

这种情况下，你通常只需要改：

- `source_root`
- `backup_root`
- `database_path`
- `archive_password`
- `auth.password_hash`

相关文件：

- [`config/app.example.json`](../config/app.example.json)
- [`config/app.json`](../config/app.json)

## 3. 如果只是路径不同

先不要急着改代码。

先改配置里的这些字段：

```json
{
  "database_path": "/app/runtime/db/app.db",
  "source_root": "/nas/FCP/eeTable 2024",
  "backup_root": "/nas/ee_backup/FCP_backup"
}
```

同时检查：

- `min_age_days`
- `video_skip_prefixes`
- `auth.secret_key`
- `auth.password_hash`

## 4. 如果目录结构不同

大多数结构适配都集中在：

- [`core/archive_engine.py`](../core/archive_engine.py)

可以按下面这个映射去找：

- `should_skip_directory`
  - 控制哪些目录会被跳过
- `get_output_anchor`
  - 控制怎样定位成品视频目录
- `extract_numeric_code`
  - 控制怎样从文件名里提取视频编号
- `collect_matching_files`
  - 控制扫描哪些目录、匹配哪些扩展名
- `gather_related_files`
  - 控制如何把封面、字幕、素材和视频关联起来
- `build_backup_dir`
  - 控制归档输出目录长什么样
- `scan_to_database`
  - 用来看完整扫描链路
- `apply_changes`
  - 用来看审批后如何执行归档和删除

## 5. 几种最常见的改法

### 成品视频不在 `output`

优先看：

- `get_output_anchor`
- `scan_to_database`

### 文件名不是 `802_4_5_11_xxx.mp4`

优先看：

- `extract_numeric_code`

### 封面、字幕、素材目录都不一样

优先看：

- `collect_matching_files`
- `gather_related_files`

### 归档输出目录想改成别的层级

优先看：

- `build_backup_dir`

## 6. 什么时候才需要改数据库

绝大多数存储结构适配，不需要动数据库。

只有在你真的需要这些东西时，才考虑改：

- 新状态
- 新 issue 类型
- 新增持久化字段

主文件：

- [`core/schema.sql`](../core/schema.sql)

## 7. 如果只是页面展示想改

如果扫描逻辑已经对了，只是想改展示层，请看：

- [`app/views.py`](../app/views.py)
- [`web/templates/videos.html`](../web/templates/videos.html)
- [`web/templates/issues.html`](../web/templates/issues.html)
- [`web/templates/dashboard.html`](../web/templates/dashboard.html)
- [`web/templates/jobs.html`](../web/templates/jobs.html)

如果只是样式问题，再看：

- [`web/static/css/app.css`](../web/static/css/app.css)

## 8. 给 AI 的最小提示词

如果你想让 AI 帮你适配目录结构，先把结构讲清楚，再要求它做最小修改。

例如：

```text
这是一个 Flask + SQLite 的 NAS 归档工具。
请先阅读 core/archive_engine.py。
我的成品目录是 XXX，字幕目录是 XXX，封面目录是 XXX。
我的文件名格式是 XXX。
请用最小、可维护的改动来适配扫描逻辑。
不要重构整个项目。
```

## 9. 保持简单

建议始终坚持这几条：

- 只是路径不同，就只改配置
- 目录含义不同，再改 `archive_engine.py`
- 不要过早抽象成复杂 DSL
- `.fcpbundle` 和 `*_common` 继续保留为硬边界
