# P07-01：本地 Skill 发现

实现日期：2026-12-14。本项完成目录发现、Frontmatter 校验、来源覆盖、诊断及只读目录展示；不注入模型 Prompt，不启用 Skill，不执行其脚本。P07-02 接入模型选择和按需内容，P07-03/04 实现生命周期和安装校验，P07-05 完整联调管理页面。

## 当前能看到什么

重启后端和桌面，能力页会出现内置示例 `workspace-overview`，显示“已发现，未启用”和来源。页面只展示本地元数据；未开放的启停、编辑、删除及安装动作不展示为可操作功能。发现错误可展开“发现诊断”，不把错误清单静默当成成功安装。

能力页按当前会话查询工作区层；切换会话后旧扫描响应会被丢弃，避免旧项目目录覆盖当前视图。本文不将只读目录展示表述为 P07-05 所有管理功能已完成。

## 三层目录和覆盖顺序

| 来源 | 默认位置 | 优先级 |
|---|---|---|
| 内置 builtin | Python 包内 `yanagent/skills/builtin/` | 最低 |
| 用户 user | `<YanAgent 数据目录>/skills/<sha256(user_id) 前24位>/` | 中间 |
| 工作区 workspace | `<当前会话授权工作区>/.yanagent/skills/` | 最高 |

用户库按可信用户隔离，同一用户的 Agent 共享用户层；工作区层依当前 user/agent/session 的工作区授权查找。默认数据目录为 `~/.yanagent`，专属数据目录覆盖仍走现有配置。只读 API 的 `roots` 返回本次实际目录及 missing/scanned/incomplete 等状态。未创建的目录不会在扫描时自动建立。

只扫描准确命名的 `SKILL.md`，推荐结构如下：

```text
当前工作区/
└─ .yanagent/
   └─ skills/
      └─ project-notes/
         ├─ SKILL.md
         └─ references/
```

可以把多个 Skill 放在集合子目录内。目录一旦包含自己的 SKILL.md，就停止向其内部递归；references/scripts 等内部资源不会被误提升为顶层 Skill，即使外层清单无效也不提升内部资源。普通 README.md、根目录其他 Markdown、隐藏目录、node_modules、venv 和 __pycache__ 不作为额外 Skill 扫描。

- 不同层有效同名项按“工作区 > 用户 > 内置”覆盖，传入来源的排列顺序不改变明确的层级；响应中保留覆盖来源和路径。
- 无效高层文件被诊断、跳过，不能覆盖合法下层版本；页面明确展示最终来源。
- 同一层有多份有效同名项时，阻止该名称及其下层回退，不按偶然遍历顺序任意挑选。更高层唯一、有效的定义可显式覆盖这个冲突。
- 裸 Path 形式的 `SkillLoader.discover([...])` 作为可信开发接口统一视为 custom 同层，重名也按冲突处理；应用使用命名的 SkillRoot，来源不接受 Frontmatter 自我声明。
- 默认不读取 CowAgent、Codex 或其他产品的 Skills 库；HTTP 也不能指定任意扫描根。

## SKILL.md 格式

```markdown
---
name: project-notes
description: >-
  用户要求概览当前项目、整理配置和入口说明时使用。
  根据实际文件说明，不猜测未读取的内容。
version: "1.0.0"
metadata:
  tags: [project, files]
---

# 项目说明

先确认当前工作区，再读取 README 和实际配置。
明确区分已读取事实与待确认事项。
```

- name 为 1～64 位小写 ASCII 字母、数字和单个连接符，不能以连接符开头/结束，不允许连续连接符，必须与 SKILL.md 所在目录名称完全一致。
- description 必须为非空字符串，去除首尾空白后最多 1024 字符；多行描述归一为空格分隔。列表、布尔值及数字不自动转成说明字符串。
- version 可选，要求最多 80 位字母/数字/点/下划线/连接符/加号组成的字符串，数字式版本号应加引号。描述含冒号、# 或 YAML 易混淆标量时也应加引号。
- 支持 UTF-8/BOM、LF/CRLF、引号、注释、折叠/保留换行标量及有界嵌套 JSON 类型元数据。使用 PyYAML SafeLoader 的受限子集；禁止重复键、非字符串键、锚点、别名、显式标签、非有限数及日期对象，不做“YAML 解析失败后改成按冒号拆分”的降级。
- 头部最多 16 KiB，标量最多 4096 字符，嵌套最多 12 层，解析事件/JSON 节点有上限。正文不会在本阶段发送给模型；元数据中的 enabled/source/依赖/权限字段不授予运行权限或修改可信来源。

