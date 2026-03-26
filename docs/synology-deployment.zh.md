# 群晖部署指南

本文面向群晖用户，重点说明如何把这个项目落到群晖上运行。

## 推荐方案

推荐组合：

- Web 服务跑在 Docker 容器里
- 定时任务使用群晖 `Task Scheduler`
- Web 入口通过你现有的 Nginx 反向代理

## 为什么推荐这种组合

原因很简单：

- 容器更方便隔离依赖
- Flask 作为服务更适合容器化
- `Task Scheduler` 很适合做周期性扫描和归档
- 不需要额外维护常驻 worker

## 1. 目录规划建议

建议在群晖上准备这几类目录：

1. 源目录
   - 比如：`/volume1/FCP/eeTable 2024`
2. 备份目录
   - 比如：`/volume1/ee_backup/FCP_backup`
3. 项目运行目录
   - 用来放：
     - `config/app.json`
     - `runtime/db/app.db`

## 2. 容器挂载建议

推荐至少挂：

- `/volume1/FCP` -> `/nas/FCP`
- `/volume1/ee_backup` -> `/nas/ee_backup`
- 项目目录 -> `/app`

## 3. 配置文件建议

在群晖环境中，你应重点检查：

- `source_root`
- `backup_root`
- `database_path`
- `auth.password_hash`

这些路径必须对应容器内部路径，而不是宿主机路径。

## 4. 初始化步骤

推荐顺序：

1. 先启动容器
2. 手工初始化数据库
3. 手工跑一次扫描
4. 登录页面查看结果
5. 确认没问题后，再配置群晖计划任务

## 5. 群晖计划任务建议

建议建立两条任务：

### 扫描任务

每 2 小时运行一次：

```bash
docker exec fcp-archive-web python /app/scripts/scan.py
```

### 归档任务

每 2 小时运行一次，比扫描晚 10 分钟：

```bash
docker exec fcp-archive-web python /app/scripts/apply.py
```

## 6. 为什么不推荐第一版直接用群晖系统 Python

虽然群晖系统可能自带 Python，但第一版更推荐容器，原因是：

- 依赖版本更稳定
- Flask 作为服务更适合容器
- 更容易控制挂载范围
- 更方便迁移和回滚

## 7. Nginx 反向代理建议

推荐让 Nginx 只暴露内网地址。

再加上系统内部的单密码登录，就能挡掉大多数误操作。

## 8. 上线前检查清单

你至少应确认：

- 容器自动重启已开启
- Web 可访问
- 登录正常
- 页面能看到候选视频
- 页面能标记 `approved` 和 `approved_delete`
- 定时任务可以正常执行

## 9. 升级建议

升级前建议：

1. 备份 `config/app.json`
2. 备份 `runtime/db/app.db`
3. 重新构建镜像
4. 手工跑一次 `scan`
5. 再恢复定时任务
