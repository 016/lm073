# Docker 部署指南

本文介绍如何使用 Docker 部署视频创作归档工具。

## 适用场景

推荐你在这些情况下使用 Docker：

- 你希望隔离运行环境
- 你希望固定 Python 和依赖版本
- 你在群晖上已经有 Docker / Container Manager
- 你希望更方便地迁移和回滚

## 相关文件

- [`docker/Dockerfile`](../docker/Dockerfile)
- [`docker/docker-compose.yml`](../docker/docker-compose.yml)
- [`config/app.example.json`](../config/app.example.json)

## 1. 准备配置文件

先复制一份配置：

```bash
cp config/app.example.json config/app.json
```

然后至少修改：

- `database_path`
- `source_root`
- `backup_root`
- `archive_password`
- `auth.secret_key`
- `auth.password_hash`

## 2. 挂载目录的原则

容器至少需要挂载这些路径：

1. 配置目录
2. 运行时目录
3. 源目录
4. 备份目录

推荐思路：

- 配置文件挂只读
- `runtime` 挂可写
- 源目录挂只读会更安全，但如果你要在容器内执行删除，就必须可写
- 备份目录必须可写

## 3. 构建并启动

进入项目目录后执行：

```bash
docker compose -f docker/docker-compose.yml up -d --build
```

## 4. 检查服务

查看容器日志：

```bash
docker compose -f docker/docker-compose.yml logs -f
```

## 5. 手工初始化数据库

如果你第一次部署，建议先执行：

```bash
docker exec fcp-archive-web python /app/scripts/reset_runtime.py
```

## 6. 手工跑一次扫描

```bash
docker exec fcp-archive-web python /app/scripts/scan.py
```

## 7. 关于 Web 访问

默认容器内服务监听 `18080` 端口。

你可以：

- 临时直接映射端口访问
- 或者通过你现有的 Nginx 做反向代理

## 8. 更推荐的真实部署方式

在群晖上，推荐组合是：

1. `docker compose` 启动 Web 容器
2. 群晖 `Task Scheduler` 定时执行：

```bash
docker exec fcp-archive-web python /app/scripts/scan.py
docker exec fcp-archive-web python /app/scripts/apply.py
```

3. Nginx 反向代理到 Flask 服务

## 9. 上线前的检查

至少确认：

- Web 能正常打开
- 能正常登录
- `scan` 能扫到候选视频
- `apply` 不会误删公共目录
- `.fcpbundle` 被正确跳过

## 10. 常见误区

- 不要把明文密码写进公开仓库
- 不要把 `runtime/db/app.db` 当成配置文件一起提交
- 不要先上定时任务再做第一次手工验证