## 读取边界、版本与状态

每来源默认最多遍历 1024 个目录条目、128 个有效 Skill、6 层目录、2 MiB 清单字节；单文件最大 256 KiB。超过目录/数量/深度/总字节/期限限制时，本来源部分候选全部放弃，返回 complete=false 和诊断，不把部分列表当完整覆盖结果。单个语法错误、错误编码或超大清单只跳过该项，其他合法项继续可见。

沿用固定路径/文件句柄策略，拒绝符号链接、Windows Junction、硬链接别名和特殊文件；读取前后核对大小及修改时间。每来源约三秒的期限在目录检查点和读后检查，不保证可中断底层系统文件 I/O；不将普通目录边界描述成操作系统沙箱。

发现对象保存不可变正文、可信来源和原始字节 SHA-256 revision；可选的作者版本只作显示标识，不代替内容散列。元数据访问返回副本，并发扫描不共享 last_result 或跨会话缓存。重新读取能看到磁盘变化，但本项尚未建立运行中 Skill 选择/版本记录、生命周期配置或文件监视热刷新。

## 只读 API

`GET /api/skills?session_id=<当前会话>` 返回 skills、diagnostics、overrides、roots、complete 和 discovery_only。需要桌面进程工作区凭证，拒绝任意 root/path 参数及其他 Agent ID。省略 session_id 使用该身份默认工作区；用户层与内置层仍可发现。

目录条目返回 name/description/source、revision/显示版本和位置；enabled=false、discovery_only=true、deletable=false 表示本地发现完成，不能据此声明已经启用或安装。正文与未知扩展字段不进入目录 JSON，诊断不回显 YAML 原文，文件名控制字符经过清理。每次响应独立构造，不修改配置、文件或模型上下文。

## 文件与验证

- `skills/frontmatter.py`：受限 YAML 和字段校验。
- `skills/loader.py`：有界遍历、诊断、版本及来源合并；保留 Prompt/安装阶段的明确未实现入口。
- `skills/service.py`：可信用户库及会话工作区根。
- `skills/builtin/workspace-overview/SKILL.md`：内置格式示例；pyproject.toml 声明内置清单 package-data。
- `chat.py`/`app.py` 和桌面 API/能力页：只读目录与真实元数据状态。
- `tests/test_skill_discovery.py`：31 项专项。`scripts/smoke-skills-renderer.py`：临时 Edge 实际页面验收。

本机已安装并使用 PyYAML 6.0.4 验证，依赖声明为 `>=6.0.2,<7`。最终全量 **410 项离线测试通过**，本机运行 **54.401 秒**；完整桌面构建通过。Renderer 在独立 Edge 中验证两个会话的对应工作区元数据、用户层与工作区层标签、坏清单诊断、未启用只读状态，且没有启停/安装请求。人工元数据即使声明 source=workspace、enabled=true，也没有改变可信用户来源和未启用状态。

全仓 Renderer tsc 仍仅有既存 ChannelsPage 图标 size 类型及重复 user_seq，未把 Vite 构建说成全仓类型通过。Windows 硬链接/Junction 和回环 HTTP 已实测；POSIX 真机、Python wheel/Electron 打包、本项真实模型 Skill 调用未验。模型调用属于下一项，已有测试断言扫描不会执行脚本、不会把描述和正文偷偷加进模型请求。

## 参考与剩余范围

只读参考 CowAgentByYan HEAD `1fa66340` 的 `agent/skills/loader.py`、`frontmatter.py`、`types.py` 和 manager 的来源入口。保留集合扫描/遇清单停止递归的思路，独立采用严格必填项、安全路径和覆盖诊断，不复制列表/布尔字段强转、缺 name 猜目录、语法失败容错、跟随外部链接及相关产品专用行为。

本阶段不安装或自动执行依赖，不提供正文/参考资源加载工具、Prompt 注入、生命周期写入和启停管理。后续 Prompt 接入需保留 revision、来源和完整性诊断，不把只读目录快照等同于已使用 Skill 的 Run 记录。P07 整体验收仍待 P07-02～05。
