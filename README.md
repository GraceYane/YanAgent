# YanAgent（核心能力待实现版）

YanAgent 是从 CowAgent 的桌面产品外壳中抽出的学习脚手架。项目保留 Electron + React 界面和一个可启动的轻量 Python 后端，但有意移除了成熟 Agent 项目最关键的实现。

你的目标不是调用现成 CowAgent 代码，而是按照这里预留的接口，亲手完成一个可持续执行、能调用工具、能管理上下文、能扩展 MCP/Skills、能运行多 Agent 的 Agent Runtime。

## 当前能做什么

- 启动 Python 骨架服务并通过 `/api/health` 健康检查。
- 启动 CowAgent 风格的 Electron/React 桌面界面。
- 配置 OpenAI-compatible 模型后，在聊天框发送消息并流式显示真实回答，也可停止生成。
- 启动后自动初始化独立的 `~/.yanagent/yanagent.db`，Schema v5 保留会话/运行数据并加入产物索引。
- 后端已能创建、分页、重命名、置顶和删除会话，并以事务保存完整消息历史。
- 普通与流式聊天会自动落库；同一 Session 的下一轮模型调用会携带先前完整历史。
- 桌面会话列表、历史分页、用户消息时间线、重命名、置顶、删除和重新生成已接到 SQLite。
- Session/Message/Run 强制使用用户、Agent 和 Session 归属；并发消息写入保持唯一序号，启动时恢复遗留 Run 为中断状态。
- 工具系统已支持严格定义与注册、本机时间、受限计算器、工作区文件/命令、联网和当前聊天文件发送，共 15 个默认工具；`deny / ask / allow`、作用域和桌面确认继续生效，`/api/tools` 接通真实目录。
- 普通与流式模型请求已统一组装可信身份、系统规则、工具说明、完整历史和当前输入，并向模型发送真实工具 Schema；两条路径共用多工具 Agent Loop、消息配对、累计 Usage、最大轮数、总超时、单工具超时和连续失败限制，独立只读调用可有界并行，流式路径发送工具和产物事件。
- 阅读各核心模块的接口、TODO 和验收条件，逐步替换占位实现。
- 使用 Python 普通/流式 Provider 或离线 Fake Provider；配置、SSE、取消和错误已接到桌面 HTTP 契约。

## 已移除的核心实现

| 模块 | 入口 | 当前状态 |
|---|---|---|
| Agent 执行循环 | `yanagent/runtime/agent_loop.py` | P04 已完成非流式/流式多工具顺序执行、消息配对、累计 Usage、运行限制、桌面工具卡片、历史过程还原与真实模型工具闭环 |
| 运行时调度 Bridge | `yanagent/runtime/bridge.py` | 接口保留，实现为空 |
| Session 与上下文 | `yanagent/storage/`、`yanagent/sessions/`、`yanagent/chat.py` | P02 已完成聊天落库、重启恢复、完整历史、桌面管理、强归属和 Run 中断恢复 |
| 模型适配层 | `yanagent/models/openai_compatible.py`、`yanagent/chat.py` | P01-05 已接通普通与流式桌面消息、增量组装和安全错误 |
| 最小流式 Runtime | `yanagent/runtime/streaming.py`、`yanagent/events.py`、`app.py` | 常驻事件循环、Run 隔离、SSE 回放、基本取消、流式工具轮次与终态清理已完成 |
| 工具系统 | `yanagent/tools/manager.py`、`validation.py`、`permissions.py`、`examples.py` | P03 已完成注册、安全示例、统一执行、权限和桌面工具列表；P04 已接入普通/流式多工具循环及桌面卡片，确认 UI 待 P05-03 |
| Prompt 与上下文 | `yanagent/context.py`、`yanagent/chat.py` | P04-01 已统一身份、系统规则、工具说明、完整历史、当前输入和普通/流式 Provider 参数 |
| 长期记忆 | `yanagent/memory/service.py` | 接口保留，实现为空 |
| MCP Client | `yanagent/mcp/client.py` | 接口保留，实现为空 |
| Skills | `yanagent/skills/loader.py`、`frontmatter.py`、`service.py` | P07-01 已实现本地发现、校验、来源覆盖和只读目录；Prompt/按需加载、启停与安装仍待后续阶段 |
| Multi-Agent | `yanagent/multi_agent/coordinator.py` | 接口保留，实现为空 |
| 多渠道接入 | 未复制 | 需要后续自行设计 |

