# 排错指南

本文列出最常见的问题和对应排查方法。

## 页面打不开

先检查：

1. Flask 服务是否启动
2. 端口是否监听
3. 反向代理是否配置正确
4. Docker 容器是否正常运行

如果你是本地调试，先直接访问：

- `http://127.0.0.1:18080`

## 登录失败

常见原因：

1. `auth.password_hash` 不正确
2. 配置文件不是你以为的那个
3. 修改配置后服务未重启

建议重新生成哈希：

```bash
python3 scripts/hash_password.py 'new-password'
```

## 扫描不到视频

优先检查：

1. `source_root` 是否正确
2. 文件是否真的位于 `output` 目录下
3. 文件修改时间是否超过 `min_age_days`
4. 文件名是否被 `_` 前缀跳过
5. 目录是否被跳过规则过滤掉

相关代码：

- [`core/archive_engine.py`](../core/archive_engine.py)

## 扫描到了视频，但没有封面或字幕

说明扫描逻辑没有在你的目录结构里找到匹配文件。

优先看：

- [`core/archive_engine.py`](../core/archive_engine.py)

重点函数：

- `gather_related_files`
- `collect_matching_files`

## PSD 没有出现在 Issues 页面

优先检查：

1. 文件扩展名是否真的是 `.psd`
2. 文件是否位于扫描根目录内
3. 文件所在目录是否被跳过

## 归档没有执行

常见原因：

1. 视频没有被标记为 `approved`
2. PSD 没有被标记为 `approved_delete`
3. 定时任务没跑
4. `apply` 运行时路径权限不足

## 归档后源文件没有删除

需要先确认：

1. 归档任务是否成功
2. 加密包和校验文件是否已生成
3. 容器或进程是否对源目录有写权限

## Docker 容器能打开页面，但扫不到 NAS

最常见原因是挂载路径不对。

你应同时检查：

1. 宿主机路径是否真实存在
2. `docker-compose.yml` 的挂载是否正确
3. 配置文件中的 `source_root` 是否是容器内路径

## 数据库损坏或状态错乱

建议先备份：

- `runtime/db/app.db`

再执行：

1. 停止服务
2. 备份数据库
3. 视情况重建数据库
4. 重新执行 `scan`

## 什么时候该找 AI 帮你改代码

如果问题是：

- 路径写错
- 密码写错
- 容器没挂载

先不要改代码。

如果问题是：

- 目录结构和当前假设不一致
- 文件命名规则不同
- 想扩展识别方式

再让 AI 帮你修改：

- [`core/archive_engine.py`](../core/archive_engine.py)
