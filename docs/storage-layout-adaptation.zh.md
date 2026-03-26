# 存储结构适配说明

本文不是教你改“目录路径”，而是教你在存储结构不一致时，应该去哪里改代码。

这个项目目前假设：

- 成品视频放在 `output`
- 封面放在 `cover` 或 `pic/cover`
- 字幕放在 `subtitle`
- 素材放在 `resource/video`、`resource/pic` 或 `video`
- 目录里可能混有 `.DS_Store`、`._xxx`
- `.fcpbundle` 和 `*_common` 应跳过

如果你的结构不一样，重点看下面这些位置。

## 1. 跳过哪些目录

代码位置：

- [`core/archive_engine.py`](../core/archive_engine.py)

关键函数：

- `should_skip_directory`

你可以在这里改：

- 是否跳过 `.fcpbundle`
- 是否跳过 `*_common`
- 是否跳过其他公共目录

## 2. 如何找到导出视频

代码位置：

- [`core/archive_engine.py`](../core/archive_engine.py)

关键函数：

- `get_output_anchor`
- `scan_to_database`

当前逻辑是：

- 只把位于 `output` 目录下的视频当成导出候选

如果你的导出目录不叫 `output`，要改这里。

## 3. 如何识别视频编号

代码位置：

- [`core/archive_engine.py`](../core/archive_engine.py)

关键函数：

- `extract_numeric_code`

当前默认识别这种形式：

- `802_4_5_11_xxx.mp4`

如果你的文件名规则不同，比如：

- 用短横线
- 用空格
- 不带固定数字段

需要改这里。

## 4. 如何匹配封面、字幕、素材

代码位置：

- [`core/archive_engine.py`](../core/archive_engine.py)

关键函数：

- `gather_related_files`
- `collect_matching_files`

这里控制：

- 去哪些目录找
- 哪些扩展名算封面
- 哪些扩展名算字幕
- 哪些扩展名算素材
- 如何根据视频编号反向匹配文件

## 5. 归档目录结构

代码位置：

- [`core/archive_engine.py`](../core/archive_engine.py)

关键函数：

- `build_backup_dir`

当前输出格式是：

- `backup_root/YYYY/MM/channel/category/topic/video_stem/`

如果你希望改成年月合并，或者减少层级，就改这里。

## 6. 数据库存储结构

代码位置：

- [`core/schema.sql`](../core/schema.sql)

如果你只是改扫描规则，一般不用动数据库。

只有在你真的要扩展新状态、新类型时，才改这里。

## 7. 页面如何显示这些数据

代码位置：

- [`app/views.py`](../app/views.py)
- [`web/templates/videos.html`](../web/templates/videos.html)
- [`web/templates/issues.html`](../web/templates/issues.html)

如果你只想改展示样式，看模板就够了。

如果你想改筛选逻辑或页面行为，要看 `views.py`。

## 8. 给 AI 的最短提示词建议

如果你想让 AI 帮你改适配规则，可以直接告诉它：

1. 我的导出目录不叫 `output`
2. 我的文件名不是 `802_4_5_11_xxx`
3. 我的封面/字幕/素材目录结构如下
4. 请修改这些文件：
   - `core/archive_engine.py`
   - 必要时 `core/schema.sql`
   - 必要时 `web/templates/videos.html`

这样 AI 更容易快速定位。

## 最小原则

如果只是路径不同，改配置，不改代码。

如果只是目录名不同，优先改 `archive_engine.py` 中的扫描逻辑。

不要一开始就把扫描规则做成极度通用的 DSL，这会让项目复杂度上升很多。