原项目的 `agent/`、`bridge/`、`models/`、`channel/`、`plugins/`、`skills/` 等后端实现均没有复制进来，因此无法通过改一个 import 偷用原实现。

## 从源码启动

### 只启动后端骨架

项目当前已经创建了本地 `.venv`。如果以后换电脑或删除了它，请先用任意可用的 Python 3.10+ 重建：

```powershell
python -m venv .venv
```

本机的系统 `python` 命令若仍指向 Windows Store 占位程序，可以改用现有 Anaconda：

```powershell
& "D:\AAADownload\pAnaconda\install_path\python.exe" -m venv .venv
```

启动后端：

```powershell
cd C:\Users\1\Documents\ChatGPT\langgraph\code\YanAgent
.\.venv\Scripts\python.exe app.py
```

浏览器访问 `http://127.0.0.1:9876/api/health`，应得到 JSON 健康状态。

可通过环境变量改变端口：

```powershell
$env:YAN_WEB_PORT = "9899"
.\.venv\Scripts\python.exe app.py
```

### 启动桌面端

第一次运行先安装前端依赖：

```powershell
cd C:\Users\1\Documents\ChatGPT\langgraph\code\YanAgent\desktop
npm install
npm run dev
```

后端在 PyCharm 里启动并停在调试状态后，**另开一个终端**启动桌面前端：

```powershell
cd C:\Users\1\Documents\ChatGPT\langgraph\code\YanAgent\desktop
npm run dev:external
```

它会启动 Electron 桌面端，并连接你已经在 PyCharm 里启动的外部后端。调试时先启动后端，再运行这个命令。

Windows 可以使用项目根目录的两个双击入口，自动触发后端启动，再启动桌面，无需手动点击 Run/Debug：

- **`start-run.bat`**：向 PyCharm 发送 Shift+F10，普通运行后端，不接入断点调试器。
- **`start-debug.bat`**：向 PyCharm 发送 Shift+F9，调试运行后端，断点仍由 PyCharm 管理。

使用前保持 PyCharm 已打开 **YanAgent** 项目，顶部选中 **YanAgent Backend Debug** 配置（两个入口使用同一个配置）。采用 PyCharm 默认 Windows 快捷键；若更改过键位，需要恢复上述快捷键。脚本按项目标题和 PyCharm 进程定位窗口。IDE 有弹窗时先关闭，脚本与 PyCharm 使用相同权限；启动瞬间不要切换窗口或运行配置。配置已改但尚未保存时先保存 IDE 设置，脚本读取的是磁盘上的配置快照。

脚本检查 Node/npm、桌面依赖和运行配置，触发 IDE 后最多等待约 20 秒监听，再执行 `npm run dev:external`。Debug 停在启动断点时仅提示后继续启动桌面，不会结束后端或触发健康恢复；普通 Run 启动失败则停止。已有本项目 Electron 时复用其窗口。切换 Run/Debug 前先在 PyCharm 停止原后端，端口被占用时脚本会拒绝重复启动。

默认连接 `9876`；自定义端口使用 `YANAGENT_EXTERNAL_BACKEND_PORT`，并将 PyCharm 配置中的 `YAN_WEB_PORT` 设为同一端口。启动失败会保留窗口供查看日志。两个 BAT 都支持 `--check`：只检查环境、配置、PyCharm 窗口定位和健康接口，不激活窗口、不发送快捷键、不启动后端或桌面；健康检查返回 0 表示就绪，1 表示无响应。


桌面端会自动从上一级目录启动 `app.py`。已有 `node_modules` 时，后续只需要执行 `npm run dev`。

## 推荐开发顺序

当前开发进度以 [开发需求与实施计划](docs/DEVELOPMENT_REQUIREMENTS.md) 为准；P06-01～06 和 P07-01 已实现，下一项 P07-02，P05/P06 的整体产品验收仍有待补项。

