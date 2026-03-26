# 快速开始

本文面向第一次接触这个项目的用户，尽量用最直接的方式带你完成第一次启动。

## 你会得到什么

完成本文后，你可以：

- 启动 Web 页面
- 登录系统
- 手动运行一次扫描
- 在页面中看到待确认视频和 PSD

## 前置条件

你至少需要准备：

- Python 3.8 或更高版本
- 一个可以访问 NAS 目录的运行环境
- 一个可写目录，用来存放 SQLite 数据库和运行日志

如果你准备直接用 Docker，请改看 [Docker 部署指南](docker-deployment.zh.md)。

## 1. 安装依赖

进入项目目录：

```bash
cd /path/to/lm073
```

创建虚拟环境并安装依赖：

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 2. 检查配置文件

默认配置文件是：

- [`config/app.json`](../config/app.json)

如果你只是想先看 demo，可以直接用：

- [`config/app.fixture.json`](../config/app.fixture.json)

如果你要对接自己的 NAS，请先阅读：

- [配置说明](configuration.zh.md)

## 3. 初始化本地运行态

```bash
python3 scripts/reset_runtime.py
```

初始化成功后，会重建干净的本地 SQLite 数据库。

## 4. 启动 Web

```bash
python3 app.py
```

默认访问地址：

- `http://127.0.0.1:18080`

## 5. 登录

当前示例配置的默认密码是：

- `dp_1234`

如果你准备正式使用，请先生成自己的密码哈希：

```bash
python3 scripts/hash_password.py 'your-new-password'
```

然后把结果填到：

- [`config/app.json`](../config/app.json)

中的：

- `auth.password_hash`

## 6. 重置 demo 数据

如果你想把项目恢复到“演示状态”，执行：

```bash
python3 scripts/reset_fixture.py
APP_CONFIG_PATH=config/app.fixture.json python3 scripts/scan.py
```

这样你进入页面后会看到：

- 1 个待确认视频
- 1 个 PSD Issue

## 7. 手工运行扫描

如果你想主动刷新一次扫描结果：

```bash
python3 scripts/scan.py
```

如果你想使用别的配置文件：

```bash
APP_CONFIG_PATH=config/app.fixture.json python3 scripts/scan.py
```

## 8. 手工运行归档

归档只会处理两类内容：

- 在页面上被标记为 `approved` 的视频
- 在页面上被标记为 `approved_delete` 的 PSD

执行命令：

```bash
python3 scripts/apply.py
```

## 9. 推荐的真实使用方式

对于真实 NAS 环境，推荐流程是：

1. 先配置自己的源目录、备份目录和数据库路径
2. 启动 Web
3. 先手工运行一次扫描，确认识别是否正确
4. 再在群晖上配置定时扫描和定时归档

## 下一步

继续阅读这些文档：

- [配置说明](configuration.zh.md)
- [Docker 部署指南](docker-deployment.zh.md)
- [群晖部署指南](synology-deployment.zh.md)
- [排错指南](troubleshooting.zh.md)
