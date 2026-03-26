# 配置说明

本文专门说明如何把项目改成适合你自己的目录和环境。

## 配置文件位置

默认配置文件：

- [`config/app.json`](../config/app.json)

示例配置文件：

- [`config/app.example.json`](../config/app.example.json)

## 最重要的 3 个目录

### `source_root`

这是你的视频主目录。

例如：

```json
"source_root": "/volume1/FCP/eeTable 2024"
```

这个目录里应该包含你的频道、专题、`output`、`cover`、`subtitle`、`resource` 等内容。

### `backup_root`

这是归档后的加密包输出目录。

例如：

```json
"backup_root": "/volume1/ee_backup/FCP_backup"
```

### `database_path`

这是 SQLite 数据库路径。

例如：

```json
"database_path": "/app/runtime/db/app.db"
```

## 归档行为相关配置

### `archive_password`

这是归档包加密密码。

当前实现里使用：

- `tar`
- `openssl enc -aes-256-cbc -pbkdf2`

### `min_age_days`

只有修改时间早于这个天数的视频，才会进入候选列表。

例如：

```json
"min_age_days": 14
```

### `skip_prefixes`

这些前缀会让视频被扫描器跳过。

例如：

```json
"skip_prefixes": ["_"]
```

如果文件名是 `_802_4_5_11_xxx.mp4`，则默认跳过。

## 登录相关配置

### `auth.secret_key`

这是 Flask Session 使用的随机密钥。

建议使用随机长字符串。

### `auth.password_hash`

这是登录密码哈希。

不要直接写明文密码。

你可以用下面命令生成：

```bash
python3 scripts/hash_password.py 'your-new-password'
```

## 如何切换配置文件

默认情况下，程序读取：

- `config/app.json`

如果你想用别的配置文件，可以设置环境变量：

```bash
APP_CONFIG_PATH=config/app.fixture.json python3 scripts/scan.py
```

## 新手最常改的地方

如果你只想快速改成自己的环境，通常只需要改：

- `source_root`
- `backup_root`
- `database_path`
- `archive_password`
- `auth.password_hash`

## 改完之后怎么验证

推荐顺序：

1. 执行 `python3 scripts/reset_runtime.py`
2. 执行 `python3 scripts/scan.py`
3. 登录页面查看是否识别到视频
4. 确认无误后，再设置群晖定时任务

## 什么时候需要改代码而不是改配置

如果只是目录路径不同，改配置就够了。

如果你的存储结构和当前项目假设不一致，比如：

- 没有 `output`
- 没有 `cover`
- 字幕目录命名完全不同
- 文件名编码规则不同

那就需要改代码，请看：

- [存储结构适配说明](storage-layout-adaptation.zh.md)