P07-01 已接通 [本地 Skill 发现](docs/P07_01_LOCAL_DISCOVERY.md)：工作区 `.yanagent/skills/<name>/SKILL.md` 覆盖当前用户库，再覆盖内置库；校验必填 Frontmatter，报告无效文件和重名。重启后端与桌面可在能力页看到内置 `workspace-overview` 及当前会话目录，标记“已发现，未启用”。当前不向模型注入 Skill，也不提供启停安装。新增 31 项专项、全量 410 项离线测试、完整桌面构建及独立 Edge 只读目录烟测通过。

P06-06 已接通 [产物与并行](docs/P06_06_ARTIFACTS_PARALLEL.md)：文件写入、编辑或下载后自动收录；命令生成的文件可通过 `send_file` 展示为聊天卡片，并在产物页预览、下载、置顶和改显示名。重启后端及桌面后，可以试“在当前工作区生成报告.md，写一段项目说明，并把文件发给我”。本次新增 31 项专项、全量 379 项离线测试及完整桌面构建通过，独立 Edge 中的实际产物界面点击通过。

以 [开发需求与实施计划](docs/DEVELOPMENT_REQUIREMENTS.md) 为后续开发的主要依据，按任务编号逐项推进。

1. P01：统一数据结构、配置、单模型调用与桌面流式聊天。
2. P02：Session 持久化、多轮历史与会话管理。
3. P03：最小工具系统与权限基础。
4. P04：模型与工具循环执行的 Agent Loop。
5. P05：Bridge 调度、上下文管理、取消与运行稳定性。
6. P06～P10：多模型、完整工具、Skills、MCP、记忆知识库和 Multi-Agent。
7. P11～P12：Web、多渠道、定时、桌面交付与功能对照验收。

P01～P04 均已完成。P01 阶段验收见 [P01 验证与文档](docs/P01_06_VERIFICATION.md)；P02 实现见 [数据库基础](docs/P02_01_DATABASE.md)、[会话与消息存储](docs/P02_02_SESSION_STORE.md)、[历史与上下文接通](docs/P02_03_HISTORY_CONTEXT.md)、[桌面会话联调](docs/P02_04_DESKTOP_SESSIONS.md)和[隔离与恢复](docs/P02_05_ISOLATION_RECOVERY.md)；P03 实现见 [工具注册与统一 Schema](docs/P03_01_TOOL_REGISTRY.md)、[安全示例工具](docs/P03_02_SAFE_TOOLS.md)、[统一工具执行](docs/P03_03_TOOL_EXECUTION.md)、[工具权限基础](docs/P03_04_PERMISSION_FOUNDATION.md)和[工具列表与阶段验收](docs/P03_05_TOOL_INTERFACE.md)；P04 实现见 [Prompt 与上下文组装](docs/P04_01_PROMPT_CONTEXT.md)、[非流式 Agent Loop](docs/P04_02_NON_STREAMING_LOOP.md)、[多调用与限制](docs/P04_03_MULTI_CALL_LIMITS.md)、[流式循环](docs/P04_04_STREAMING_LOOP.md)和[桌面与持久化联调](docs/P04_05_DESKTOP_PERSISTENCE.md)。以上为早期阶段文档入口，最新阶段和测试证据见本文当前进度及开发需求文档。

可在项目根目录运行本次配置演示（使用无效测试密钥，不请求网络）：

```powershell
.\.venv\Scripts\python.exe -X utf8 -m examples.config_demo
.\.venv\Scripts\python.exe -X utf8 -m examples.provider_demo
.\.venv\Scripts\python.exe -X utf8 -W error -m scripts.verify_p01_real_api
.\.venv\Scripts\python.exe -X utf8 -m scripts.verify_p04_real_tool
```

阶段导航见 [实施路线摘要](docs/IMPLEMENTATION_ROADMAP.md)，每次需求的实际开发记录追加到 [workProcess.md](workProcess.md)。

求职参考见 [目标岗位与开发成果映射](docs/TARGET_ROLES.md)。技术实现以 CowAgentByYan 为依据；后续需求与岗位要求重合时，在开发记录详细沉淀实现、设计取舍和验证证据。

## 验证骨架

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m compileall app.py yanagent
```

前端验证：

```powershell
cd desktop
npm run build
```

## 与 CowAgent 的关系

桌面界面来自 CowAgent，遵循仓库中的 MIT License。YanAgent 的 Python Agent 核心不是 CowAgent 实现的改名副本，而是专门为重新实现而准备的空骨架。
