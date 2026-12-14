# 需求文档在 docs/DEVELOPMENT_REQUIREMENTS.md

# 并且开发的时候会遵守AGENTS.md 里边的约定
# YanAgent 开发记录

后续每次完成一个需求，都在本文件末尾追加记录。历史记录按时间顺序保留。

## 2026-10-20：建立需求开发记录约定

### 需求

每次处理 YanAgent 的需求后，将实际完成的工作记录到 `workProcess.md`。

### 完成内容

- 初始化本开发记录文件，明确后续采用追加记录的方式。
- 新增项目级 `AGENTS.md`，将开发记录要求写入项目约定，供后续开发时遵守。
- 约定记录包含日期、需求、完成内容、涉及文件、验证结果及未完成事项。

### 涉及文件

- `AGENTS.md`
- `workProcess.md`

### 验证结果

- 已确认原 `workProcess.md` 为空，本次初始化没有覆盖已有内容。
- 本次仅新增开发约定和记录文档，无运行逻辑变更。

## 2026-10-20：制定开发需求与实施计划

### 需求

以用户提供的 CowAgentByYan 核心功能整理为最终目标，制定 YanAgent 后续开发依据，让阶段顺序、具体任务和验收流程清晰可查。

### 完成内容

- 读取用户提供的目标文本，核对 YanAgent 现有骨架、客户端调用方式和参考仓库 Git 基线。
- 新增 `docs/DEVELOPMENT_REQUIREMENTS.md`，定义 P01～P12 的依赖、子任务、验收标准和当前进度。
- 详细拆分第一个大阶段“单模型聊天链路”，明确下一项为 P01-01“完善统一消息数据结构”。
- 纳入核心运行时、Skills、MCP、记忆知识库、Multi-Agent、Web、多渠道、定时与桌面交付，明确最终使用功能对照清单验收。
- 统一 README、路线摘要和项目约定的文档入口，后续按同一份需求推进。

### 涉及文件

- `docs/DEVELOPMENT_REQUIREMENTS.md`
- `docs/IMPLEMENTATION_ROADMAP.md`
- `README.md`
- `AGENTS.md`
- `workProcess.md`

### 验证结果

- 已核对阶段依赖、任务编号、功能覆盖和本地文档链接；所有业务阶段保持“未开始”。
- 本次只修改文档，无运行逻辑变更，无需运行业务测试。

### 后续事项

- 按 P01-01 开始实现数据契约，当前尚未开展业务代码开发。

## 2026-10-20：追加目标岗位参考与开发成果记录规则

### 需求

保存用户提供的小米、字节用户增长、抖音 Agent 研发、腾讯 Agent 研发和微信小程序 Agent 青云课题要求。技术实现继续参考 CowAgentByYan，后续开发与岗位要求重合时详细记录。

### 完成内容

- 新增 `docs/TARGET_ROLES.md`，归档五组岗位原文并建立稳定的岗位和条款编号。
- 将现有 P01～P12 任务映射到协议、上下文、工具、执行循环、MCP、Skills、记忆、Multi-Agent、质量和成本等岗位关注点。
- 明确 daemon/云端、Sandbox、MCP Server、Hook、Verification Loop、Planning、Reflection、质量场景及 Text-to-Skill 等能力差距，保持原有复现范围与顺序。
- 补充后续记录模板：对应条款、重合范围、具体实现、设计取舍、验证证据、实际难点、指标、面试事实和剩余差距。
- 更新 `AGENTS.md` 的长期约定与文档导航，需求文档升为 v1.1。

### 涉及文件

- `docs/TARGET_ROLES.md`
- `docs/DEVELOPMENT_REQUIREMENTS.md`
- `docs/IMPLEMENTATION_ROADMAP.md`
- `README.md`
- `AGENTS.md`
- `workProcess.md`

### 验证结果

- 核对五组岗位归档、任务关联和能力边界；业务阶段仍为未开始，下一项仍为 P01-01。
- 本次只更新参考文档与开发约定，无运行逻辑变更，不运行业务测试。

### 岗位要求关联与实践证据

- 对应条款：XM-要求6、DYG-要求4、DYQ-要求4中的方案记录与结构化表达部分。
- 实际完成：建立岗位条款与开发任务的追溯关系，以及后续技术证据记录模板。
- 实践边界：本次仅形成文档和规范，尚不构成 Agent 编排、MCP、Multi-Agent、企业落地或性能优化的实现证据。

### 后续事项

- 按 P01-01 开发数据契约，并记录其与统一协议相关岗位要求的实际重合范围。

## 2026-10-20：P01-01 统一数据契约

### 需求

开始 P01，完成 P01-01：统一消息、工具请求、工具结果、模型响应、任务输入及任务结果；支持 Assistant 工具调用、身份字段、JSON 保存/还原和必要校验，并用四条工具对话消息验收。

### 完成内容

- 完善六种标准库数据类：`Message`、`ToolCall`、`ToolResult`、`ModelReply`、`RunRequest`、`RunResult`，为字段和接口补充中文说明，保持原有最小构造方式兼容。
- `Message` 增加 `tool_calls` 和 `is_error`；`ModelReply.to_message()` 保留 Assistant 发起的调用；`ToolResult.to_message()` 保留结果引用与错误标记。
- 请求和结果统一提供 `user_id / agent_id / session_id / request_id`：用户归属、执行 Agent、持续会话、单次 Run 分开表示；请求 ID 默认待 Bridge 分配。
- 增加 `JsonContract` 的 `to_dict / from_dict / to_json / from_json` 和 `ContractValidationError`；构造、还原、保存时校验；未知字段、缺失字段、非法嵌套参数等不会被静默忽略。
- 校验标准 JSON 类型、有限数字、字符串键和循环引用；拒绝重复 JSON 键，避免信息隐式丢失。序列化结果和反序列化输入做独立拷贝，减少消息内容互相污染。
- 用量支持未知值，与零明确区分；用量和轮数拒绝负数及布尔值；Run 结果区分完成、失败、取消和中断终态。
- 新增 `validate_conversation()` 检查跨消息工具配对：孤立/重复结果、遗漏结果、重复调用 ID 和结果未齐即插入普通消息会报错；允许同组结果乱序返回；运行中可显式允许尾部未完成调用。
- 新增离线四消息示例及实现说明，更新 P01 阶段和 P01-01 子任务进度。P01 仍为进行中。

### 参考实现与设计取舍

- 阅读 CowAgentByYan 的 `agent/protocol/message_utils.py`：`_repair_tool_use_adjacency()` 和 `drop_orphaned_tool_results_openai()` 处理调用/结果不完整的历史；本任务吸收完整配对约束，采用显式验证，不在数据层补造结果或删除消息。
- 阅读 `agent/protocol/agent_stream.py` 的流式取消和用量读取片段：取消可能产生部分输出，且供应商用量并不总在同一位置返回。因此保留空内容、未知用量和中断终态的表达能力，具体策略留给运行时。
- 延续骨架的标准库 dataclass，当前不引入外部验证库；在共同转换入口中验证，避免各 Provider 和存储层各写一套字段规则。
- 内部工具参数保持 JSON 对象，当前使用独立 tool 角色；供应商 JSON 字符串参数、Claude tool_use/tool_result 等差异由后续适配器转换。
- 单条消息字段校验与整段历史配对校验分开：数据库可以独立读取 Tool 消息，完整上下文在交给模型前再检查整体一致性。

### 涉及文件

- `yanagent/contracts.py`
- `tests/test_contracts.py`
- `examples/__init__.py`
- `examples/contracts_demo.py`
- `docs/P01_01_CONTRACTS.md`
- `docs/DEVELOPMENT_REQUIREMENTS.md`
- `docs/IMPLEMENTATION_ROADMAP.md`
- `docs/TARGET_ROLES.md`
- `README.md`
- `workProcess.md`

### 验证结果

- `.\.venv\Scripts\python.exe -m unittest discover -s tests -v`：23 项通过，包括 20 项新增契约测试和 3 项原有骨架测试。
- `ContractRoundTripTests.test_four_messages_keep_tool_request_and_result`：四消息 JSON 往返相等，工具参数及调用 ID 关联保持一致。
- `ConversationValidationTests`：多轮调用、同组结果乱序、孤立/重复/缺失结果和显式未完成尾部规则通过验证。
- `ContractValidationTests`：角色与字段限制、非法身份、用量/轮数、非 JSON 数据、重复键、后续修改对象的再校验、错误信息不回显正文均通过验证。
- `.\.venv\Scripts\python.exe -X utf8 -W error -m examples.contracts_demo`：离线示例成功，输出中文及完整四消息，明确未调用模型、未执行工具。
- `.\.venv\Scripts\python.exe -W error -m compileall -q -f app.py yanagent tests examples`：通过语法检查，警告按错误处理。
- 本次没有修改前端或请求真实模型，不将上述离线测试记为桌面或 API 联调通过。

### 实际问题与处理

- 可变字典即使在构造时合法，后续也可能加入不可序列化值：保存前再次验证，并测试嵌套字段修改后的失败行为。
- Python 的 bool 属于 int 子类：用量和轮数通过精确类型判断避免将 True 当作 1。
- 示例初次运行发现 Windows 路径的 Docstring 触发转义警告，已改为原始字符串；本机默认输出编码造成中文显示错误，示例命令使用 `-X utf8` 后输出正确，未修改系统级编码。

### 岗位要求关联与实践证据

- 对应条款：XM-职责1 的任务接入、上下文和回写基础；DYQ-职责3 的工具协议规范；TX-职责1 的工具调用与执行引擎接口基础。
- 重合范围：实现了后续链路共享的数据表达、工具请求/结果关联及输入边界；尚未实现实际任务调度、工具执行或完整 Agent 架构。
- 具体实现：`Message.tool_calls / tool_call_id / is_error`；`RunRequest / RunResult` 身份；`JsonContract` 的统一转换；`validate_conversation()` 的待完成调用集合和唯一 ID 检查。
- 设计原因：工具调用结果必须能反向关联模型发起的请求，才能恢复可供模型继续使用的上下文；统一格式可把供应商差异留在 Provider，而不是传播到每个模块。
- 验证证据：`tests/test_contracts.py` 的四消息往返、角色限制、嵌套校验和跨消息配对测试；`examples/contracts_demo.py` 的可复现离线输出。
- 难点与取舍：单条 Tool 允许独立存在、完整对话再检查顺序；等待工具结果的运行中尾部与完整历史使用不同验证选项；未知用量不伪装成零；保留 dataclass 的可变性并在保存边界重新检查。
- 指标与结论：23 项测试通过是当前正确性证据；未进行性能、Token 成本、真实模型或用户规模测量，不声称优化收益。
- 面试可讲事实：为自研 Agent Runtime 实现供应商无关的消息与工具数据契约，通过序列化和完整工具调用配对校验保证数据可还原，建立了离线行为测试与演示。
- 剩余差距：字段归属不等于身份认证；结构校验不等于工具 Schema 校验；本任务没有实现 MCP 协议、数据库隔离、Planning 或真实模型调用。

### 后续事项

- P01-01 已完成；下一项为 P01-02 配置与统一错误。
- 后续 Provider/Session/Loop 接入时使用这些契约，按需要补充多模态、流式事件与迁移策略。

## 2026-10-21：P01-02 配置与统一错误

### 需求

按开发计划继续 P01-02，完成模型配置读取和保存、环境变量优先覆盖、字段校验、密钥脱敏，以及配置、认证、限流、超时、服务端错误的统一表达。遵循本次读取到的最新 AGENTS.md：新增每个类和函数均写中文说明；保留用户对约定文件的未提交修改。

### 完成内容

- 新增不可变 `AppConfig`，承载 `model_provider / api_base / model / api_key / request_timeout`，保留骨架的 `host / port / permission_mode` 字段；统一校验类型、枚举、数值范围及文本。配置允许初始未填写，通过 `require_model_ready()` 在未来调用模型前检查完整性。
- 新增 `ConfigStore`，默认只使用 YanAgent 根目录的 `config.json`，支持显式路径和 `YAN_CONFIG_PATH`；文件不存在时返回默认值，坏 JSON、重复键、未知字段明确失败，兼容 UTF-8 BOM。
- 以“默认值 → 文件 → 非空 YAN_* 环境变量”合并配置；环境中的空串占位保留文件值，非法非空覆盖报错。创建实例时捕获环境，每次读取重新加载文件。
- 保存采用局部更新并基于文件层合并，不将环境密钥或环境模型自动写回文件。省略密钥保留、非空替换、空串清除；拒绝把脱敏星号回写成真实密钥。
- 保存前完成校验和序列化，使用同目录临时文件、flush/fsync、os.replace；失败不回退到截断原文件。用故障注入验证落盘与替换失败时原文件保持完整。
- `AppConfig.to_dict()` 完全隐藏非空密钥，对象 repr 不含密钥；统一错误使用固定原因和已知字段，不回显原始值、路径、底层异常正文或供应商响应。
- 新增统一错误层和 `map_http_error()`，区分配置、认证、权限、模型/路径不存在、请求参数、限流、超时、连接和服务端错误。错误码、说明、重试提示和上游状态均可序列化；没有自动重试。
- 新增 26 项离线测试、配置演示、详细验收文档；更新无凭据模板、临时文件忽略规则及阶段状态。P01 仍为进行中，下一项 P01-03。

### 参考实现与设计取舍

- 开发前检查 CowAgentByYan 工作区，对应本次读取的源码没有已跟踪改动；存在用户的未跟踪文档和桌面脚本，均未修改。
- 参考 `config.py` 的环境覆盖、空串占位和敏感字段处理：采用相同的“非空环境优先”规则，但本项目仅接受专属变量、显式解析数字，非法值报错；不输出短密钥或密钥首尾片段。
- 参考 `channel/web/api/config.py` 的“全部校验后应用”和按文件层局部更新：文件配置与生效配置分离，避免环境值污染持久配置；桌面 API 适配继续留在 P01-04。
- 参考 `common/atomic_write.py` 及 `tests/test_root_config_atomic_write.py` 的临时文件替换机制：本次采取替换失败即失败，不提供原地写回退，以保持原文件不被截断的承诺。
- 参考 `models/openai/openai_compat.py` 的 HTTP 状态分类：内部错误不继承某个 SDK，也不保存上游原始 message/body；实际传输异常捕获在 P01-03 完成。
- 仍使用标准库，不为单模型配置引入额外依赖。`permission_mode` 只存储枚举，不提前宣称已实现工具权限；完整运行时和目录隔离继续按原阶段推进。

### 涉及文件

- `yanagent/config/__init__.py`、`yanagent/config/settings.py`
- `yanagent/errors.py`
- `tests/test_config.py`、`tests/test_errors.py`
- `examples/config_demo.py`
- `config.example.json`、`.gitignore`
- `docs/P01_02_CONFIG_ERRORS.md`
- `docs/DEVELOPMENT_REQUIREMENTS.md`、`docs/IMPLEMENTATION_ROADMAP.md`、`docs/TARGET_ROLES.md`
- `README.md`、`workProcess.md`

### 验证结果

- `.\.venv\Scripts\python.exe -X utf8 -m unittest discover -s tests -v`：49 项测试通过，含本次配置测试 22 项、错误测试 4 项及原有 23 项。
- `.\.venv\Scripts\python.exe -X utf8 -W error -m examples.config_demo`：通过；展示环境覆盖、密钥脱敏、局部保存未写回环境密钥、非法超时不覆盖旧值和模拟 HTTP 429 分类。
- `.\.venv\Scripts\python.exe -X utf8 -W error -m compileall -q -f app.py yanagent tests examples`：通过，警告按错误处理。
- `test_failed_fsync_or_replace_preserves_old_file_and_cleans_temp`：分别模拟刷盘和替换失败，原文件字节不变，临时文件清理，公开异常栈不回显模拟底层敏感信息。
- `test_patch_preserves_key_and_never_persists_environment`：读取使用环境值；保存其他设置后重新读取文件，仍保留文件中的密钥和模型。
- `test_masked_display_cannot_overwrite_secret`、`test_secret_redaction_in_display_and_logs`：展示脱敏、日志输出与脱敏占位符回写保护均通过。
- 以上均为离线行为验证，模拟密钥无效；没有真实模型请求、桌面页面联调或 HTTP 接口接入，本次未改前端。
- 对本次新增 Python 文件进行 AST 检查：所有类和函数均有中文 Docstring；本次修改的已跟踪文件通过 `git diff --check`。开发期间发现 `contracts.py` 出现用户补充的身份字段注释，已保留，未纳入本次实现。

### 实际问题与处理

- 首轮测试在当前 Windows 沙箱分配的系统临时目录中遇到 WinError 5，影响临时文件访问及清理。停止该轮测试后，用项目内独立临时目录验证可正常读写，随后测试和演示统一使用此位置并正常清理；未改变系统权限，首轮失败不计为通过。
- `UnicodeDecodeError` 属于 `ValueError` 子类，若通用捕获写在前面会误报读取失败。在自查时调整异常分支顺序，加入非法 UTF-8 测试，确保返回配置格式错误。
- 环境覆盖后的对象不能直接当作文件配置回写：通过文件层局部更新和返回独立生效快照解决，并验证同时存在不同文件/环境密钥的场景。
- 保存展示字典会把星号误当作凭据：密钥全星号校验阻止这一操作，文档要求只提交变更字段。

### 岗位要求关联与实践证据

- 开发任务：P01-02 配置与统一错误。
- 对应条款：XM-职责6 的稳定性与安全基础、XM-职责7 的稳定性与可维护性；DYQ-职责3 的可复用框架工程化；TX-要求1 的 Python 基础与代码质量。现有岗位映射中的模型接入条款，本次只覆盖其配置和错误边界，不覆盖 Prompt 优化、模型原理或真实调用。
- 重合范围：统一配置入口、错误协议、凭据显示边界和失败保护，可供后续 Provider/Runtime 复用。没有企业内部系统接入、团队协作部署或生产合规验收。
- 具体实现：`AppConfig` 的不可变快照和就绪检查；`ConfigStore._read_file/_effective/save/_write_atomic` 分离读、覆盖、保存；`AgentError.to_dict` 与状态分类提供稳定程序接口。
- 设计原因：区分持久值和临时环境值使配置行为可解释；整体校验与原子替换减少失败后配置被破坏的风险；明确错误类型让调用方无需解析自然语言异常来决定反馈方式。
- 验证证据：26 项新增测试和离线演示可复现覆盖优先级、密钥不落盘、坏输入拒绝及失败保留旧文件；共 49 项回归测试通过。
- 难点与取舍：空环境变量不等于主动删除；脱敏展示不可直接回写；配置未填写与远端认证失败分开；错误只给重试提示，是否重试仍需运行时结合副作用决定。为保持原文件完整，替换失败时宁可返回错误。
- 指标与结论：测试证明当前代码在这些本地受控场景下的行为，没有测量可用率、Token 成本、性能提升或真实用户规模，不填写优化百分比。
- 面试可讲事实：为 Agent Runtime 实现可校验的配置管理和统一错误接口，将文件配置与环境覆盖分离，使用原子替换和故障注入测试验证保存失败时保留旧配置，并实现密钥脱敏和回写保护。
- 后续差距：未连接模型 API、未实现请求超时执行和退避重试、未接桌面设置、未提供加密存储/跨进程写锁/完整可观测性；这些基础工作不能写成已完成生产级 Agent 平台。

### 后续事项

- 下一项 P01-03：实现 OpenAI-compatible 非流式 Provider、消息及响应适配和 Fake Provider，将本次配置与错误接入实际调用边界。
- P01-04 接通桌面配置查询/保存与普通聊天；P01-05 再实现流式事件和取消，当前不自动推进。
- 数据目录、并发配置更新、凭据持久化增强和运行时策略按后续相应阶段处理；当前可保存明文密钥，脱敏不等于加密或权限隔离。

## 2026-10-21：P01-03 非流式 Provider 与 Fake Provider

### 需求

根据最新 AGENTS.md 继续 P01-03：实现 OpenAI-compatible 非流式调用，统一消息转换、工具调用解析、结束原因和用量；提供可预设响应序列的 Fake Provider。所有新增/修改的类和函数写中文说明，并在本记录中详细说明开发难点、十分制评分和实现方式。

### 完成内容

- 完善 `ModelProvider` 协议说明，新增 `NonStreamingProvider`，本阶段真实/Fake 实现的流式入口均明确报未实现，不以完整回答伪装流式。
- 实现 `OpenAICompatibleProvider.complete()`，使用 P01-02 配置快照和就绪检查，向 `{api_base}/chat/completions` 发送一次非流式请求，传入认证头及请求超时；不管理会话、不执行工具、不自动重试。
- `prepare_request()` 校验完整对话及工具配对，保留角色/调用 ID，工具参数对象编码成 JSON 字符串，不发送内部 metadata；失败 ToolResult 通过正文包装保留错误语义。供应商无关的工具描述转换为 function Schema。
- `parse_reply()` 将单候选响应还原成 `ModelReply`；严格解析多个 Tool Call，拒绝缺失/重复 ID、损坏 JSON、重复键、非对象参数、错误包络及不支持的旧式调用；不自动生成 ID 或把坏参数补成空对象。
- 结束原因保留原值，空文本但有工具请求视为有效；新增响应格式错误、空响应、明确拒绝三类统一错误。Usage 仅映射明确报告的 input/output/total，未知值不变成零，不伪造总数。
- 新增可注入 `JsonTransport` 及标准库 `UrllibJsonTransport`：后台线程执行阻塞网络操作、等待截止时间、socket 超时、默认 8 MiB 响应限制、禁止自动重定向、关闭响应、HTTP/连接/超时安全错误映射。
- 新增 `FakeProvider`、调用记录及耗尽错误，按预设依序返回结果或抛出统一异常；每轮记录独立输入快照；非法输入不消费预设，耗尽后不重复最后响应。
- 新增默认离线演示及显式 `--live` 入口。离线示例手工填入固定工具结果，不执行工具；真实模式只在用户显式选择时读取配置发出请求，本次未运行。
- 新增 26 项测试，其中 4 项通过回环随机端口执行真实 HTTP；同步更新需求、路线、README、岗位状态和详细验收指南。P01 仍进行中，下一项为 P01-04。

### 参考实现与设计取舍

- 开发前读取最新 AGENTS.md、P01-03 需求、岗位映射和现有契约/配置/错误；YanAgent 当时工作区干净。CowAgentByYan 存在原有未跟踪文档和桌面脚本，与本次参考源码无关，未作修改。
- 参考 CowAgentByYan `models/openai_compatible_bot.py` 的 `_handle_sync_response()`、`_convert_tools_to_openai_format()`、`_convert_messages_to_openai_format()`：吸收供应商格式适配边界，YanAgent 使用 P01-01 内部契约，不在 Runtime 传播厂商 JSON 结构。
- 参考 `models/openai/openai_http_client.py` 的 `_build_headers()`、`_request()`、`_parse_response()`：沿用 Base 拼路径、认证头、超时及 HTTP 分类思路；本次不引入 requests/模型 SDK，不搬入流式、Responses API 或多厂商特性。
- 与参考实现的区别：YanAgent 用统一异常代替返回原始错误正文；请求前拒绝不完整工具历史；响应参数严格解析；不将缺失 Token 用量默认为零；禁止自动重定向，不把凭据带到后续地址。
- 标准库 HTTP + 线程使本阶段无需新增依赖并可复用异步接口，但保留“取消等待不等于强制中断线程”的限制。传输是可替换接口，P01-05 可在此边界完善可取消的流式 I/O，不提前宣称取消闭环完成。

### 涉及文件

- `yanagent/models/provider.py`、`yanagent/models/__init__.py`
- `yanagent/models/openai_compatible.py`、`yanagent/models/transport.py`、`yanagent/models/fake.py`
- `yanagent/errors.py`
- `tests/test_provider.py`、`tests/test_provider_http.py`
- `examples/provider_demo.py`
- `docs/P01_03_PROVIDER.md`
- `docs/DEVELOPMENT_REQUIREMENTS.md`、`docs/IMPLEMENTATION_ROADMAP.md`、`docs/TARGET_ROLES.md`
- `README.md`、`workProcess.md`

### 验证结果

- `.\.venv\Scripts\python.exe -X utf8 -W error -m unittest discover -s tests -v`：75 项测试通过；新增 26 项，原有 49 项通过；没有将未实现业务的骨架测试算为真实模型或 AgentLoop 完成。
- `.\.venv\Scripts\python.exe -X utf8 -W error -m examples.provider_demo`：通过，两轮预设、工具引用和第二轮输入角色顺序正确，明确标注工具结果与 Usage 是固定模拟值。
- `.\.venv\Scripts\python.exe -X utf8 -W error -m compileall -q -f app.py yanagent tests examples`：通过。
- `CodecTests`：消息及失败工具结果转换、Schema 隔离、坏上下文、文本/多工具响应、结束原因、未知/零用量、坏参数/重复 ID、空响应/拒绝和错误包络均通过。
- `ProviderAsyncTests`：配置检查先于网络；真实适配器传入 URL/认证/超时/Schema；Fake 顺序、快照、耗尽、非法输入不消费；阻塞操作在线程中执行；等待超时与取消不自动重试，流式入口明确拒绝。
- `TransportTests`：状态精确分类、HTTPError 关闭、错误栈不含原始敏感片段、DNS/超时分类、受限读取及坏 JSON/编码拒绝。
- `LocalHttpTests`：4 项真实本地 HTTP 测试通过，验证 UTF-8 POST、认证头、文本和工具响应、401/429 无重试、307 不跟随；服务器只监听 127.0.0.1 随机端口，使用虚构密钥，正常关闭。
- 未请求真实外部供应商，未读取或使用用户真实密钥，未运行 `--live`，未改前端或接通 `/message`；本地 HTTP 验证不能替代真实模型联调。

### 难点、评分与实现方式

整体开发难度：**6/10**，属于中等工程难度。分项评分描述各问题自身复杂度，不是累加分数。

| 难点 | 评分 | 容易出现的问题 | 实现方式与证据 |
|---|---|---|---|
| 内部消息与模型协议转换 | 6/10 | 丢失调用 ID、将工具参数对象直接发给接口、遗漏失败语义 | 请求前做完整配对验证；参数编码为字符串，响应反向还原对象；失败工具正文包装；四消息和真实 HTTP 工具响应测试验证 |
| 响应不完整或字段缺失 | 6/10 | 把坏工具 JSON 修成空参数继续执行，把工具型回复误判为空，把未知 Token 当成零 | 严格 JSON 与契约校验；允许无文本的有效工具请求；空、拒绝、格式错误分开；仅映射明确报告的 Usage，保留 finish_reason |
| 异步与资源生命周期 | 7/10 | async 函数内部直接阻塞网络；取消等待后误认为 socket 已停止；超时后盲目重试 | 通过 to_thread 隔离阻塞 I/O，wait_for 限制等待，socket 也设超时，所有响应关闭且不自动重试；测试确认执行线程和异常路径，文档明确后台线程的剩余限制 |
| 可复现的 Fake 模型 | 5/10 | 原消息或预设被修改后污染之前记录；预设耗尽却重复响应掩盖多调用 | 队列每轮消费、响应/输入深拷贝、记录返回副本、耗尽专用错误；用两轮工具历史及变更外部对象测试验证 |
| 统一错误与信息边界 | 5/10 | 原始 HTTP 异常带出 URL/正文/凭据；重定向将认证转发 | 只按 HTTP 状态分类，固定安全文案，不保留错误体，抑制底层异常链打印，禁止自动重定向；真实 307 和错误栈测试验证 |

这里已完成的是非流式适配基础，不包含真正的工具执行、流式拼装、多会话并发或完整停止生成，因此不按完整 Agent Runtime 的难度评分。

### 实际问题与处理

- 本机 Windows 沙箱内创建默认 asyncio 事件循环出现阻塞，终止探测后在经工具审批的普通执行环境中验证 `ProactorEventLoop` 正常，再运行异步测试与本地回环联调；没有修改系统设置或为测试替换产品事件循环策略。
- P01-01 允许合法空 `ModelReply`，但真实模型无文本无工具的响应应可识别：把检测放在真实响应解析边界，Fake 仍可主动预设空结果供后续上层策略验证，避免混淆数据表达能力与调用成功条件。
- 兼容 API 没有统一的 Tool 消息 `is_error` 字段，不能直接把内部字段全量转发：只发送标准字段，错误结果用 JSON 正文表达，并测试原始内部消息不被修改。
- 标准库阻塞 HTTP 无法随异步取消立即强杀线程，这一限制未被隐藏为“取消已实现”；文档指出 DNS/慢速回包及事件循环退出时可能等待线程回收，P01-05 需要继续处理。

### 岗位要求关联与实践证据

- 开发任务：P01-03 非流式 Provider 与 Fake Provider。
- 对应条款：XM-职责1 的模型接入链路基础、XM-职责7 的稳定性与可维护性；DYQ-职责2 的上下文及多工具调用编排基础、DYQ-职责3 的通用协议和调试能力；TX-要求1 的 Python 工程质量、TX-职责1 的工具调用接口基础。模型/Prompt 映射条目中，本次只覆盖模型适配和错误处理，不宣称完成 Prompt 优化或模型原理研究。
- 重合范围：后续 Agent 可复用统一输入/输出及错误接口，Fake 可以稳定复现多轮调用与失败；尚未实现工具实际执行、任务规划、质量工作流或生产部署。
- 具体实现：`OpenAICompatibleProvider` 将配置和协议转换连接到传输；`prepare_request/parse_reply` 作为边界；`JsonTransport` 允许替换网络实现；`FakeProvider.calls/remaining` 支持验证每轮上下文和调用次数。
- 设计原因：模型厂商细节留在适配器，Runtime 面向 `ModelReply`；Tool Call 必须保留请求/结果关联；错误分类让调用方决定策略；可控 Fake 避免联网模型的随机响应导致基础回归不可复现。
- 验证证据：新增 26 项测试及默认示例；真实回环 HTTP 验证传输而非只 Mock 方法；超时/取消通过受控异步替身验证，未当成远端网络可立即取消的证据。
- 难点与取舍：见上表，重点为严格工具参数与未知用量处理、非流式线程 I/O 的取消限制、Fake 状态隔离；暂不自动修复模型输出或在 Provider 层重试，避免隐式改变语义。
- 指标与结论：75 项测试通过是当前受控正确性证据；未测量真实任务成功率、吞吐、Token 成本或生产可用率，没有性能提升数字。
- 面试可讲事实：为 Agent Runtime 实现统一非流式模型适配层，将工具参数与消息格式转换、Usage、错误类型收口，提供确定性 Fake Provider 并用本地 HTTP 服务验证真实请求链路，为后续 AgentLoop 建立可重复测试基础。
- 后续差距：未验证真实模型能力，未接桌面用户链路，未实现 ToolManager/AgentLoop、流式与完整取消、自动退避、多模型切换或完整评测；不能把本阶段写成已完成 Multi-Agent 平台或企业业务落地。

### 后续事项

- 下一项 P01-04：模型与配置接口、`/message` 非流式调用、`inline_reply` 桌面展示和统一错误反馈。
- P01-05 接入流式协议、内部事件及取消生命周期；需优先解决本次记录的后台线程限制。
- 真实外部供应商验收另行记录所用模型与结果；当前仅提供显式 `--live` 入口，未自动使用真实凭据。

## 2026-10-21：P01-04 普通聊天联调

### 需求

按照开发计划完成 P01-04：接通桌面端配置与模型查询/保存接口，让 `/message` 调用 P01-03 的非流式 Provider，并使用现有前端支持的 `inline_reply` 展示完整回答；非法输入和模型调用失败返回明确错误。继续遵循最新 `AGENTS.md`：新增类和函数使用中文说明，关键流程输出带文件名与函数名的中文日志，并记录难点评分、实现方式及岗位重合证据。

### 完成内容

- 新增 `YanAgentApplication` 应用层，将 `ConfigStore`、Provider 工厂和桌面 HTTP 契约隔离开。生产默认创建 `OpenAICompatibleProvider`，测试注入 `FakeProvider`；应用层不依赖 `BaseHTTPRequestHandler`，可以离线验证。
- 接通 `GET/POST /config`：将精简配置映射到复制桌面端的 `ConfigData`，兼容 `bot_type → model_provider`、`agent_permission_mode → permission_mode`；`cow_lang` 和 `use_linkai` 作为尚未进入精简配置的复制 UI 字段不落盘。未知字段失败，不静默吞掉拼写错误。
- 接通 `GET/POST /api/models`：返回单一 `openai-compatible` Provider、密钥/API Base 脱敏状态、模型目录和 Chat 能力；支持 `set_provider`、Chat 的 `set_capability` 及 `delete_provider`。语音、视觉、Embedding、搜索、模型发现和多 Provider 管理未实现时明确拒绝或显示不可编辑，不返回虚假成功。
- 将 `/message` 从固定占位回复改为真实 Provider 调用：校验 `session_id`、消息、stream 类型、Agent 和 P01-04 能力范围；构造一条内部 `Message(role="user")`，调用 `complete(..., tools=[])`，把 `ModelReply` 转成 `stream=false + inline_reply`，并返回 finish reason 与 Usage。
- 对齐了桌面 `chatStore` 的已有兼容分支：前端当前仍发送 `stream=true`，收到 `stream=false` 和 `inline_reply` 后会结束 loading 并一次性写入 Assistant 气泡。本任务没有伪造 SSE，流式按 P01-05 实现。
- 每个消息请求在调用模型前分配 `run-...` 请求 ID；成功和失败日志均可关联该 ID。日志写明 `[chat.py][类.函数]` 或 `[app.py][类.函数]`，记录动作、错误码、Provider 和输出长度，不记录用户消息正文、API Key 或上游响应正文。
- HTTP 层增加 1 MiB 请求上限、严格 JSON 对象解析和错误状态映射；单条消息限制 200,000 字符。空字段、附件、语音、其他 Agent 及意外工具请求均明确失败，避免被当成普通聊天成功。
- 新增 `RequestValidationError` 与 `UnexpectedToolCallError`。配置/请求返回 400，认证 401，权限 403，模型不存在 404，限流 429，超时 504，拒绝 422，连接/响应/上游服务异常 502；正文保留统一安全错误对象。
- 修改 TypeScript API Client：非 2xx 时读取后端安全的 JSON `message`，聊天气泡可以显示“缺少 API Key”“认证失败”“超时”等中文原因，而不只有浏览器状态文本。
- 健康状态从 `not_implemented` 更新为 `non_streaming_chat`；AgentLoop 的占位测试仍保留，防止将本次普通单轮调用误写成完整工具循环已实现。
- 新增 10 项 P01-04 行为测试、接口说明和手工验收步骤；同步更新需求勾选、路线、README 和岗位状态。P01 仍是进行中，下一项为 P01-05。

### 调用流程与设计取舍

```text
Electron/React chatStore
  → POST /message（stream=true）
  → YanAgentHandler：正文边界、JSON、HTTP 错误
  → YanAgentApplication：业务字段和阶段能力校验
  → ConfigStore.load()：当前生效配置快照
  → ProviderFactory(config)
  → OpenAICompatibleProvider.complete([User Message], tools=[])
  → ModelReply
  → {stream:false, inline_reply, request_id, finish_reason, usage}
  → chatStore 完成当前 Assistant 气泡
```

- 没有把模型调用直接写进路由分支：HTTP 只做传输，应用层做请求语义和配置适配，Provider 继续只负责模型协议。这使测试不必启动 Electron，也不必把 Fake 逻辑写入生产代码。
- 配置模型在 P01-04 每次消息读取一次不可变快照；网络等待期间不持有配置锁。配置读写用进程内 `RLock` 避免当前线程 HTTP 服务内的交叉写入，但尚未解决多进程写同一文件的问题。
- 当前 `BaseHTTPRequestHandler` 每条请求运行在线程中，内部暂用 `asyncio.run()` 执行一次非流式协程。这对 P01-04 的单次调用足够清晰，但不适合作为长期异步 Runtime；P01-05 必须设计常驻事件循环、Run 任务、事件队列和跨线程通信。
- Provider 没有收到工具描述，若模型仍返回 Tool Call，不自动执行、不丢弃，也不把空文本当回答，而是返回 `unexpected_tool_call`。真正工具链属于 P03～P04。
- 当前模型目录给出常见名称作为首次设置入口；它们不是能力声明或真实可用性保证。用户选择的模型必须与 API Base 一致，外部真实验证留到 P01-06。
- 只有当前用户消息进入 Provider，多轮上下文、完整历史和持久化明确留在 P02；`session_id` 当前用于接口关联，不代表数据库归属校验已完成。

### 涉及文件

- `yanagent/chat.py`
- `app.py`
- `yanagent/errors.py`
- `desktop/src/renderer/src/api/client.ts`
- `tests/test_chat_integration.py`、`tests/test_scaffold.py`
- `docs/P01_04_CHAT_INTEGRATION.md`
- `docs/DEVELOPMENT_REQUIREMENTS.md`、`docs/IMPLEMENTATION_ROADMAP.md`、`docs/TARGET_ROLES.md`
- `README.md`、`workProcess.md`

### 验证结果

- `.\.venv\Scripts\python.exe -X utf8 -W error -m unittest discover -s tests -v`：85 项测试通过；其中 P01-04 新增 10 项，原有 75 项回归通过。
- P01-04 应用测试：配置/模型两种适配返回同一状态且不泄密；旧配置字段和模型动作正确落入精简配置；`inline_reply`、结束原因、Usage 和当前单条输入符合契约；坏请求不消费 Fake 预设；配置缺失在发网前失败；意外 Tool Call 不执行。
- P01-04 真实回环 HTTP：桌面完整请求即使携带 `stream=true` 也收到 `stream=false + inline_reply`；`/config` 和 `/api/models` 路径可查询/保存；400 请求错误与 401 认证错误均返回稳定代码、安全中文说明和请求 ID。
- `.\.venv\Scripts\python.exe -X utf8 -W error -m compileall -q -f app.py yanagent tests examples`：通过。
- `desktop\npm run build`：Vite renderer 与 TypeScript main 构建通过。构建输出保留既有的字体路径、Browserslist 数据、动态/静态导入及大 chunk 警告；这些不是本次引入的失败，未在 P01-04 扩大范围处理。
- 本次没有读取、打印或调用用户真实 API Key，没有访问外部模型供应商。真实回环 HTTP 和 Fake 证明接口/控制流可复现，但不等于真实模型桌面联调已通过。
- 开发时在受限 Windows 沙箱内运行 asyncio 测试仍会阻塞；中止该轮后，在用户授权的普通 Windows 执行环境运行完整测试并通过。未修改系统事件循环或安全设置。
- 对本次新增/修改 Python 代码执行中文 Docstring 检查并进行差异检查；所有新增类和函数均有中文说明，日志关键路径包含文件名和函数名。

### 难点、评分与实现方式

整体开发难度：**7/10**。难点不在“再调用一次 API”，而在同时对齐复制前端、同步 HTTP 服务、异步 Provider、配置安全和真实错误语义。

| 难点 | 评分 | 容易出现的问题 | 实现方式与证据 |
|---|---:|---|---|
| 复制桌面端与精简后端契约对齐 | 7/10 | 前端请求 `/config` 而后端只有 `/api/config`；聊天固定发 `stream=true` 后只等待 SSE；模型控制台字段远多于当前配置 | 阅读 `client.ts`、`chatStore.ts`、`types.ts` 和模型页面；同时提供两套查询兼容映射；利用已有 `inline_reply` 分支；模型动作按白名单支持，其余明确拒绝；前端生产构建和真实 HTTP 验证 |
| 同步 HTTP 与异步 Provider 生命周期 | 7/10 | 在路由里阻塞事件循环、随意共享循环、把临时方案扩展成错误的 SSE 架构 | 应用层保持 async `chat()`，线程 Handler 仅在 P01-04 用 `asyncio.run()`；配置锁不跨网络等待；文档将常驻异步 Runtime 列为 P01-05 必须替换点，不提前实现半套流式 |
| 错误语义与桌面可见反馈 | 7/10 | 后端错误被前端压成 `HTTP 400`；上游正文或密钥进入响应/日志；失败没有 request ID | 内部错误类型→HTTP 状态→安全 JSON message；客户端读取 message；模型前分配 request ID 并贯穿错误日志/响应；测试覆盖 400/401、缺配置和不泄密 |
| 阶段边界和“不伪装成功” | 6/10 | 接受附件却忽略、模型请求工具却显示空白、把非流式完整文本标成 stream、把 session_id 当成已持久化 | 不支持能力显式报错；Tool Call 返回专用错误；成功明确 `stream=false`；文档写明当前只使用单条输入，Session/Persistence/Tool Loop/Cancel 均未完成 |
| 配置兼容与密钥保护 | 6/10 | 把整个复制 UI 配置写进精简文件、回写 `********` 覆盖密钥、环境值或密钥被接口泄露 | 白名单映射到底层 8 字段；脱敏值保存时跳过；查询只返回掩码；日志只记录字段名；测试检查序列化响应中不存在原始密钥 |

### 岗位要求关联与实践证据

- 开发任务：P01-04 普通聊天联调。
- 对应条款：XM-职责1“任务接入、上下文管理、执行编排、结果回写”的任务接入和结果回写基础，XM-职责6～7 的稳定性/可观测性/可维护性基础；DYQ-职责2 的核心链路及结果汇总基础、DYQ-职责3 的可复用协议和调试能力；TX-要求1 的 Python/TypeScript 工程能力。当前只覆盖单模型单轮非流式接入，不覆盖规划、多工具编排、Multi-Agent 或规模化业务。
- 重合范围：已经实现从桌面输入到 Provider 再回写聊天气泡的完整普通请求路径，统一配置与错误能被 TypeScript 客户端消费；没有实现长期上下文、任务拆解、工具执行、Reflection、评测体系或企业系统接入。
- 具体实现：`YanAgentApplication` 分离 HTTP/应用/模型边界；`/config` 与 `/api/models` 兼容适配；`/message` 的输入边界、请求 ID、Provider 调用和 `inline_reply`；客户端安全错误详情；Fake 与回环 HTTP 行为测试。
- 设计原因：让模型协议、业务语义和前端传输各自有单一边界，后续流式和 AgentLoop 可替换对应层而不是重写所有接口；对未实现能力失败比静默忽略更利于稳定性和调试。
- 验证证据：85 项 Python 测试、10 项本任务行为测试、真实回环 HTTP 和桌面生产构建；没有把未运行的真实外部调用写成验证通过。
- 难点与取舍：见上表。最大取舍是保留线程 HTTP 外壳并暂时每请求创建事件循环，以最小范围完成普通联调，同时明确 P01-05 的架构替换点。
- 指标与结论：当前只测得本地受控正确性和构建结果，没有真实模型延迟、吞吐、Token 成本、任务成功率或生产可用率数据，不声称任何百分比提升。
- 面试可讲事实：为自研 Agent Runtime 完成桌面到 OpenAI-compatible Provider 的普通聊天链路，设计应用层隔离配置/HTTP/模型协议，实现请求 ID、统一错误与密钥脱敏，并用 Fake 和真实回环 HTTP 覆盖成功及失败路径，同时维护 Python/TypeScript 接口兼容。
- 后续差距：需在 P01-05 实现常驻异步 Runtime、SSE、真正取消、并发隔离；P01-06 记录真实模型与桌面人工验收；P02 后才有多轮 Session；P03～P04 后才有工具调用闭环。不能据此声称完成 Agent Harness、Multi-Agent 或生产级系统。

### 后续事项

- 下一项 P01-05：设计长期异步执行环境、内部事件、Provider 增量解析、Run 事件队列、SSE 订阅、基本取消和任务清理。
- P01-06：补两请求隔离、流式错误与停止生成验证，并在用户自愿配置真实服务后记录模型名称和桌面人工结果；真实密钥不进入仓库或开发记录。
- P01-04 已完成，不自动进入 P01-05；等待用户明确开始下一项。

## 2026-10-21：配置本地 DeepSeek 默认模型

### 需求

为 YanAgent 准备一份可由用户稍后自行粘贴真实凭据的 DeepSeek 本地默认配置。

### 完成内容

- 更新项目根目录、已被 Git 忽略的 `config.json`，使用 OpenAI-compatible Provider。
- API Base 使用 DeepSeek 官方地址，默认模型使用当前可用的 `deepseek-flash`；旧 `deepseek-chat` 已由官方停止使用，因此没有继续写入过期模型名。
- 将配置文件中原有的非占位凭据替换为无效占位内容；开发记录不保存任何凭据值。
- 未把凭据硬编码到 Python/TypeScript 源码，也未修改 `config.example.json` 或全局默认配置，避免模板和 Git 历史携带秘密。

### 涉及文件

- 本地忽略文件：`config.json`
- 开发记录：`workProcess.md`

### 验证结果

- 使用 `ConfigStore` 成功读取配置，并通过 `require_model_ready()` 完整性校验。
- 安全展示只返回脱敏密钥；`git check-ignore` 确认 `config.json` 不会被正常 Git 提交。

### 后续事项

- 用户需要在本地 `config.json` 中将占位内容替换为自己的真实 DeepSeek API Key，然后重启 YanAgent。
- 真实模型请求尚未在本次配置操作中发送；填写有效凭据后再从桌面聊天页验收。

## 2026-10-21：P01-05 流式链路

### 需求

按照 `docs/DEVELOPMENT_REQUIREMENTS.md` 和最新 `AGENTS.md` 完成 P01-05：确定长期异步执行环境；定义内部流式事件；实现 OpenAI-compatible Provider 的真实 SSE 响应、文本和工具参数增量组装；创建 request_id、运行事件队列和桌面 SSE 订阅；实现基本取消、并发隔离与任务清理。技术行为继续对齐 CowAgentByYan 的桌面 SSE 契约，但不提前实现 Session、工具执行或完整 AgentBridge。

### 完成内容

- 新增 `yanagent/events.py`，把供应商 SSE、Provider 增量和桌面事件分成三个边界。`ModelStreamEvent` 明确区分 `text_delta`、`tool_call_delta`、`completed`；`RunEvent` 带独立序号和 request_id，并只向桌面暴露 `delta/done/cancelled/error`。
- 扩展 `OpenAICompatibleProvider.stream()`：发送 `stream=true` 的 Chat Completions 请求，逐块解析文本，按 tool index 累积调用 ID、函数名和 arguments 字符串，在 `[DONE]` 后严格解析参数对象并生成唯一 `ModelReply`。断流、坏 JSON、索引空洞、字段冲突、空回答和拒绝均不会冒充成功。
- 新增标准库 `UrllibSseTransport`：在守护读取线程中处理真实 HTTP SSE，多行 `data` 按空行组帧；禁止携带认证头自动重定向；限制总响应 8 MiB、单事件 1 MiB；沿用统一 HTTP 错误映射，不读取或回显上游错误正文。
- 扩展 `FakeProvider`，允许分别预设完整响应序列和流式事件序列，并继续复制输入/输出快照，给并发、错误、取消和后续 AgentLoop 提供确定性离线入口。
- 新增 `yanagent/runtime/streaming.py`：进程只维护一个后台线程和一个常驻 asyncio 事件循环。非流式请求也提交到该循环，不再由 HTTP Handler 为每条消息创建 `asyncio.run()`。
- 每条流式消息建立独立 `RunRecord`，保存 session_id、Future、带序号事件和终态。线程安全 Condition 连接异步生产者与 ThreadingHTTPServer；从 cursor 0 回放，因此模型先返回、EventSource 后建立也不丢开头；两条并发请求只读取各自事件。
- `/message` 根据 `stream` 选择完整回答或创建 Run；`/stream?request_id=...` 输出与现有 TypeScript `EventSource.onmessage` 一致的匿名 `data: JSON`；`/cancel` 可按 request_id 精确取消，也支持 session_id 兜底；未知 Run 返回 `unknown_request` 错误事件。
- 取消正常路径产生 `cancelled` 后再产生 `done(finish_reason=cancelled)`，保证前端立即恢复输入且 SSE 有明确终态。对“任务还没进入协程函数体就被取消”的竞态，RunRecord 使用 100 ms 兜底补齐终态；重复取消返回 0。
- Windows 标准库 `HTTPResponse.close()` 可能等待另一个线程的 `readline()`，因此响应关闭被移到独立守护线程，不能阻塞 asyncio 取消。读取线程仍受 `request_timeout` 限制，避免把“UI 已停止”等同于“操作系统已强杀 socket”。
- 终态 Run 默认保留 60 秒支持晚订阅/短期重连，之后惰性清理；活动 Run 不按 TTL 删除。服务关闭时幂等取消活动任务、停止事件循环并回收异步生成器。
- 新增 `docs/P01_05_STREAMING.md`；同步更新 README、需求、路线和岗位映射。P01 仍为进行中，下一项是 P01-06；真实外部模型与桌面人工验收没有被虚构为完成。

### 涉及文件

- 运行与协议：`yanagent/events.py`、`yanagent/runtime/streaming.py`、`yanagent/runtime/__init__.py`
- Provider 与传输：`yanagent/models/provider.py`、`yanagent/models/openai_compatible.py`、`yanagent/models/transport.py`、`yanagent/models/fake.py`
- 应用与 HTTP：`yanagent/chat.py`、`app.py`
- 测试：`tests/test_provider.py`、`tests/test_provider_http.py`、`tests/test_chat_integration.py`、`tests/test_streaming_runtime.py`、`tests/test_scaffold.py`
- 文档：`docs/P01_05_STREAMING.md`、`docs/DEVELOPMENT_REQUIREMENTS.md`、`docs/IMPLEMENTATION_ROADMAP.md`、`docs/TARGET_ROLES.md`、`README.md`、`workProcess.md`

### 关键流程日志

- `[streaming.py][AgentRuntime.start_stream]`：记录 Run 登记、request_id 与 session_id，不记录消息正文和密钥。
- `[streaming.py][AgentRuntime._run_stream]`：记录完成字符数、取消或统一错误码。
- `[streaming.py][AgentRuntime.cancel]`：记录取消目标和实际取消数量。
- `[streaming.py][AgentRuntime.close]`：记录常驻异步运行环境关闭。
- `[app.py][YanAgentHandler.do_GET]`：记录 SSE 客户端断开，但不自动取消后台任务。

### 验证结果

- `.\.venv\Scripts\python.exe -m unittest discover -s tests -v`：96 项测试通过；原有 85 项全部回归通过，本任务新增 11 项核心行为覆盖。
- Provider 流测试：文本分块、Usage、工具 ID/名称/参数跨块还原、可控 Fake、缺失 `[DONE]`、坏 JSON 和空响应均验证。
- 真实回环 HTTP/SSE：默认标准库传输收到逐块文本和 `[DONE]`；取消阻塞中的下一块约 0.1 秒内返回；同一请求不重试；普通 401/429、禁止重定向和非流式路径继续通过。
- Runtime 测试：两条并发 Run 内容互不混淆；晚订阅完整回放；运行中取消到达 Provider；立即取消竞态仍得到终态；终态 TTL 到期后清理。
- 桌面 HTTP 测试：`POST /message(stream=true)` 返回 request_id；真实 `GET /stream` 得到两条 delta 和一条 done；`POST /cancel` 能终止活动 Provider 并产生 cancelled + done；非流式 `inline_reply` 兼容路径继续通过。
- `desktop\npm run build`：Vite renderer 与 TypeScript main 构建通过。保留的字体路径、Browserslist、动态/静态 import 和大 chunk 提示均是已有构建警告，不是本次流式改动失败。
- `python -m compileall` 和 `git diff --check` 通过；Git 仅提示 Windows 后续可能转换 LF/CRLF。

### 开发难点与评分

整体难度：**8/10**。这次不只是“把文字一块块返回”，而是同时处理线程 HTTP、单一异步循环、真实网络增量、事件回放、取消竞态和资源生命周期；任一层含糊都会表现为串流、卡死、假取消或工具参数损坏。

| 难点 | 难度 | 主要风险 | 实现方式与验证 |
|---|---:|---|---|
| 线程 HTTP 与异步 Runtime 桥接 | 8/10 | 每请求新建事件循环导致任务无法被另一接口取消；跨线程直接操作 asyncio 对象 | 独立后台线程维护唯一事件循环；`run_coroutine_threadsafe` 调度；RunRecord 用 Condition 连接异步生产者和 SSE 请求线程；双 Run 和关闭测试验证 |
| 流式协议和工具参数组装 | 8/10 | 文本重复/丢块；工具 ID 与参数串错；半段 JSON 被当完整对象；断流被误报成功 | 三层事件；按 tool index 累积并校验 ID/名称；只在 `[DONE]` 后完成；坏 JSON、索引和真实 HTTP SSE 测试验证 |
| 取消竞态与阻塞 I/O | 9/10 | Future 取消早于协程启动时没有终态；同步 close 卡住事件循环；UI 停止但后台永久占用 | 正常 CancelledError 分支 + 100 ms 终态兜底；close 移到守护线程；socket timeout 保证底层有限回收；立即取消与慢 SSE 测试验证 |
| SSE 晚订阅、断线和清理 | 7/10 | Run 返回速度快于 EventSource 建连而丢首块；断线误取消；终态永久占内存 | 事件列表按序保留并从 0 回放；客户端断开不取消 Run；终态保留 60 秒后惰性清理；晚订阅与 TTL 测试验证 |
| 桌面兼容与错误边界 | 6/10 | 发送 `event: delta` 导致现有 onmessage 收不到；错误正文/密钥进入 SSE；非流式回归破坏 | 严格对齐 `data: {type:...}`；统一安全错误；保留 inline_reply；真实桌面接口测试和 TypeScript 构建验证 |

### 与目标岗位的重合点

- **XM-职责1**：完成了任务接入后的运行登记、流式执行与结果回写基础；request_id 将创建请求、SSE 和取消串成一条链。尚无上下文恢复和工具编排。
- **XM-职责6～7**：响应大小限制、统一错误、禁止认证重定向、超时、取消竞态、终态清理和关键日志属于稳定性、可观测性、性能与可维护性基础；没有生产流量、成本或 SLA 数据。
- **XM-要求2、XM-要求5～6**：体现 Python 异步/线程实现、TypeScript 协议联调、可运行 Side Project 和中文设计/复盘。不能替代学历、出勤或团队经历。
- **DYQ-职责2～3**：实现 Agent 核心链路中的模型增量、执行管控、结果汇总和可复用事件/Provider/Runtime 协议，并用自动化测试形成调试与质量证据；尚无任务规划、多工具调用和业务价值评测。
- **DYQ-要求2～4、DYQ-加分1**：体现 Python 工程、Agent 项目实践、结构化文档和可展示个人项目基础；没有开源贡献事实时不能写成开源贡献。
- **TX-职责1、TX-职责3**：实现最小任务调度、运行隔离、取消传播和质量保障测试；尚未实现 Multi-Agent、规划、成本评测体系。
- **TX-要求1～2、TX-要求6、TX-加分1～2**：体现 Python/TypeScript、Tool Use 协议前置能力、系统边界思考和 Agent Runtime 实践；当前工具只组装不执行，也没有 Memory、Reflection 或系统性效果评测。
- **DYG-职责4、DYG-要求2～5**：属于基于 LLM 的 Agent 工程链路落地和可靠性基础；当前没有用户增长业务、自动规划、任务拆解、Multi-Agent 或亿级场景证据。

### 能力边界与面试口径

- 可以表述：为自研 Agent Runtime 设计常驻异步执行环境和线程安全 Run 注册表，实现 OpenAI-compatible SSE 增量解析、工具参数跨块组装、晚订阅回放、请求隔离、基本取消和资源清理，并以 96 项测试、真实回环 SSE 和桌面构建验证。
- 不可以表述：已完成完整 Agent Harness、工具执行闭环、多轮上下文、生产级 Gateway、云端 Runtime、Multi-Agent、MCP 或企业级部署。
- 本阶段没有发送真实 DeepSeek/外部模型请求，也没有记录桌面人工演示；真实密钥从未进入源码、测试或开发记录。

### 后续事项

- 下一项 P01-06：使用用户本地有效配置做真实模型和桌面人工联调，覆盖流式错误、停止生成、两请求隔离及阶段验收记录；凭据不得进入 Git 或文档。
- P02 实现 Session 与持久化后，done/cancelled/error 才能形成可恢复历史；当前 Run 只保存在进程内 60 秒。
- P03～P04 才消费已经正确组装的 ToolCall，加入 Schema、权限、执行、结果回写和循环；本次不能把“解析工具调用”描述成“会调用工具”。

## 2026-10-22：P01-06 验证与文档

### 需求

按照 `docs/DEVELOPMENT_REQUIREMENTS.md` 和最新 `AGENTS.md` 完成 P01-06：覆盖配置、普通/流式调用、流式错误、停止生成和两次请求隔离；使用真实外部模型及 Electron 桌面端完成阶段验收；同步更新需求状态、验收文档和开发记录。技术链路继续以 CowAgentByYan 的桌面消息/SSE 使用效果为参考，不提前实现 P02 的持久化或 P03～P04 的工具循环。

### 实际完成内容

- 扩展真实回环 Provider 测试。测试服务现在能在流式握手阶段返回 401、404、429，验证 `authentication_error`、`model_not_found`、`rate_limit` 的分类；错误正文故意包含测试秘密，断言异常与 SSE 不回显。另增加正常结束但没有文本或工具的真实 SSE，确认产生 `empty_model_response`。
- 新增桌面 HTTP/SSE 错误矩阵：缺少密钥、错误密钥、无效模型、超时、限流和空响应均通过真实 `/message` 创建 Run，再经 `/stream` 得到唯一、稳定、安全的 `error` 事件；事件中不存在本地配置凭据。
- 新增两请求端到端隔离验收。`EchoStreamProvider` 让两个请求逐字符交错，两个线程同时订阅各自 SSE；断言 request_id 不同，各自 delta 拼接与 done 完整文本只含本请求内容。
- 保留并复用 P01-05 的停止生成真实 HTTP 测试：阻塞 Provider 发出首块后等待，桌面同契约 `/cancel` 返回取消数量 1，取消进入 Provider 的 `finally`，SSE 有限结束为 `cancelled + done(finish_reason=cancelled)`。
- 新增 `scripts.verify_p01_real_api`。脚本只从 Git 忽略配置或环境读取凭据，输出 Provider、API 主机、模型、超时、耗时、回答、增量数与 Usage，不输出 API Key、Authorization 或配置原文；统一错误只显示安全 code/message。
- 2026-10-21 使用本地 DeepSeek 配置完成真实验证：模型 `deepseek-flash`，API 主机 `api.deepseek.com`。非流式回答“普通调用通过”，1.999 秒，Usage 45/53/98；流式回答“流式调用通过”，1.144 秒、4 个文本增量，Usage 46/51/97。密钥未进入终端输出、代码、测试或文档。
- 2026-10-22 从源码启动 Electron 桌面端，输入固定验收提示词，观察到消息进入时间线、等待气泡、停止按钮、流式完成后的 Assistant 气泡“桌面流式通过”，以及输入框/发送按钮恢复。
- 桌面长输出验收中，停止按钮可见并执行点击；DeepSeek 输出在人工确认取消反馈前快速完成，因此没有把该次外部 socket 写成“确定已被中断”。后台取消结论来自可控阻塞 Provider 的真实 HTTP 测试，明确区分人工观察与确定性自动化证据。
- 新增 `docs/P01_06_VERIFICATION.md`，沉淀验收矩阵、真实 API 命令、真实模型结果、桌面步骤、取消证据边界和阶段能力边界。
- 更新后端能力版本、README、需求文档、路线和岗位映射。P01-01～P01-06 均标记完成，P01 阶段改为“已完成”，下一项严格按需求文档进入 P02-01 数据库基础。

### 涉及文件

- 验收脚本：`scripts/__init__.py`、`scripts/verify_p01_real_api.py`
- 行为测试：`tests/test_provider_http.py`、`tests/test_chat_integration.py`
- 后端能力标识与日志：`app.py`
- 验收文档：`docs/P01_06_VERIFICATION.md`
- 状态与导航：`docs/DEVELOPMENT_REQUIREMENTS.md`、`docs/IMPLEMENTATION_ROADMAP.md`、`docs/TARGET_ROLES.md`、`README.md`
- 开发记录：`workProcess.md`
- 本地忽略配置：`config.json` 仅被读取用于实测，没有写入 Git，也没有在记录中保存凭据

### 验证结果

- `.\.venv\Scripts\python.exe -X utf8 -W error -m unittest discover -s tests -q`：100 项测试通过；P01-05 的 96 项全部回归通过，本次新增 4 项聚合验收测试。
- 新增 Provider 证据：真实回环流式 401/404/429 各只请求一次并安全分类；空 SSE 正常结束得到专用空响应错误；错误正文中的测试秘密不出现在异常。
- 新增应用证据：六类要求错误均成为桌面可识别的 SSE 错误码；两条同时运行的 HTTP/SSE 请求逐字符交错但内容、request_id 和 done 不混淆。
- 停止生成证据：真实回环 `/message → /cancel → /stream` 确认取消传到阻塞 Provider，最终事件为 `cancelled + done`，不会在终态后继续写入 Run。
- `.\.venv\Scripts\python.exe -X utf8 -W error -m compileall -q -f app.py yanagent tests examples scripts`：通过。
- `desktop\npm run build`：Vite renderer 和 TypeScript main 构建通过；字体路径、Browserslist、动态/静态 import 与大 chunk 为已有警告。
- `scripts.verify_p01_real_api`：真实 DeepSeek 普通和流式调用均通过，实际结果已在上文及 `docs/P01_06_VERIFICATION.md` 记录。
- Electron 桌面人工验收：真实流式回答正确进入聊天气泡，生成/结束控制状态可见；取消的确定性后台结论由自动化测试补足。
- `git diff --check` 和敏感值扫描在最终文档更新后执行；本记录不包含任何 API Key、Token 或 Authorization 值。

### 开发难点与评分

整体难度：**7/10**。本次主要难点不是新增聊天功能，而是建立“每项结论对应哪一层证据”的验收体系，尤其要避免用 Fake、真实回环、外部 API 或桌面截图中的任意一种去冒充另外三种。

| 难点 | 难度 | 容易出现的问题 | 实现方式与证据 |
|---|---:|---|---|
| 错误矩阵跨层验证 | 7/10 | 只测试错误类构造却声称桌面可识别；流式握手错误被 200 SSE 分支吞掉；上游正文进入日志 | 回环服务在 SSE 前返回真实 HTTP 状态；六类错误从 `/message` 经 Runtime 到 `/stream`；测试正文放入秘密并做负向断言 |
| 并发隔离的端到端证明 | 7/10 | Runtime 单测通过但 HTTP request_id 或 SSE URL 仍可能串流；两个请求顺序执行无法暴露竞态 | Echo Provider 逐字符让出事件循环；两个请求先启动再用两个线程并发订阅；分别断言 delta、done 和排他文本 |
| 真实凭据与可复现证据兼顾 | 7/10 | 为了复现把 Key 写脚本/日志；只说“调通”却没有模型、模式、Usage；异常 traceback 泄密 | 验收脚本仅从忽略配置读取；输出白名单摘要；AgentError 安全化；记录模型、主机、耗时、增量、Usage，不保存凭据 |
| 桌面取消竞态的诚实结论 | 8/10 | 模型快速完成后仍把点击停止写成后台取消成功；只验证按钮却没验证 Provider 收到取消 | 桌面记录只声明观察到的 UI；后台取消使用阻塞 Provider 的真实 HTTP 测试确认；文档明确外部 socket 本次未独立证明 |
| 阶段状态收口 | 5/10 | 测试数与文档状态不一致；P01 完成后下一任务名称写错；把后续能力提前算入成果 | 同步 README/需求/路线/岗位映射/能力日志；按原需求准确指向 P02-01 数据库基础；列出未实现边界 |

### 岗位要求关联与实践证据

- **XM-职责1（任务接入、上下文管理、执行编排、结果回写完整链路）**：本阶段可证明单轮任务从 Electron 输入、HTTP 接入、Run 登记、Provider 调用、SSE 回写到气泡显示；上下文管理仅有本轮 `Message` 和配置快照，不具备多轮恢复，因此不能声称完整满足该条款。
- **XM-职责6～7（可用性、稳定性、可观测性、性能、Token 成本与维护性）**：统一错误、超时、响应上限、无自动重试、取消、并发隔离、关键中文日志和 Usage 记录属于基础实践；只记录单次真实耗时和 Token，不推导生产性能或成本提升比例。
- **XM-要求2、要求5～6**：代码体现 Python 异步/线程/HTTP/SSE 与 TypeScript 桌面契约，项目可运行且文档/复盘完整。没有据此扩大学历、出勤或团队推广经历。
- **DYQ-职责2～3（核心链路、执行管控、结果验证、调试评测）**：P01 建立了 request_id、流式结果汇总校验、停止控制和可重复错误/并发验证；仍没有任务规划、多工具调用、缺陷发现或系统性 Agent Benchmark。
- **DYQ-加分1（个人项目/开源/博客）**：形成可演示个人项目和完整阶段验收文档；除非后续真实公开仓库或文章，不能写成开源贡献或技术博客事实。
- **TX-职责1、职责3与要求1～2、要求6**：体现 Python/TypeScript、模型调用、运行隔离、取消和质量保障思维；Planning、Memory、Tool Use 执行、Reflection 和评测/成本体系仍是后续差距。
- **DYG-职责1、职责4及要求2～5**：已完成一个基于 LLM 的单模型端到端工程链路并能结构化解释；没有复杂产品需求理解、自规划、任务拆解、Multi-Agent、人类经验学习或亿级业务证据。

### 面试可讲事实与边界

- 可以表述：为自研 Agent Runtime 完成第一阶段单模型链路，以统一契约连接 Electron、线程 HTTP、常驻 asyncio Runtime 和 OpenAI-compatible Provider；实现普通/流式调用、SSE、统一错误、基本取消和并发 Run 隔离；用 100 项测试、真实回环 HTTP/SSE、真实 DeepSeek 普通/流式请求与桌面人工验收收口。
- 可以表述：专门设计了安全真实 API 验收脚本，记录模式、耗时、增量和 Usage，同时保证凭据不进入源码、Git、日志或文档；对桌面取消的快速完成竞态采用受控阻塞 Provider 给出确定性证据，而没有夸大外部 socket 结果。
- 不可以表述：已经实现多轮 Session、持久化、Agent Loop、工具执行、MCP、Skills、Memory、Multi-Agent、Sandbox、本地/云双 Runtime、企业系统集成或生产级 SLA。
- 本次没有性能优化前后对照、线上用户量、并发吞吐、成功率或成本下降数据，不写百分比成果。

### 后续事项

- 下一项按需求文档执行 P02-01 数据库基础：确定 YanAgent 独立数据目录，使用 SQLite，建立 `sessions`、`messages`、`runs`、`schema_migrations` 并记录 Schema 版本。
- P02 完成前，桌面看到的旧界面内容不能当作后端 Session 持久化证据；当前后端 `/api/history` 仍返回空结构，Run 只在进程内短期保留。
- P03～P04 才实现工具注册、Schema/权限/执行和 Agent Loop；P01 只解析模型 ToolCall 并拒绝执行。

## 2026-10-22：并发交错与 request_id 隔离说明文档

### 需求

将本轮关于流式请求交错执行、两个回答如何隔离、桌面端如何人工观察并发、固定 `request_id` 的后果、重复 ID 判断与锁的运行方式，以及对应源码位置的问答整理为一份中文 Markdown 文档。

### 实际完成内容

- 新增 `docs/REQUEST_ID_CONCURRENCY_GUIDE.md`，按现象、运行原理、桌面人工验证、固定 ID 风险、字典重复判断、锁的原子保护、自动化并发测试和源码索引进行整理。
- 明确区分“后端执行时间交错”和“同一回答内容混合”：前者是正常异步并发，后者是错误串流。
- 说明当前实现遇到重复 ID 会拒绝第二个请求；同时分析删除重复检查后可能产生的覆盖、错误订阅和错误取消风险，避免把所有问题笼统描述成逐字混合。
- 记录从 `POST /message` 生成 UUID，到 `RunRecord` 登记、Provider 增量写入、SSE 按 ID 查询，以及并发测试排他断言的完整链路。

### 涉及文件

- 说明文档：`docs/REQUEST_ID_CONCURRENCY_GUIDE.md`
- 开发记录：`workProcess.md`

### 验证结果

- 对照 `app.py`、`yanagent/runtime/streaming.py`、`desktop/src/renderer/src/components/ChatInput.tsx`、`desktop/src/renderer/src/api/client.ts` 和 `tests/test_chat_integration.py` 核对函数名称、关键语句和源码位置。
- 文档没有写入 API Key、Token、密码或配置原文，也没有将人工观察描述成确定性的并发测试证据。

### 开发难点与评分

整体难度：**2/10**。本次为已有实现的说明整理，主要难点是准确区分重复 ID 被拒绝、字典映射被覆盖和真正共享同一 `RunRecord` 三种不同后果，并明确人工界面观察与自动化并发测试的证据边界。

### 岗位要求关联与实践证据

- **小米职责1、职责6～7及要求3**：文档可以作为解释任务接入、流式执行、request_id 隔离、并发稳定性和验证回路的学习材料；它记录的是个人项目机制与测试证据，不代表生产规模经验。
- **字节质量 Agent 职责2～3**：体现执行管控、结果回写、调试验证和通用运行协议的结构化表达；本次没有新增任务规划或多工具编排。
- **腾讯职责1、要求2及要求6**：能够结合源码说明异步执行、请求路由和隔离机制；本次仅新增说明文档，没有新增 Multi-Agent、Memory、Planning 或 Reflection 能力。

### 后续事项

- 本次没有修改运行逻辑或测试逻辑，P01 状态不变。
- 下一项业务开发仍按照需求文档进入 P02-01 数据库基础。

## 2026-10-22：P02-01 数据库基础

### 需求

按照 `docs/DEVELOPMENT_REQUIREMENTS.md` 和最新 `AGENTS.md` 完成 P02-01：确定 YanAgent 独立数据目录，使用 SQLite，建立 `sessions`、`messages`、`runs` 和 `schema_migrations`，从第一版记录 Schema 版本；技术实现参考 CowAgentByYan 的 ConversationStore 数据归属、稳定序号和 WAL 取舍，但不复制其历次兼容迁移或提前实现 P02-02 业务。

### 实际完成内容

- 新增 `yanagent.storage` 模块。默认数据目录为用户主目录下 `.yanagent`，数据库文件为 `yanagent.db`；支持 `YANAGENT_DATA_DIR` 显式覆盖，只读取 YanAgent 专属变量，测试确认即使存在 `COW_DATA_DIR` 也不会进入 `.cow`。
- 建立 Schema v1：`sessions` 保存 `user_id + agent_id + session_id` 复合归属、标题、置顶、时间和元数据；`messages` 保存稳定序号、角色、正文、工具消息预留字段和元数据；`runs` 保存请求身份、父 Run、受限状态、时间、结束原因、错误与 Usage；`schema_migrations` 保存版本、名称、迁移校验和与应用时间。
- 数据库层启用外键、WAL、`synchronous=NORMAL` 和 `busy_timeout`。消息与 Run 使用复合外键指向所属 Session；同一归属会话内的消息序号唯一；角色、置顶值和 Run 状态使用 CHECK 约束。
- 实现只向前的版本迁移器。`schema_migrations` 建表、业务 DDL、迁移登记和结构校验在同一个 `BEGIN IMMEDIATE` 事务中执行；SQL 或校验失败整体回滚。重复初始化核对迁移名称与 SHA-256 校验和并保留数据；数据库版本高于当前程序时拒绝旧程序写入。
- 将数据库初始化接入 `app.py/main()`：后端监听端口前先完成 Schema 初始化，数据库对象注入 HTTP Server 供 P02-02 继续接入；新增包含文件、函数、版本的中文关键日志。
- 新增 `docs/P02_01_DATABASE.md`，记录目录规则、四表字段用途、迁移流程、验证命令和能力边界；同步更新 README、需求状态、路线和岗位映射。P02 状态改为“进行中”，下一项为 P02-02。

### 涉及文件

- 数据库模块：`yanagent/storage/__init__.py`、`yanagent/storage/database.py`
- 启动接入：`app.py`
- 自动化测试：`tests/test_database.py`
- 测试临时目录忽略：`.gitignore`
- 实现说明：`docs/P02_01_DATABASE.md`
- 状态与导航：`docs/DEVELOPMENT_REQUIREMENTS.md`、`docs/IMPLEMENTATION_ROADMAP.md`、`docs/TARGET_ROLES.md`、`README.md`
- 开发记录：`workProcess.md`

### 验证结果

- `.\.venv\Scripts\python.exe -X utf8 -W error -m unittest tests.test_database -v`：新增 8 项测试全部通过。
- 首次初始化验证四张目标表、Schema v1、64 位迁移校验和、外键启用和 WAL；再次使用新 Database 实例打开同一文件，已有 Session 和唯一迁移记录均保留。
- 数据库约束验证：孤立消息、同一归属会话重复序号和非法 Run 状态均触发 `sqlite3.IntegrityError`。
- 版本与事务验证：高于当前程序的版本触发 `UnsupportedSchemaVersionError`；故意在第二条迁移 SQL 制造错误后，SQLite 中没有残留 `sessions` 或 `schema_migrations` 表。
- `.\.venv\Scripts\python.exe -X utf8 -W error -m unittest discover -s tests -q`：最终全量 108 项测试通过，本次运行 5.184 秒；原有 P01 的 100 项全部回归通过。该耗时仅是本机单次测试记录，不作为性能结论。由于 Windows `asyncio` 创建事件循环和回环 HTTP 需要本机 socket，该命令在允许本机 socket 的受控环境运行，不访问公网、不使用真实密钥。
- `.\.venv\Scripts\python.exe -X utf8 -W error -m compileall -q -f app.py yanagent tests examples scripts`：通过。
- `git diff --check`：代码阶段检查通过；最终文档更新后再次检查。
- 本次没有修改 Electron/TypeScript，因此未重复执行桌面生产构建；P01-06 的桌面构建证据保持不变。

### 开发难点与评分

整体难度：**6/10**。本次表面上是“建四张表”，真正难点是让第一版 Schema 能支撑后续归属隔离、消息顺序、工具消息和 Run 生命周期，同时保证迁移失败不会产生难以恢复的半成品数据库。

| 难点 | 难度 | 容易出现的问题 | 实现方式与证据 |
|---|---:|---|---|
| 首版 Schema 的未来兼容性 | 6/10 | 只用 `session_id` 主键，后续加入用户和 Agent 时重建大表；消息无法保存工具配对；Run 状态可写入任意值 | 从 v1 使用 `user_id + agent_id + session_id` 复合归属；预留工具/Usage/元数据字段；角色、序号和状态使用约束；结构测试验证 |
| 原子迁移与版本真实性 | 7/10 | `executescript` 或分段提交导致表建一半、版本却已记录；改写旧迁移后静默通过 | 手动 `BEGIN IMMEDIATE`，逐条执行并在同一事务登记；保存 SHA-256；失败回滚测试确认数据库无残留表 |
| 独立数据目录 | 5/10 | 复制桌面壳后继续读取 `COW_DATA_DIR`，污染 CowAgent 的 `.cow` 数据 | 仅支持 `YANAGENT_DATA_DIR`，默认 `.yanagent`；专门用同时包含 `COW_DATA_DIR` 的测试做负向验证 |
| SQLite 连接生命周期 | 5/10 | 误以为 `with sqlite3.connect()` 会关闭连接，Windows 临时库因句柄未释放无法删除 | 生产连接在 `finally` 关闭；测试使用 `contextlib.closing`；`-W error` 下无 ResourceWarning，全量测试通过 |
| 沙箱内 asyncio 验收 | 4/10 | 把 Windows socketpair 被沙箱拦截误判为业务死锁 | 用 `faulthandler` 定位到 `socket.accept()`；在允许本机 socket、禁用公网依赖的环境重跑同一测试，108 项通过；没有修改业务逻辑绕过测试 |

### 岗位要求关联与实践证据

- **小米职责1～2、职责6～7及要求3、要求6**：本次属于 Session/Gateway 后端的持久化基础，体现独立数据目录、身份维度、Schema 迁移、失败回滚、日志和稳定性取舍。当前尚未实现上下文读取、云端 Runtime 或完整 Sessions API，不能宣称已满足完整链路。
- **字节质量 Agent 职责2～3**：Schema 为运行轨迹、结果验证和可复用会话基础预留结构；8 项确定性数据库测试和 108 项回归属于工程质量证据，但不是 Agent 效果评测体系。
- **腾讯职责2～3、要求1、要求6**：体现 Python/SQLite、状态建模、Memory/Session 基础和质量保障思维；这不是长期记忆检索、Reflection、Benchmark 或成本管控的完成证据。
- **岗位通用结构化表达**：`docs/P02_01_DATABASE.md` 可用于面试说明“为什么从 v1 建迁移表、为什么使用复合归属键、为什么旧程序拒绝新数据库、如何验证事务回滚”。可以讲已实现和已测试的 SQLite 基础，不能把预留字段描述为已上线业务能力。

### 面试可讲事实与边界

- 可以表述：为自研 Agent Runtime 设计 SQLite Schema v1，覆盖 Session、Message、Run 和迁移记录；使用复合归属键、稳定消息序号、外键与状态约束，从数据库层为多会话隔离和运行恢复打基础。
- 可以表述：实现带迁移名称与 SHA-256 的只向前迁移器，所有 DDL、版本登记和结构校验处于同一立即事务；通过故障注入证明中途失败整体回滚，通过未来版本测试防止旧程序错误写入。
- 不可以表述：已经完成会话创建/分页/删除、消息持久化、多轮上下文恢复、并发业务写入、启动中断恢复、桌面历史联调或生产数据库性能优化；这些仍属于 P02-02～P02-05。

### 后续事项

- 下一项严格执行 P02-02：实现会话创建、分页、重命名、置顶、删除；事务追加消息；按稳定序号读取；保存时间、归属和元数据。
- P02-02 需要决定 SessionStore 的同步/异步边界和写事务策略，并复用本次 `Database.connection()`；不能绕过复合归属字段直接按裸 `session_id` 查询。
- P02-03 前聊天 Provider 仍只收到本次用户消息；数据库文件存在不代表当前聊天已经具有多轮记忆。

## 2026-10-22：P02-02 会话与消息存储

### 需求

按照 `docs/DEVELOPMENT_REQUIREMENTS.md` 和最新 `AGENTS.md` 完成 P02-02：在 P02-01 SQLite 基础上实现会话创建、读取、分页、重命名、置顶和删除；事务追加完整消息；按稳定序号读取；保存时间、用户/Agent 归属和元数据，并为后续多轮上下文及桌面会话接口提供真实仓储。

### 实际完成内容

- 将 `yanagent/sessions/store.py` 从空接口替换为真实 `SessionStore`。仓储在构造时绑定 `user_id + agent_id`，所有会话与消息 SQL 均使用完整作用域，避免只凭裸 `session_id` 跨用户或跨 Agent 读取。
- 新增 `SessionRecord`、`SessionPage` 和 `StoredMessage`：分别表达会话摘要、分页状态和带稳定序号/消息 ID/时间的持久化消息。会话列表按 `pinned DESC, updated_at DESC, session_id ASC` 排序，相同时间下也能稳定分页。
- 实现 `create/get/list_sessions/rename/set_pinned/delete`。标题、分页、标识、布尔值和 JSON 元数据在进入 SQL 前校验；删除依靠已启用的复合外键级联清理关联消息。
- 实现异步 `append()` 与 `history()`，SQLite 阻塞操作通过 `asyncio.to_thread` 移出事件循环。追加使用 `BEGIN IMMEDIATE`：确认会话归属、读取最大序号、逐条写入、增加 `message_count` 和刷新时间处于同一事务，任意异常整体回滚。
- 消息存储覆盖角色、正文、名称、元数据、Assistant `tool_calls`、Tool `tool_call_id` 和 `is_error`。读取时恢复成统一 `Message` / `ToolCall` 契约，工具调用关联和失败含义不会因落库丢失。
- 数据库升级至 Schema v2，新增 `sessions.message_count` 和 `messages.is_error`。新增真实 v1→v2 升级测试：先用 v1 Schema 写入旧会话，再由当前版本迁移，确认旧数据保留且新字段得到默认值。
- 新增会话统一错误：参数非法、不存在、重复和存储失败。对外错误不回显 SQL、消息正文、工具参数或数据库异常原文；关键操作日志为中文，并带 `store.py` 与具体函数名。
- `context()` 继续明确为 P02-03 未实现，没有把“读取完整历史”冒充成“按 Token 预算构建模型上下文”。本阶段也没有提前修改桌面接口。
- 新增 `docs/P02_02_SESSION_STORE.md`，同步更新 README、需求文档、路线和岗位映射；P02-02 标记完成，下一项为 P02-03。

### 涉及文件

- 会话仓储：`yanagent/sessions/store.py`、`yanagent/sessions/__init__.py`
- 统一错误：`yanagent/errors.py`
- Schema v2 与事务入口：`yanagent/storage/database.py`
- 自动化测试：`tests/test_database.py`、`tests/test_session_store.py`
- 实现说明：`docs/P02_02_SESSION_STORE.md`
- 状态与导航：`README.md`、`docs/DEVELOPMENT_REQUIREMENTS.md`、`docs/IMPLEMENTATION_ROADMAP.md`、`docs/TARGET_ROLES.md`
- 开发记录：`workProcess.md`

### 验证结果

- `tests.test_database + tests.test_session_store`：18 项定向测试通过，其中 P02-02 新增 10 项（1 项迁移升级、9 项会话仓储）。
- CRUD 与分页：验证重复会话错误、标题规范化、置顶排序、分页总数/续页标记，以及其他用户会话不进入当前列表。
- 完整消息往返：固定四消息序列保存后还原，Assistant 工具调用对象、Tool 调用 ID、名称、元数据和 `is_error=True` 均一致，序号为 0～3。
- 事务故障注入：让批次第二条消息的全局 `message_id` 冲突，确认第一条也回滚、历史为空且 `message_count` 仍为 0。
- 持久化与隔离：重新创建 Database/SessionStore 后仍能读取会话和消息；删除用户 A 的同名会话不会影响用户 B，会话消息通过外键完成级联清理。
- Schema 升级：真实建立 v1 并写入旧会话后升级到 v2，旧标题保留、`message_count=0`、迁移记录连续。
- `.\.venv\Scripts\python.exe -X utf8 -W error -m unittest discover -s tests -q`：最终全量 118 项测试通过，本次运行 5.606 秒；该耗时仅是本机单次记录，不作为性能结论。Windows asyncio 测试在允许本机线程/回环资源且不访问公网的受控环境执行。
- `.\.venv\Scripts\python.exe -X utf8 -W error -m compileall -q -f app.py yanagent tests examples scripts`：通过；`git diff --check`：通过；敏感值模式扫描没有发现实际密钥，文档只包含 `Authorization: Bearer ...` 说明占位符。
- 本次没有修改 Electron/TypeScript，因此未重复桌面生产构建；P01-06 的构建证据保持不变。

### 开发难点与评分

整体难度：**7/10**。这次不难在 SQL CRUD 本身，而在于同时保证“归属不越界、批次不半写、顺序可恢复、内部消息语义不丢失、旧数据库可升级”。

| 难点 | 难度 | 容易出现的问题 | 实现方式与证据 |
|---|---:|---|---|
| 批次原子性与序号分配 | 7/10 | 先提交用户消息、Assistant 写入失败后留下半轮；两个写入读取同一最大序号；计数和真实消息不一致 | `BEGIN IMMEDIATE` 内读取最大序号、写整批、更新计数并一次提交；重复消息 ID 故障测试证明整批和计数同时回滚 |
| 完整内部消息持久化 | 7/10 | 只保存正文导致 ToolCall 参数、调用 ID 或失败含义丢失，重启后无法继续 Agent 循环 | ToolCall 使用 JSON 保存，Tool 结果独立保存引用和 `is_error`；四消息往返逐字段比较 `Message.to_dict()` |
| 多维归属隔离 | 7/10 | 全局按 `session_id` 查询，同名会话跨用户/Agent 可见或被误删 | Store 在构造时绑定可信作用域，每条查询都带三元身份；分页和删除隔离测试验证，接口认证仍明确属于后续范围 |
| 向前兼容迁移 | 6/10 | 直接修改 v1 建表语句使已有数据库缺字段；升级时丢失会话；旧消息无法表达工具失败 | 保持 v1 不变并新增 v2 `ALTER TABLE`；测试建立真实 v1、写旧数据后升级并检查默认值和迁移连续性 |
| 异步与 SQLite 边界 | 6/10 | 在 `async` 方法中同步访问磁盘阻塞事件循环；取消等待被误认为能强制终止底层线程 | 公共接口用 `asyncio.to_thread`；SQLite 自身事务控制一致性；文档明确线程取消和 Run 排队/取消仍属 P05 |

### 岗位要求关联与实践证据

- **小米职责1～2（上下文管理完整链路、Sessions 设计）**：本阶段真实实现 Session 后端的数据归属、CRUD、分页、稳定消息顺序和重启恢复，是后续上下文构建的持久化基础。当前 Provider 仍未加载历史，也没有 Gateway、本地 daemon/云端双 Runtime，因此只能描述为 Sessions 存储层证据。
- **小米职责6～7（稳定性、可观测性、维护性）**：事务回滚、向前迁移、统一安全错误、响应上限式分页和中文关键日志属于工程稳定性实践；没有生产压测、Token 成本或性能提升数据。
- **小米要求3（上下文管理实践）**：可以解释完整历史与模型上下文为什么分开，P02-02 保存不可丢失的完整记录，P02-03/P05 才负责选择和裁剪输入；本阶段尚无 Token 预算或摘要实践。
- **字节质量 Agent 职责2～3（上下文构建、执行管控、复用框架与调试评测）**：统一会话/消息模型、事务边界、稳定游标和确定性测试可作为框架基础证据；没有测试生成、代码评审、缺陷发现或 Agent 效果评测。
- **腾讯职责2～3及要求1、要求6（Memory、质量保障、系统思维）**：实现了短期会话记忆的数据层和 10 项新增行为测试，体现 Python/SQLite、迁移和故障注入；这不等于长期 Memory、向量检索、Reflection 或系统性 Benchmark。
- **岗位通用结构化表达**：`docs/P02_02_SESSION_STORE.md` 和本记录可用于讲清楚事务流程、游标分页、复合身份、Schema 升级和已知边界；只能陈述个人项目中已实现与已验证的内容。

### 面试可讲事实与边界

- 可以表述：为自研 Agent Runtime 实现 SQLite SessionStore，支持会话 CRUD/分页和完整消息持久化；以 `user + agent + session` 作为查询作用域，以立即事务分配稳定序号并原子提交整批消息。
- 可以表述：设计并验证 Schema v1→v2 无损迁移，保存 Assistant ToolCall、Tool Result 引用和失败语义；通过故障注入证明批次第二条失败不会留下第一条或错误计数。
- 不可以表述：模型已经能记住上一轮、桌面会话列表已接通、具备生产多租户认证、同 Session Run 队列、崩溃自动恢复、长期记忆或上下文 Token 压缩。这些仍属于 P02-03～P02-05、P05 和 P09。

### 后续事项

- 下一项严格执行 P02-03：区分完整历史与本次模型输入，将同 Session 的先前完整轮次传入 Provider，并为以后工具消息成对选择保留正确语义。
- P02-04 才把会话 CRUD 与历史接入 HTTP/桌面；本阶段通过后端单测验收，不把现有桌面静态会话 UI 当作功能证据。
- P02-05/P05 继续处理同 Session 并发排队、未结束 Run 恢复、取消传播和更完整的身份/授权入口。

## 2026-10-22：P02-03 历史与上下文接通

### 需求

按照 `docs/DEVELOPMENT_REQUIREMENTS.md` 和最新 `AGENTS.md` 完成 P02-03：区分数据库完整历史和本轮模型输入，将同一 Session 的先前完整轮次传入 Provider，并让普通/流式聊天真实写入 P02-02 的 SessionStore；工具调用及结果从数据库还原后保持内部消息语义。

### 实际完成内容

- 在 `YanAgentApplication` 中新增 `begin_chat()`：生产持久化模式先检查模型配置，创建或确认 Session，使用稳定游标读取完整历史，保存当前 User Message，再组装“旧历史 + 当前 User”交给 Provider。
- 新增 `finish_chat()`：将成功 `ModelReply` 转为完整 Assistant Message，附加当前 `request_id` 后落库。普通聊天只有在 Assistant 保存成功后才返回 `inline_reply`。
- `_ensure_session()` 支持桌面第一次直接发消息时自动建立会话，并容忍两个请求在 `get → create` 间发生的重复创建竞态；真正的同 Session 请求排队仍留到 P02-05/P05。
- 流式 Runtime 改为使用 `begin_chat()` 生成上下文。收到 Provider 完成事件后，先核对增量拼接结果，再保存 Assistant，最后发送 `done`；因此客户端看到成功终态时数据库已经有完整回答。
- 明确失败语义：模型失败、配置失败或未启用的工具请求不会产生虚假 Assistant；Provider 已开始前保存的 User Message继续保留。流式取消不把部分 Assistant 文本冒充完整回答写入历史。
- 在 `SessionStore` 新增 `complete_history()`，通过 `before_sequence` 多页读取并恢复升序。501 条旧消息测试确认不会被单页 500 条上限静默截断。
- 正式 `create_server(database=...)` 路径现在自动注入 `SessionStore(user_id=local, agent_id=default)`；源码/桌面启动会使用 `~/.yanagent/yanagent.db`。显式不注入仓储的旧离线测试模式继续保持单轮行为，避免测试污染真实用户数据。
- 工具消息历史进入 Provider 前恢复成统一 Message：Assistant ToolCall、Tool Result、调用 ID 和 `is_error` 均保留。P03/P04 未实现前仍不会真正执行新工具请求。
- 新增 `docs/P02_03_HISTORY_CONTEXT.md`，同步 README、需求状态、路线和岗位映射；P02-03 标记完成，下一项为 P02-04。

### 涉及文件

- 聊天上下文与持久化：`yanagent/chat.py`
- 流式完成顺序：`yanagent/runtime/streaming.py`
- 完整历史读取：`yanagent/sessions/store.py`
- 正式启动注入：`app.py`
- 自动化测试：`tests/test_chat_history.py`、`tests/test_chat_integration.py`
- 实现说明：`docs/P02_03_HISTORY_CONTEXT.md`
- 状态与导航：`README.md`、`docs/DEVELOPMENT_REQUIREMENTS.md`、`docs/IMPLEMENTATION_ROADMAP.md`、`docs/TARGET_ROLES.md`
- 开发记录：`workProcess.md`

### 验证结果

- `tests.test_session_store + tests.test_chat_history`：15 项定向测试通过，其中 P02-03 新增 6 项。
- 两轮上下文：第一轮“我叫张三”，第二轮“我叫什么”；第二次 Fake Provider 实际收到 User/Assistant/User，SQLite 最终为连续的 User/Assistant/User/Assistant 四条消息，并保存每轮 request_id。
- 重启与隔离：用新的 Database/SessionStore 打开同一目录后仍能恢复旧历史；不同 Session 的首次输入只包含自己的当前消息。
- 失败路径：Provider 抛认证错误后数据库仅保存 User，不伪造 Assistant；真实 HTTP/SSE 成功链路确认 `done` 后数据库已有回答。
- 工具历史：预置 Assistant ToolCall + 失败 Tool Result + Assistant 总结，下一轮 Provider 收到完整五消息上下文，调用 ID 与失败标记一致。
- 完整历史：501 条旧消息跨两页读取，加当前输入共 502 条传给 Provider，首条与末条顺序正确。
- 第一次全量回归暴露 6 个旧 Fake 测试被提前配置检查拦截；将提前配置检查限定在“已注入持久化仓储”的生产路径后，旧无状态 Fake 模式和新持久化模式均按各自契约工作。
- `.\.venv\Scripts\python.exe -X utf8 -W error -m unittest discover -s tests -q`：最终全量 124 项测试通过，本次运行 6.732 秒；耗时仅为本机单次记录，不作为性能结论。
- `.\.venv\Scripts\python.exe -X utf8 -W error -m compileall -q -f app.py yanagent tests examples scripts`：通过；`git diff --check`：通过，仅提示 Windows 工作区既有 LF→CRLF 转换信息。
- 敏感值模式扫描没有发现实际 API Key；测试只使用 `fake-key` 和无效示例地址。本次没有修改 Electron/TypeScript，因此未重复桌面生产构建。

### 开发难点与评分

整体难度：**7/10**。核心难点是决定历史读取、User 落库、Provider 调用、Assistant 落库和流式 `done` 的严格顺序，并对失败、取消、重启和长历史给出不夸大的确定语义。

| 难点 | 难度 | 容易出现的问题 | 实现方式与证据 |
|---|---:|---|---|
| 数据库历史与模型输入区分 | 7/10 | 把当前 User 重复写入或重复发送；用裁剪后的上下文覆盖完整历史；不同 Session 串历史 | 调用前先读取旧记录，再独立追加当前 User，临时组装 Provider 输入；两轮、重启和 Session 隔离测试逐条断言 |
| 流式完成与持久化顺序 | 8/10 | 先发 `done` 再写库，写库失败后 UI 显示成功但重启丢回答；每个 delta 都写库造成半条消息 | delta 只用于实时显示；完成事件先校验并保存完整 Assistant，成功后才 `done`；真实 HTTP/SSE→数据库测试验证 |
| 失败与取消历史语义 | 7/10 | 模型失败却伪造 Assistant；部分流式文本被当作完整答案；失败时删除用户事实 | User 在调用前保存；只有完整成功 Reply 保存 Assistant；失败测试确认仅一条 User；部分回答恢复留到后续阶段 |
| 跨页完整历史 | 6/10 | `history(limit=500)` 被误当完整上下文，长对话静默遗忘最早事实 | `complete_history()` 沿排他序号游标翻页并逆页恢复升序；501+1 条 Provider 输入测试验证 |
| 兼容旧 Fake 测试与正式持久化 | 6/10 | 为避免坏配置落库而全局提前检查，导致不依赖真实配置的 Fake Provider 失效 | 仅持久化生产路径提前检查；无仓储模式继续由 Provider 决定；首次回归失败被保留为修复证据，最终 124 项通过 |

### 岗位要求关联与实践证据

- **小米职责1（任务接入、上下文管理、执行编排、结果回写）**：已实现桌面请求进入 Runtime、按 Session 加载历史、调用 Provider、先持久化再成功回写的单模型多轮链路；还没有工具执行、桌面 Session 管理、Token 预算或生产认证，不能宣称完整 Agent 链路全部完成。
- **小米职责2及要求3（Sessions、上下文管理、Verification Loop）**：可以结合源码解释完整历史与模型上下文的边界、流式 `done` 前落库、重启恢复和失败语义，并有 Fake/SQLite/HTTP/SSE 分层测试；尚未实现 Gateway、双 Runtime、Sub-agent 或上下文压缩。
- **小米职责6～7（稳定性、可观测性、成本与维护性）**：关键步骤包含中文文件/函数日志，request_id 写入消息元数据，错误不伪造成功回答；本阶段发送全部历史，尚未优化 Token 成本，也没有生产性能数据。
- **字节用户增长职责1～2及质量 Agent 职责2～3**：具备可验证的多轮上下文构建、数据隔离、结果落库顺序和复用接口；没有自规划、任务拆解、多工具调用、多 Agent 协作或亿级 C 端证据。
- **腾讯职责2～3及要求2、要求6**：实现短期会话 Memory 的读取和决策输入链路，并用重启、长历史、工具语义和失败测试做质量保障；长期记忆、Planning、Reflection、评测和成本体系仍未完成。

### 面试可讲事实与边界

- 可以表述：把 SQLite SessionStore 接入普通与流式 Agent 聊天链路，明确“完整历史”和“本轮 Provider 输入”边界；第二轮调用真实携带第一轮 User/Assistant，关闭后重启仍可继续。
- 可以表述：设计流式一致性顺序——实时 delta 不逐块落库，完整响应校验后先事务保存 Assistant，再发成功 `done`；模型失败只保留真实 User，不制造 Assistant。
- 可以表述：通过 501 条跨页历史、工具调用配对、重启、Session 隔离和真实 HTTP/SSE 测试验证；同时明确当前全量历史会带来 Token 上限风险。
- 不可以表述：已经有 Token 裁剪/摘要、桌面会话管理、同 Session 串行队列、未完成 Run 恢复、长期记忆、工具执行、Multi-Agent 或生产级多租户。

### 后续事项

- 下一项严格执行 P02-04：将 `/api/sessions`、`/api/history` 和新建/打开/重命名/置顶/删除接到桌面真实界面，并明确单条删除和重新生成规则。
- P02-05/P05 处理同 Session 并发串行、未结束 Run 的中断恢复和取消记录；当前并发请求可能读取彼此写入前的历史快照。
- P05-04 才实现 Token 预算、完整轮次裁剪和摘要；当前 `SessionStore.context(token_budget=...)` 继续明确未实现，防止把“全部历史”伪装成安全预算上下文。

## 2026-10-22：P02-04 桌面会话联调

### 需求

按照 `docs/DEVELOPMENT_REQUIREMENTS.md` 和最新 `AGENTS.md` 完成 P02-04：把复制桌面的会话列表、历史、用户消息索引、重命名、置顶、删除和自动标题接口接到 YanAgent 自己的 SQLite；明确单轮删除、重新生成和后续上下文之间的规则，并让刚完成的实时消息立即具有数据库序号。

### 实际完成内容

- 新增 `DesktopSessionService`，作为桌面 JSON 契约与内部 `SessionStore` 之间的适配层。会话列表返回标题、置顶、消息数、创建/最后活动时间和 default Agent 标识；SQLite 毫秒时间戳在接口边界转换为桌面使用的秒。
- 将 `GET /api/sessions` 从固定空数组接到真实分页仓储，保留复制桌面发送的 `scope=all`；当前只允许 `agent_id=default`，不会把其他 Agent 标识静默映射到默认会话。
- 接通 `GET /api/history`。页码从最新一页开始，页内仍按消息发生顺序排列；`until_seq` 会把响应一次扩展到包含目标序号的更早页面，并返回实际到达的页码，支持桌面时间线直接跳转旧消息。
- 接通 `GET /api/history/user_messages`，只返回 User Message 的稳定序号、折叠空白后的预览和时间，避免为导航时间线传输全部 Assistant 正文。
- 接通 `PUT /api/sessions/{id}` 的重命名/置顶和 `DELETE /api/sessions/{id}` 的会话删除。删除前请求取消该 Session 的活动 Run，数据库依赖复合外键级联删除消息。
- 接通 `POST /api/sessions/{id}/generate_title`。标题从首条用户消息确定性生成，不额外消耗模型调用；`upsert_title()` 使用立即事务处理“标题请求先到、聊天建会话后到”的真实竞态，后续聊天不会覆盖标题。
- 接通 `POST /api/messages/delete`。目标必须是 User Message 的 `_seq`：`cascade=false` 删除这一轮，保留下一条 User 开始的后续轮次；`cascade=true` 从目标 User 截断到末尾。复制桌面的删除与重新生成都使用级联规则，避免保留已经受被删输入影响的后续回答。
- 普通和流式聊天现在保存 User 后记录 `user_seq`，保存 Assistant 后记录 `bot_seq`；成功普通响应和 SSE `done` 均在消息落库后返回两个真实序号。刚生成的气泡无需先刷新历史即可准确执行删除/重新生成。
- Assistant 的 Usage 同步放入消息元数据，历史适配层可恢复 `usage`；已有 ToolCall 继续按完整内部对象还原。P03/P04 未实现前没有声称能执行新工具调用。
- 新增会话/消息不存在的稳定错误映射：错误用户序号或用 Assistant 序号删除返回 `message_not_found` 与 HTTP 404；非法分页/字段返回 400；仓储故障不回显 SQL 或正文。
- 新增 `docs/P02_04_DESKTOP_SESSIONS.md`，记录接口、分页示例、自动标题竞态、删除/重新生成规则和未完成边界；同步 README、需求、路线和岗位映射，P02-04 标记完成，下一项为 P02-05。

### 涉及文件

- 桌面会话接口：`app.py`
- 桌面契约适配：`yanagent/sessions/desktop.py`、`yanagent/sessions/__init__.py`
- 会话分页、索引、自动标题与删除事务：`yanagent/sessions/store.py`
- 实时消息序号与 Usage：`yanagent/chat.py`、`yanagent/runtime/streaming.py`、`desktop/src/renderer/src/api/client.ts`、`desktop/src/renderer/src/store/chatStore.ts`
- 统一错误：`yanagent/errors.py`
- 自动化测试：`tests/test_session_store.py`、`tests/test_desktop_sessions.py`、`tests/test_chat_history.py`
- 实现说明：`docs/P02_04_DESKTOP_SESSIONS.md`
- 状态与导航：`README.md`、`docs/DEVELOPMENT_REQUIREMENTS.md`、`docs/IMPLEMENTATION_ROADMAP.md`、`docs/TARGET_ROLES.md`
- 开发记录：`workProcess.md`

### 验证结果

- 定向执行仓储、桌面 HTTP、聊天历史、聊天接口和流式 Runtime 共 40 项测试，全部通过。
- 新增 6 项独立测试：3 项仓储行为、3 项真实回环 HTTP 桌面联调；另在已有历史测试增加普通响应和 SSE `done` 的落库序号断言。
- 会话列表测试验证真实消息数、秒时间戳和桌面字段；历史测试验证 6 条消息的最新页 `[4,5]`、`until_seq=0` 扩展为 `[0..5]`、响应页码为 3；用户索引只返回序号 `[0,2,4]`。
- 管理动作测试验证重命名、置顶、标题先创建空 Session、整会话删除及删除后的 404；消息删除测试验证从序号 2 级联删除 4 条，只留下 `[0,1]`，并验证 Assistant 序号拒绝为 `message_not_found`。
- `.\.venv\Scripts\python.exe -X utf8 -W error -m unittest discover -s tests -q`：最终全量 130 项测试通过，本次最终运行 8.142 秒；耗时仅为本机单次记录，不作为性能结论。测试只使用本机线程和 `127.0.0.1` 回环，不访问公网。
- `.\.venv\Scripts\python.exe -X utf8 -W error -m compileall -q -f app.py yanagent tests examples scripts`：通过；`git diff --check`：通过，仅提示 Windows 工作区既有 LF→CRLF 转换信息。
- `desktop/npm run build`：通过，Renderer 共转换 2152 个模块且 Main TypeScript 编译成功。Vite 提示既有字体在运行时解析、Browserslist 数据较旧、主 chunk 较大；这些是非阻断警告，本次没有据此声称前端性能已优化。
- 最初在受限沙箱内执行 Windows asyncio 测试时卡在创建本机 socketpair；在允许本机回环资源的受控环境复跑后定向和全量测试均通过。该现象是测试执行环境限制，不作为产品功能缺陷或通过证据跳过。

### 开发难点与评分

整体难度：**8/10**。本阶段表面是补几个 HTTP 接口，真实难点是同时对齐桌面的分页方向、实时消息序号、自动标题竞态和删除后的上下文因果关系，并保持所有操作仍走同一份 SessionStore。

| 难点 | 难度 | 容易出现的问题 | 实现方式与证据 |
|---|---:|---|---|
| 历史分页与时间线跳转 | 7/10 | 数据库按升序存储，界面却把第 1 页定义为最新；翻页时重复消息；跳到旧消息只加载目标页导致中间断层 | Store 先确定最新页边界，再恢复页内升序；`until_seq` 计算目标所在的最新向前页并返回连续区间；`[4,5]` 与 `[0..5]` HTTP 测试验证 |
| 删除/重新生成的上下文一致性 | 8/10 | 只删屏幕气泡不删数据库；删掉中间问题却保留受它影响的后续回答；用数组下标误删 | 使用稳定 User `_seq` 定位；明确单轮与级联两种事务规则；桌面删除/重新生成统一级联；消息数量同事务扣减并用数据库历史断言 |
| 实时响应与数据库序号关联 | 7/10 | 新消息只有临时 UI ID，刷新前无法删除；在 Assistant 落库前就发 `done`，返回虚假序号 | `begin_chat` 返回 User 序号，`finish_chat` 返回 Assistant 序号；落库成功后普通/SSE 才回写；两条历史测试分别验证 `(0,1)` 和 `(2,3)` |
| 首轮自动标题竞态 | 7/10 | 桌面标题请求先于聊天建会话而 404；两条创建路径互相覆盖标题或消息 | `INSERT ... ON CONFLICT DO UPDATE` 放在立即事务；缺失时建空会话，存在时只更新标题；测试证明随后追加消息和再次改标题不丢数据 |
| 线程 HTTP 与异步仓储桥接 | 6/10 | 每个请求使用 `asyncio.run` 建不同循环；关闭时产生悬空任务；控制接口卡死无期限等待 | `AgentRuntime.execute()` 把短控制协程提交到进程唯一常驻循环，设置有限等待并统一映射仓储错误；全量 HTTP/Runtime 回归通过 |

### 岗位要求关联与实践证据

- **小米职责1～2（任务接入、上下文管理、结果回写、Sessions/Gateway 思路）**：本阶段形成桌面请求→HTTP 校验→常驻 Runtime→SessionStore→桌面 JSON 的真实会话管理链路，并解决标题竞态、历史分页和实时序号；仍是单机 default Agent，没有云端 Runtime、多 Agent Gateway 或生产认证。
- **小米职责6～7（稳定性、可观测性、成本与维护性）**：确定性标题避免额外模型 Token；删除与计数同事务；错误码和中文文件/函数日志支持定位；未做生产压测、成本仪表盘或性能提升测量。
- **小米要求3（上下文管理、Verification Loop 实践）**：可讲述为什么重新生成必须截断受旧输入影响的后续上下文，以及如何用真实 HTTP→SQLite 断言验证；Token 预算、摘要、同 Session 排队仍未实现。
- **字节用户增长职责1～2、质量 Agent 职责2～3（任务链路、上下文准确、执行管控和可复用框架）**：稳定序号、历史扩页、删除语义、统一适配服务和 130 项回归是工程化证据；没有自规划、任务拆解、多工具编排、需求到代码生成或亿级用户规模证据。
- **腾讯职责2～3及要求1～2/6（Memory、质量保障、系统思维）**：实现的是同 Session 短期 Memory 的产品读取/修改闭环，并用竞态、分页、错误和删除测试保障；不等于长期 Memory、Reflection、RAG、系统 Benchmark 或性能成本体系。
- **岗位通用 Coding Agent 实践**：本阶段在保持既有桌面 TypeScript 契约不变的情况下补 Python 后端，使用专项文档、确定性 Fake/SQLite/HTTP 测试和全量回归构成 Verification Loop；没有修改或声称贡献 Claude Code/Codex/Cursor 本身。

### 面试可讲事实与边界

- 可以表述：为自研 Agent Runtime 接通桌面 Session 管理，支持真实 SQLite 会话列表、最新页历史分页、用户消息索引、重命名、置顶、删除和自动标题；设计 `until_seq` 连续扩页支持时间线跳转。
- 可以表述：用稳定消息序号实现单轮删除和级联截断；桌面重新生成先删除目标问题及后续上下文再重发，避免保留已受旧输入影响的回答；普通/SSE 完成事件携带真实落库序号。
- 可以表述：处理首轮标题与聊天建会话的并发先后问题，使用原子 upsert；通过真实回环 HTTP 和全量 130 项测试验证接口到数据库闭环。
- 不可以表述：已经完成多租户认证、同 Session 串行调度、未结束 Run 崩溃恢复、Token 压缩、长期记忆、工具循环、Multi-Agent 或生产性能优化；这些属于 P02-05、P03～P05、P09～P10。

### 后续事项

- 下一项严格执行 P02-05：加强 `user_id + agent_id + session_id` 的接口级归属验证，验证并发写入边界，并在启动时将上次未结束的 Run 标记为 interrupted。
- P05-02 再实现同一 Session 默认排队、不同 Session 并行的完整 Bridge 策略；P02-04 的存储事务不等于 Run 调度已经串行。
- P05-04 实现 Token 预算、完整轮次裁剪和摘要；P02-04 历史接口始终展示完整记录，不用物理删除冒充上下文压缩。

## 2026-10-22：P02-05 隔离、并发写入与 Run 恢复

### 需求

按照 `docs/DEVELOPMENT_REQUIREMENTS.md` 和最新 `AGENTS.md` 完成 P02-05：所有 Session/Message/Run 查询与更新强制校验 `user_id + agent_id + session_id` 完整归属；验证同一 Session 并发写入不会产生重复序号或错误计数；后端启动接流量前将上次进程遗留的 `queued/running` Run 标记为 `interrupted`。同时接通普通聊天、SSE、取消和模型错误的真实 Run 终态，避免 `runs` 表继续只是空 Schema。

### 实际完成内容

- 新增 `yanagent/sessions/runs.py`，实现绑定可信用户/Agent 作用域的 `RunStore` 和不可变 `StoredRun`。Run 创建时在 `BEGIN IMMEDIATE` 事务内验证目标 Session 完整归属，读取和终态更新同时匹配 `request_id + user_id + agent_id + session_id`。
- Run 只允许 `queued/running` 原子转换到 `completed/failed/cancelled/interrupted` 一次；重复完成、错误 Session、错误用户或错误 Agent 均返回未修改，不会覆盖既有终态。
- 普通聊天和 SSE 在用户消息落库后创建 `running` Run；模型回答和 Assistant 消息保存成功后写 `completed + finish_reason + usage`；统一模型错误写 `failed + error_code`；显式停止写 `cancelled`。
- `YanAgentHTTPServer` 在开始接受请求前执行启动恢复：当前可信作用域内遗留的 `queued/running` 被写为 `interrupted`，同时记录 `process_restarted`、`run_interrupted` 和完成时间；其他作用域与已有终态不变。
- 新增 `RunAlreadyExistsError` 并映射为 HTTP 409，防止重复 `request_id` 覆盖或复用原 Run。日志只记录 ID、状态和稳定错误码，不保存消息正文、API Key、Usage 明细或原始数据库异常。
- 保留 SessionStore 已有 `BEGIN IMMEDIATE` 写事务，并增加两个独立仓储并发追加 20 条消息的测试：返回序号、数据库序号均严格为 `0..19`，正文无覆盖，`message_count=20`。
- 增加绕过 UI 的真实 HTTP 越权测试：数据库存在另一个用户的 `hidden-only` 会话和隐藏正文，但默认桌面列表不展示，直接请求历史得到 404，错误响应不包含隐藏内容。
- 普通与流式成功请求、流式取消和模型认证失败现在均检查 `runs` 表真实终态；新增 Server 构造测试确认恢复发生在服务接流量前，而不是只存在一个未调用的辅助函数。
- 新增 `docs/P02_05_ISOLATION_RECOVERY.md`，同步 README、需求文档 v1.7、路线图、岗位映射和启动能力日志；P02-05 与整个 P02 标记完成，下一项为 P03-01。

### 涉及文件

- Run 仓储与导出：`yanagent/sessions/runs.py`、`yanagent/sessions/__init__.py`
- 聊天与流式生命周期：`yanagent/chat.py`、`yanagent/runtime/streaming.py`
- 服务启动恢复与错误映射：`app.py`、`yanagent/errors.py`
- 自动化测试：`tests/test_run_store.py`、`tests/test_session_store.py`、`tests/test_desktop_sessions.py`、`tests/test_chat_history.py`、`tests/test_chat_integration.py`
- 实现说明：`docs/P02_05_ISOLATION_RECOVERY.md`
- 状态与导航：`README.md`、`docs/DEVELOPMENT_REQUIREMENTS.md`、`docs/IMPLEMENTATION_ROADMAP.md`、`docs/TARGET_ROLES.md`
- 开发记录：`workProcess.md`

### 验证结果

- P02-05 定向测试：Run 生命周期、失败、取消、启动恢复、普通/SSE 成功持久化和三元归属测试通过。
- 并发写入：两个 `SessionStore` 同时追加 20 条消息，所有序号唯一连续，正文集合完整，会话计数准确。
- 归属隔离：错误 user、agent 或 session 均不能读取或结束目标 Run；绕过桌面直接访问其他用户 Session 得到 404 且不泄露正文。
- 恢复幂等：默认作用域活动 Run 在 Server 构造时转为 `interrupted`；已完成和其他作用域的 Run 保持原状态；第二次恢复数量为 0。
- `.\.venv\Scripts\python.exe -X utf8 -W error -m unittest discover -s tests -p "test_*.py"`：全量 137 项测试通过；测试只使用本机 SQLite、线程和 `127.0.0.1` 回环，不访问公网。
- `.\.venv\Scripts\python.exe -X utf8 -W error -m compileall -q -f app.py yanagent tests examples scripts`：通过。
- `desktop/npm run build`：通过，Renderer 转换 2152 个模块且 Main TypeScript 编译成功；字体运行时解析、Browserslist 数据和大 chunk 为既有非阻断警告，本阶段没有据此声称前端性能已优化。
- `git diff --check`：通过，仅提示 Windows 工作区既有 LF→CRLF 转换信息。
- Windows 受限沙箱内的回环 HTTP 测试仍会阻塞；在允许本机回环资源的受控环境复跑定向与全量测试通过。该限制没有被当作功能失败，也没有跳过测试。

### 开发难点与评分

整体难度：**8/10**。难点不是把一行状态写入数据库，而是让完整归属、消息事务、普通/流式/取消/错误四条终态路径和进程恢复使用同一套可验证语义，同时不把数据库串行写误写成已经实现 Bridge 调度。

| 难点 | 难度 | 容易出现的问题 | 实现方式与证据 |
|---|---:|---|---|
| 完整归属与非泄露错误 | 8/10 | 只凭 `session_id` 或 `request_id` 查询；猜中 ID 后读到别人历史；错误响应回显隐藏正文 | Store 构造时绑定 user/agent，Session/Run 操作再强制匹配 session；跨用户/Agent/Session 单测与真实 HTTP 404 非泄露测试验证 |
| 并发序号和计数事务 | 8/10 | 两个写入都读取同一最大序号；一条覆盖或冲突；消息插入成功但计数丢失 | `BEGIN IMMEDIATE` 中完成读取最大序号、整批插入和计数更新；两个仓储并发 20 写验证 `0..19`、正文集合和计数 |
| 多入口 Run 终态一致性 | 8/10 | SSE 已发 done 但终态未保存；取消被记录为失败；错误终态保存异常覆盖原模型错误；重复完成覆盖结果 | 普通和 SSE 均在成功对外返回前完成 Assistant 与 Run；取消、AgentError、未知异常分别映射；活动状态条件保证一次转换；对应数据库断言通过 |
| 启动恢复与作用域 | 7/10 | 所有历史 running 永久悬挂；恢复误伤别的用户；已完成记录被再次改写；服务先接流量再恢复 | Server 初始化阶段按可信 user/agent 原子更新活动 Run；终态/异作用域/幂等测试验证，恢复数量写中文日志 |
| P02 与 P05 边界 | 6/10 | 把 SQLite 写锁当成同 Session 模型任务已经排队；崩溃后盲目重放可能有副作用的请求 | 文档明确本阶段只保证数据事务与状态收口；同 Session 默认排队、不同 Session 并行、续跑/幂等策略留给 P05 Bridge |

### 岗位要求关联与实践证据

- **小米职责1～2（上下文管理、执行编排、本地 Runtime、Sessions）**：实现从桌面消息到 Session、Run 创建、模型调用、结果回写和启动恢复的可追踪链路，完整归属和遗留状态收口可作为 Sessions/Runtime 工程证据；当前没有云端 Runtime、Gateway 多 Agent 路由或生产认证。
- **小米职责6～7（稳定性、合规、可观测性、维护性）**：越权不泄露、事务写入、确定性终态、启动恢复和中文安全日志属于稳定性与数据边界实践；没有生产压测、SLA、成本仪表盘或合规审计结论。
- **小米要求3（上下文、子 Agent 委派、Verification Loop）**：本阶段可讲述如何用 Fake Provider、真实 HTTP/SSE、SQLite 状态和 137 项回归构成 Verification Loop，以及为何数据库事务不等于调度；没有实现子 Agent 委派。
- **字节职责1～2、质量 Agent 职责2～3（任务执行、多 Agent 流转、执行管控和调试评测）**：Run 状态机基础、错误/取消/重启路径和确定性回归属于任务执行管控基础；尚无自规划、任务拆解、多 Agent 流转、需求到代码生成或亿级规模证据。
- **腾讯职责1～3及要求1～2/6（调度基础、Memory、质量保障、系统思维）**：用 Python/SQLite 实现短期会话 Memory 的归属、并发一致性和 Run 账本，并建立隔离/恢复测试；不等于完成 Planning、Reflection、完整调度引擎、长期 Memory、RAG 或系统 Benchmark。
- **岗位通用工程表达**：`docs/P02_05_ISOLATION_RECOVERY.md` 明确状态转换、事务边界、失败语义和未实现范围，可以复现并验证，不把计划项包装成完成项。

### 面试可讲事实与边界

- 可以表述：为自研 Agent Runtime 实现完整 Session/Run 数据归属，所有操作以用户、Agent、Session 作为作用域；通过直接 HTTP 越权测试确认猜中 Session ID 也不能读取数据。
- 可以表述：使用 SQLite 立即事务保证并发消息序号与计数一致，用两个独立仓储 20 路并发写验证没有重复、覆盖或丢失。
- 可以表述：接通普通、SSE、取消和错误的 Run 生命周期，并在服务接流量前将上次遗留活动 Run 原子标记为 interrupted；通过真实回环 HTTP 和数据库断言验证。
- 不可以表述：已经完成远程多租户认证、同 Session 请求队列、跨 Session 调度、崩溃自动续跑、生产并发压测、工具循环、长期记忆或 Multi-Agent。这些分别属于 P05、P03～P04、P09～P11。

### 后续事项

- 下一项严格执行 P03-01：完善工具定义、唯一名称、描述、参数 JSON Schema、风险、并行标记和作用范围，并导出统一模型工具 Schema。
- P05-02 再实现同 Session 默认排队、不同 Session 并行、追加指令和背压；本阶段仅证明 SQLite 数据写入正确。
- P05 设计恢复策略时必须处理“User Message 已落库但 Run 尚未创建”的崩溃窗口，并区分可安全重试与可能产生副作用的任务。

## 2026-10-23：P03-01 工具注册与统一 Schema

### 需求

按照 `docs/DEVELOPMENT_REQUIREMENTS.md` 和最新 `AGENTS.md` 完成 P03-01：完善 `ToolDefinition`，支持唯一名称、说明、参数 JSON Schema、风险等级、是否允许并行和作用范围；实现可发现的线程安全注册表，并导出 ModelProvider 可直接使用的供应商无关 Schema。严格保持阶段边界，不提前把注册功能写成工具已经可执行。

### 实际完成内容

- 将 `yanagent/tools/manager.py` 从空骨架实现为工具定义和注册基础。新增严格 `ToolDefinition`，包含 `name / description / parameters / handler / risk_level / parallel_safe / scope / requires_confirmation`。
- 工具名与现有 Provider 协议保持一致，只接受 1～64 位 ASCII 字母、数字、下划线或连字符；说明必须非空且限制长度；handler 必须可调用。
- 风险等级固定为 `low / medium / high`，作用范围固定为 `global / user / agent / session / workspace`，并行与确认标记必须为真正布尔值，避免 `1` 等隐式值进入权限和调度逻辑。
- 参数 Schema 只接受严格 JSON：拒绝循环引用、非字符串键、非有限数字和 Python 私有对象；顶层必须是 object，`properties` 必须是对象，`required` 只能引用已声明属性且不能重复。
- 顶层 `additionalProperties` 默认补为 `false`，显式允许未知字段会被拒绝。这样模型看到的 Schema 与后续 P03-03“未知参数拒绝”目标一致，不会出现模型被允许发送、执行层又拒绝的契约冲突。
- `ToolManager.register()` 在锁内执行名称唯一检查，同名工具明确抛 `ToolAlreadyRegisteredError`，不允许后注册实现静默覆盖 handler。注册前再次复制定义，避免调用方后改原 Schema 污染注册表。
- 新增 `get()`、`names()`、`schemas()` 和 `catalog()`：读取与导出均返回独立快照；工具按名称排序，确保注册先后不改变模型请求和测试结果。
- `schemas()` 只向模型输出 `name + description + parameters`；`catalog()` 才包含风险、并行、范围和确认元数据。安全策略字段不会作为未知 Provider 字段发送给模型。
- 导出的统一 Schema 已通过现有 `openai_compatible.prepare_request()` 验证，可继续由 Provider 适配层包装为 Chat Completions 的 function tool 格式。
- `execute()` 继续明确抛出未实现错误；P03-01 没有执行 handler，没有接入聊天，也没有把风险元数据冒充权限控制。时间/计算器、参数执行和权限分别留给 P03-02～P03-04。
- 参考 CowAgentByYan `BaseTool` 的 `name / description / params / parallel_safe` 和 ToolManager 注册概念，但没有复制其插件装载、MCP 生命周期或完整执行器；YanAgent 使用自己的显式定义、快照和阶段化边界。
- 新增 `docs/P03_01_TOOL_REGISTRY.md`，同步 README、需求文档 v1.8、路线图、P01 Provider 说明和岗位映射；P03-01 标记完成，下一项为 P03-02。

### 涉及文件

- 工具定义与注册：`yanagent/tools/manager.py`
- 工具公开接口：`yanagent/tools/__init__.py`
- 自动化测试：`tests/test_tool_registry.py`
- 实现说明：`docs/P03_01_TOOL_REGISTRY.md`
- 状态与导航：`README.md`、`docs/DEVELOPMENT_REQUIREMENTS.md`、`docs/IMPLEMENTATION_ROADMAP.md`、`docs/P01_03_PROVIDER.md`、`docs/TARGET_ROLES.md`
- 开发记录：`workProcess.md`

### 验证结果

- P03-01 新增 11 项定向测试：合法定义规范化、非法名称/元数据/Schema、输入与输出快照隔离、重名不覆盖、并发唯一注册、稳定排序、内部元数据隔离和 Provider 兼容均通过。
- 并发注册测试用两个线程同时注册 `calculator`，结果严格为一个 `registered`、一个 `duplicate`，注册表最终只有一项。
- Schema 适配测试将 `ToolManager.schemas()` 直接交给 `prepare_request()`，成功生成 Chat Completions function tool 包装；模型 Schema 不含风险、范围或 handler。
- 修改调用方原始 Schema、`get()` 返回定义或 `schemas()` 返回字典不会污染注册表中的保存快照。
- `.\.venv\Scripts\python.exe -X utf8 -W error -m unittest tests.test_tool_registry -v`：11 项定向测试通过。
- `.\.venv\Scripts\python.exe -X utf8 -W error -m unittest discover -s tests -p "test_*.py"`：全量 148 项测试通过，本次最终运行 12.403 秒；耗时仅为本机单次记录，不作为性能结论。
- `.\.venv\Scripts\python.exe -X utf8 -W error -m compileall -q -f app.py yanagent tests examples scripts`：通过。
- `git diff --check`：通过，仅提示 Windows 工作区既有 LF→CRLF 转换信息。
- 定向测试最初用 `asyncio.run()` 验证未实现入口时，在 Windows 受限沙箱卡在事件循环初始化；改为直接推进协程到首个异常后，测试不再依赖 socketpair。全量含 HTTP/asyncio 测试仍在允许本机回环的受控环境通过。

### 开发难点与评分

整体难度：**7/10**。核心难点是同时定义模型可理解的 Schema、内部安全元数据和后续执行边界，既不能让坏定义进入系统，也不能在 P03-01 过度实现完整 JSON Schema 或权限执行。

| 难点 | 难度 | 容易出现的问题 | 实现方式与证据 |
|---|---:|---|---|
| 内部元数据与模型 Schema 分层 | 7/10 | 把 risk、scope、handler 发送给 Provider 导致协议拒绝；或模型 Schema 与执行定义分成两份后漂移 | 单一 ToolDefinition 保存全部信息；`model_schema()` 只投影三字段，`catalog_entry()` 导出内部字段；Provider 适配测试验证 |
| Schema 安全子集 | 7/10 | 循环对象导致递归崩溃；NaN 无法严格编码；required 引用不存在字段；允许未知字段与后续执行策略冲突 | 递归严格 JSON 复制、活动对象检测、封闭 object Schema、required 一致性检查；8 类坏 Schema 测试验证 |
| 注册唯一性和快照隔离 | 7/10 | 两线程同时检查后都注册成功；后注册工具替换原 handler；外部字典修改导致运行中的工具定义漂移 | 唯一检查和写入放在同一 RLock；重复明确失败；构造、注册、读取和导出多次复制；并发和污染测试验证 |
| 风险、并行与范围语义 | 6/10 | 用任意字符串导致后续策略分支失控；把“parallel_safe=True”误解为当前已经并行执行 | 使用固定 Literal/运行时白名单和严格 bool；文档明确当前只保存元数据，P03-04/P04 才消费 |
| 阶段边界 | 5/10 | 注册表完成后顺手执行 handler，从而跳过参数校验、权限和超时；或保留全部空实现导致 P03-01 没有真实业务价值 | 完成定义/注册/发现/适配，`execute()` 保持显式未实现并有测试；后续编号和边界写入专项文档 |

### 岗位要求关联与实践证据

- **小米职责1、职责3（Agent 完整链路、Tooling/MCP 信息打通）**：本阶段实现统一工具描述、唯一注册和 Provider Schema 边界，是内置工具与未来 MCP 工具共享入口的协议基础；没有实现 MCP Client/Server、企业数据/监控/CI 接入或真实工具执行。
- **小米职责6～7（安全、稳定性、可维护性）**：封闭参数 Schema、风险/范围元数据、重名拒绝、线程安全注册和中文定位日志属于安全与维护基础；没有权限 UI、生产压测、成本或性能指标。
- **字节质量 Agent 职责2～3（多工具编排、可复用框架、工具协议规范）**：统一 ToolDefinition、稳定 Schema 和确定性注册测试可作为工具协议规范证据；没有多工具调用编排、测试生成、代码评审或结果汇总验证。
- **腾讯职责1～2及要求2/4（工具调用执行引擎、Tool Use、工具描述）**：实现了 Tool Use 的定义和发现层，可解释模型 Schema 与内部安全字段为何分离；尚未实现执行引擎、Planning、Reflection 或真实 Prompt 工具选择效果。
- **小米要求4、腾讯要求3/5（开源机制拆解和技术选型）**：实际对照 CowAgentByYan `BaseTool`/ToolManager 的字段与并行标记，选择显式数据定义而不是类扫描；这只是一个开源项目的局部机制拆解，不等于熟悉 OpenClaw、LangGraph、AutoGen、CrewAI 或 MetaGPT。
- **Verification Loop 实践**：用坏 Schema、重复/并发注册、快照污染和 Provider 转换构成确定性验证；这是工程回归，不等于 Agent 自主验证和修复闭环。

### 面试可讲事实与边界

- 可以表述：为自研 Agent Runtime 设计供应商无关 ToolDefinition，统一名称、说明、封闭 JSON Schema、风险、并行安全和数据作用范围，并由 Provider 适配层转换厂商格式。
- 可以表述：实现线程安全的唯一注册和多层快照隔离，用并发测试证明同名工具只有一个注册成功，用适配测试证明 Schema 能直接进入现有模型请求链路。
- 可以表述：参考 CowAgent 工具基类和管理器后，刻意分离模型可见 Schema 与内部权限/调度元数据，避免协议耦合并为 MCP 复用入口预留边界。
- 不可以表述：Agent 已经能调用计算器/时间工具、已完成参数校验、权限确认、超时截断、多工具循环、MCP、Sandbox 或工具并行执行。这些属于 P03-02～P04、P06 和 P08。

### 后续事项

- 下一项严格执行 P03-02：实现 `current_time` 和安全计算器；计算器使用受限解析，禁止 `eval/exec` 和任意函数、属性或导入。
- P03-03 再实现真实 ToolCall 参数类型校验、未知工具、统一 ToolResult、超时、异常和输出截断；当前参数 Schema 只定义接口。
- P03-04 将风险、范围和 `requires_confirmation` 与 `deny / ask / allow` 结合；在确认 UI 接通前，需要确认的工具默认拒绝。

## 2026-10-27：P03-02 安全示例工具

### 需求

按照 `docs/DEVELOPMENT_REQUIREMENTS.md` 和最新 `AGENTS.md` 完成 P03-02：实现 `current_time` 与计算器；计算器必须使用受限解析，不能执行任意 Python 代码。保持阶段边界，不提前把独立 handler 描述成统一工具执行器或模型工具循环。

### 实际完成内容

- 新增 `yanagent/tools/examples.py`，实现 `current_time_info()` 与异步 `current_time_handler()`。工具按需读取本机时间，返回日期、时间、中文星期、UTC 偏移和 ISO 8601 的严格 JSON 文本，不访问网络或用户私有数据。
- 时间辅助函数支持注入带时区的固定 `datetime`，让星期和偏移测试与真实时钟、测试机器地区解耦；无参数 handler 对未知字段明确失败，不静默忽略模型输入。
- 实现 `calculate_expression()` 与异步 `calculator_handler()`。表达式先由 `ast.parse(mode="eval")` 解析，再由自有递归函数对白名单节点求值；没有使用 `eval / exec / compile / shell`。
- 计算器仅允许整数、有限小数、括号、加减乘除、整除、取余、有限次幂和单目正负号；拒绝名称、调用、导入、属性、下标、容器、布尔值、复数、位运算、比较及条件表达式。
- 增加表达式 256 字符、64 个 AST 节点、16 层求值深度、指数绝对值 100、结果绝对值 `10^100` 五类上限，避免把“没有任意代码执行”误当成“不会被资源滥用”。
- handler 防御性校验精确参数集合：时间工具必须为空对象，计算器必须且只能包含字符串 `expression`；统一 JSON Schema 验证仍按计划留给 P03-03。
- 新增 `current_time_definition()`、`calculator_definition()`、`safe_example_definitions()` 和 `register_safe_example_tools()`。两个工具均标记为低风险、全局范围、并行安全且无需确认，统一经过 P03-01 `ToolManager` 注册和 Schema 导出。
- 关键路径增加包含文件名和函数名的中文日志；计算器日志只记录表达式长度、拒绝原因和结果类型，不回显完整表达式。
- 参考 CowAgentByYan 把准确时间放在按需工具而非长期 Prompt 的产品边界；计算器采用 YanAgent 自己的 AST 白名单设计，没有引入参考项目的插件、执行器或文件/进程能力。
- 新增 `docs/P03_02_SAFE_TOOLS.md`，同步 README、需求文档 v1.9、路线图、P03-01 后续状态和岗位映射；P03-02 标记完成，下一项为 P03-03。

### 涉及文件

- 安全示例工具：`yanagent/tools/examples.py`
- 工具公开接口：`yanagent/tools/__init__.py`
- 自动化测试：`tests/test_safe_tools.py`
- 实现说明：`docs/P03_02_SAFE_TOOLS.md`
- 状态与导航：`README.md`、`docs/DEVELOPMENT_REQUIREMENTS.md`、`docs/IMPLEMENTATION_ROADMAP.md`、`docs/P03_01_TOOL_REGISTRY.md`、`docs/P02_04_DESKTOP_SESSIONS.md`、`docs/P02_05_ISOLATION_RECOVERY.md`、`docs/TARGET_ROLES.md`
- 开发记录：`workProcess.md`

### 验证结果

- P03-02 新增 11 项测试：固定时间、时间 JSON、无参数边界、运算正确性、结果格式、不使用 `eval`、危险语法拒绝、资源限制、参数精确性、安全元数据和统一注册均通过。
- 通过实际替换 `builtins.eval` 为抛错函数后计算 `(2 + 3) * 4`，结果仍为 20，证明正常计算路径不依赖 Python `eval`。
- `__import__('os').system(...)`、`open(...)`、变量、属性、下标、列表、位移、布尔值、除零、复数、巨大指数和非有限浮点等输入均得到受控 `SafeToolError`，没有执行副作用。
- `register_safe_example_tools()` 注册后名称稳定为 `calculator / current_time`，模型 Schema 继续封闭未知字段，内部风险元数据不混入 Provider Schema。
- `tests.test_safe_tools + tests.test_tool_registry` 共 22 项定向测试通过。
- `python -m compileall`、全量 159 项回归和 `git diff --check` 在最终代码与文档更新后通过。

### 开发难点与评分

整体难度：**7/10**。难点不是四则运算本身，而是确保解析器没有代码执行入口，同时限制合法但可能消耗大量 CPU/内存的数学表达式，并保持 P03-02 与后续统一执行、权限阶段的边界。

| 难点 | 难度 | 容易出现的问题 | 实现方式与证据 |
|---|---:|---|---|
| 受限解析而非代码执行 | 8/10 | 直接 `eval` 可访问导入、文件、对象属性；简单字符串替换容易绕过 | `ast.parse(mode="eval")` 只解析，递归求值仅接收 Constant、指定 BinOp/UnaryOp；危险语法矩阵和禁用 `eval` 测试验证 |
| 资源滥用边界 | 7/10 | `2**超大指数`、超长或超深表达式虽不是任意代码，也可能耗尽资源 | 在求值前后限制字符、节点、深度、指数和数值绝对值；巨大指数、复杂表达式和非有限结果测试验证 |
| 工具本体与统一执行器分层 | 6/10 | handler 可调用后误称工具循环已完成；或把 P03-03 的所有校验提前写进单个工具 | handler 只做必要防御和业务计算，注册定义可供 Provider 使用；`ToolManager.execute()` 仍显式未实现，文档列出 ToolResult/超时/截断边界 |
| 时间与测试确定性 | 5/10 | 测试依赖当前秒数和机器时区，跨机器不稳定；Prompt 中固定时钟会过期 | 时间按需读取；辅助函数允许注入 aware datetime；固定 +08:00 用例验证中文星期、偏移和 ISO 8601 |

### 岗位要求关联与实践证据

- **小米职责1、职责3和职责6（Agent 链路、Tooling、安全稳定性）**：两个真实工具通过统一定义和注册表暴露，计算器具备代码执行隔离与资源上限；当前没有接入 MCP、企业系统、权限 UI 或操作系统 Sandbox。
- **字节质量 Agent 职责2～3（多工具调用、执行管控、可复用框架）**：工具本体与定义分离、统一注册、稳定 Schema 和恶意输入测试属于可复用 Tooling 基础；没有完成模型多工具编排、结果汇总或质量业务工作流。
- **腾讯职责1～2及要求1～2/4（执行引擎、Tool Use、Python 与工具描述）**：用 Python AST 实现白名单解释器，并为模型提供清晰的能力/限制描述；尚未完成统一执行引擎、Planning、Reflection 或 ToolResult 生命周期。
- **Verification Loop 实践**：先列出允许/拒绝语法和资源上限，再用 11 项行为测试验证，且全量回归保持通过；这是确定性工程验证，不等于 Agent 自主验证、修复和重试闭环。

### 面试可讲事实与边界

- 可以表述：为 Agent 实现低风险时间和计算工具；计算器不使用 `eval`，而是 AST 白名单解释，并对表达式规模、递归深度、指数和结果范围施加限制。
- 可以表述：将工具业务 handler、模型 Schema 和内部安全元数据分层，通过注册表统一暴露；用恶意表达式矩阵和禁用 `eval` 测试证明代码执行路径被封闭。
- 可以表述：参考开源 Agent 将实时信息做成按需工具，避免在长期 Prompt 中写入会过期的时钟，并用可注入时间保证测试确定性。
- 不可以表述：模型已经能自动调用工具、所有 JSON Schema 已统一校验、错误已转换为 ToolResult、权限/确认/超时/截断已完成，或计算器等同操作系统 Sandbox。这些属于 P03-03～P04 或更强隔离层。

### 后续事项

- 下一项严格执行 P03-03：把 `ToolCall` 接到注册表 handler，统一校验必填、类型和未知字段，处理未知工具、损坏参数、超时、异常和输出截断，并始终返回关联原 `tool_call_id` 的 `ToolResult`。
- P03-04 再实现 `deny / ask / allow` 和作用范围；尚未接入确认 UI 时，需要确认的操作默认拒绝。
- P04 才把模型工具请求、Assistant 原始调用消息、Tool Result 和下一轮模型请求组成真正 Agent Loop。

## 2026-10-28：P03-03 参数校验与统一工具结果

### 需求

按照 `docs/DEVELOPMENT_REQUIREMENTS.md` 和最新 `AGENTS.md` 完成 P03-03：校验工具必填参数、类型与未知字段，处理损坏参数和未知工具；通过 `ToolManager` 统一生成 `ToolResult`，处理单工具超时、handler 异常、返回类型和大输出截断。保持阶段边界，不把最小失败关闭闸门描述为完整权限系统，也不提前实现模型工具循环。

### 实际完成内容

- 新增 `yanagent/tools/validation.py`，实现显式 JSON Schema 子集：object、array、string、integer、number、boolean、null，以及 required、additionalProperties、enum、长度、数组数量和数值范围约束。
- 参数类型严格匹配 JSON 语义，不把 bool 当作 integer/number；对象必填和未知字段在 handler 前检查；嵌套 Schema 最多校验 32 层，内部矛盾约束被识别为工具定义错误，而不是用户参数错误。
- 参数校验成功后深复制再传给 handler，阻止工具修改后续需要持久化的原始 `ToolCall.arguments`。
- 将 `ToolManager.execute()` 从占位实现替换为完整单调用执行链：验证 ToolCall、最小权限闸门、查找工具、校验参数、限时等待 handler、检查字符串结果、截断输出并生成结构化 `ToolResult`。
- 成功、参数失败、未知工具、超时、受控失败、未知异常、错误返回类型和截断结果均保留原 `tool_call_id`；未知异常正文和模型原始参数不会写入结果或日志。
- 新增 `ToolHandlerError`，内部 handler 只有显式使用该类型时才能向模型提供最多 500 字且无控制字符的公开错误；其他异常只返回固定“工具执行失败”。P03-02 `SafeToolError` 改为其子类。
- `ToolManager` 默认单工具超时 30 秒、输出上限 20000 字符；超时允许 0～600 秒，输出允许 64～1000000 字符。大结果保留头部，并在总上限内追加原始字符数截断标记。
- `asyncio.CancelledError` 不被普通异常分支吞掉，外层取消继续传播；协作式超时会取消 handler。文档明确事件循环阻塞或吞取消的 handler 无法被 Python 强制终止，阻塞工具必须另做线程/进程和底层期限。
- 在 P03-04 完成前实施最小失败关闭：只有 `allow` 进入 handler，`deny / ask / 非法模式` 都不执行。尚未消费 risk、scope、requires_confirmation，也没有确认请求 ID，因此没有标记 P03-04 完成。
- 删除 P03-01 中“execute 必须保持未实现”的过期测试，新增 13 项执行测试；同步 README、需求文档 v1.10、路线图、P03 前序说明和岗位映射，下一项更新为 P03-04。

### 涉及文件

- 工具执行与定义：`yanagent/tools/manager.py`
- 参数校验：`yanagent/tools/validation.py`
- 安全示例错误基类接入：`yanagent/tools/examples.py`
- 工具公开接口：`yanagent/tools/__init__.py`
- 自动化测试：`tests/test_tool_execution.py`、`tests/test_tool_registry.py`
- 实现说明：`docs/P03_03_TOOL_EXECUTION.md`
- 状态与导航：`README.md`、`docs/DEVELOPMENT_REQUIREMENTS.md`、`docs/IMPLEMENTATION_ROADMAP.md`、`docs/P03_01_TOOL_REGISTRY.md`、`docs/P03_02_SAFE_TOOLS.md`、`docs/P02_04_DESKTOP_SESSIONS.md`、`docs/P02_05_ISOLATION_RECOVERY.md`、`docs/TARGET_ROLES.md`
- 开发记录：`workProcess.md`

### 验证结果

- P03-03 新增 13 项执行测试：成功关联调用 ID、参数前置拒绝、嵌套 Schema、参数副本、未知工具、最小权限闸门、超时、受控/未知异常、错误返回类型、截断、取消传播和配置边界全部通过。
- 损坏 JSON 正常路径继续由 Provider 严格解析器拒绝；测试还绕过 `ToolCall` 构造校验模拟损坏对象进入执行边界，执行器再次校验并返回关联 `call-1` 的结构化失败，handler 执行次数保持 0。
- 超时测试让 handler 等待 10 秒、管理器期限设为 0.01 秒，结果为超时失败且 handler 的 finally 收到取消；外层任务取消测试确认 `CancelledError` 继续传播。
- 异常测试依次触发受控错误、含敏感占位正文的 RuntimeError 和成功；未知异常正文未进入 ToolResult，第三次调用仍返回 `recovered`，证明单次工具失败不使管理器失效。
- 200 字符输出在 80 字符配置下被截断，结果包含“工具输出已截断”和原始字符数 200，最终内容长度不超过 80。
- P03-01～P03-03 当前 34 项工具专项测试通过；全量 171 项测试通过。本机最终完整回归运行 9.711 秒，该单次耗时不作为性能结论。
- `python -m compileall` 与 `git diff --check` 在最终代码和文档更新后通过；敏感值扫描未发现实际密钥或凭据。

### 开发难点与评分

整体难度：**8/10**。难点在于把模型提供的不可信参数、内部 Schema、异步生命周期和可持久化结果分层：失败必须发生在副作用前，异常不能泄露内部正文，超时不能吞掉外层取消，大输出又必须留下可解释的截断证据。

| 难点 | 难度 | 容易出现的问题 | 实现方式与证据 |
|---|---:|---|---|
| 参数与副作用顺序 | 8/10 | 缺失/未知/错误类型仍进入 handler，产生文件或网络副作用；handler 修改原 ToolCall 破坏历史 | 统一 Schema 前置校验，成功后深复制；四类坏参数和嵌套修改测试证明 handler 未执行/原参数不变 |
| 异步超时与取消语义 | 8/10 | 把外层取消转成普通失败；超时后误称所有代码都已强制停止；阻塞事件循环使期限失效 | `wait_for` 管理协作式 handler，Timeout 转结构化失败，CancelledError 向上传播；两类测试及限制文档验证 |
| 安全错误与可诊断性 | 7/10 | 将异常正文、模型参数或凭据回显给模型/日志；全部固定错误又难以定位 | ToolHandlerError 只允许受控短文本；未知异常只记类型，日志保留文件/函数、call_id、tool 和 reason 分类；连续失败后成功测试验证服务继续 |
| 输出截断一致性 | 7/10 | 直接切片没有标记，模型误以为内容完整；追加标记后超过配置上限 | 先计算含原始字符数的标记，再按剩余空间取头部；80 字符上限测试验证标记与总长度 |
| Schema 支持边界 | 7/10 | 声称完整 JSON Schema 却漏掉组合、引用和 pattern；bool 被 Python 当作 int | 明确实现受控子集并递归校验常用类型/约束，严格 type 比较；文档列出能力，不宣称完整标准实现 |

### 岗位要求关联与实践证据

- **小米职责1、职责3、职责6～7（Agent 链路、Tooling、安全稳定性和可维护性）**：形成从不可信 ToolCall 到结构化结果的统一执行边界，包含副作用前校验、超时、取消、异常脱敏和截断；没有企业系统/MCP 接入、生产压测或 OS Sandbox。
- **字节质量 Agent 职责2～3（多工具编排、执行管控、调试与评测）**：统一 Schema、结果和失败分类为后续多工具编排提供执行管控基础，34 项工具回归提供可复现证据；没有模型多轮编排、测试生成/评审业务流或效果评测。
- **腾讯职责1～3及要求1～2/6（工具执行引擎、Tool Use、质量保障、系统思维）**：用 Python 实现递归参数验证、异步超时和安全错误边界，并验证取消传播与连续服务；尚未完成 Planning、Reflection、完整权限、Agent Loop 或系统 Benchmark。
- **Verification Loop 实践**：从缺失/未知/类型/损坏参数到超时、异常、截断、取消建立失败矩阵，修复测试中发现的 ToolCall 构造期校验差异后复跑专项与全量；这是工程验证回路，不等于 Agent 自主修复闭环。

### 面试可讲事实与边界

- 可以表述：为自研 Agent Runtime 实现统一工具执行器，在 handler 副作用前做递归 Schema 校验，并用深复制保护模型原始调用；成功和失败都关联 tool_call_id。
- 可以表述：将受控业务失败与未知异常分开，未知异常不回显正文；实现单工具超时、外层取消传播、返回类型校验和带原始长度的有界截断。
- 可以表述：通过损坏参数、未知工具、嵌套类型、超时取消、连续异常恢复和大输出测试验证执行器边界，并明确异步协作取消不等于强制杀死阻塞代码。
- 不可以表述：已完成完整 JSON Schema、ask 确认 UI、细粒度 scope/risk 权限、模型自动选工具、多工具并发、聊天工具卡片或 OS 级 Sandbox。这些属于 P03-04～P04 或更强隔离层。

### 后续事项

- 下一项严格执行 P03-04：定义 `deny / ask / allow` 的完整语义，结合 risk、scope 与 requires_confirmation，增加确认请求 ID 和批准/拒绝结果；确认 UI 未接通前 ask 默认拒绝。
- P03-05 接通工具列表接口，并对 P03 阶段重复注册、非法参数、权限拒绝、超时和执行失败做综合接口验收。
- P04 才将工具 Schema 注入模型请求，保存 Assistant 原始工具调用和 Tool Result，并驱动下一轮模型直到最终文本。

## 2026-10-28：P03-04 工具权限基础

### 需求

按照 `docs/DEVELOPMENT_REQUIREMENTS.md` 和最新 `AGENTS.md` 完成 P03-04：定义 `deny / ask / allow` 的确切语义，限制工具可用作用域，为确认流程定义请求 ID 和批准/拒绝结果；桌面确认 UI 尚未接入时，所有需确认操作必须默认拒绝。权限拒绝必须发生在 handler 副作用之前，并保持 P03-04 与 P03-05 工具列表、P04 模型工具循环的阶段边界。

### 实际完成内容

- 新增 `yanagent/tools/permissions.py`，将权限决策从 `ToolManager` 的临时字符串判断拆成无副作用策略函数和显式数据契约：`ToolPermissionContext`、`ToolPermissionDecision`、`ToolConfirmationRequest`、`ToolConfirmationResult`。
- 明确三种模式：`deny` 无条件拒绝且不能被确认覆盖；`ask` 每次调用都要求显式确认；`allow` 只自动放行低风险且未标记 `requires_confirmation` 的工具，中高风险或显式确认工具仍进入确认流程。非法模式失败关闭。
- `ToolPermissionContext.allowed_scopes` 默认只包含 `global`。授权 `user` 必须绑定 `user_id`，授权 `agent` 必须绑定 `user_id + agent_id`，授权 `session` 必须绑定 `user_id + agent_id + session_id`，授权 `workspace` 必须绑定工作区标识；缺少边界时上下文构造直接失败。
- 作用域判断消费 P03-01 的 `scope` 元数据。批准结果只能满足确认条件，不能越过 `deny`、未授权 scope、参数校验或未知工具；默认上下文不会意外开放用户、Agent、Session 或工作区工具。
- 确认请求 ID 使用 `confirm_` 加 32 位 SHA-256 摘要，规范输入绑定 `run_id`、用户/Agent/Session/工作区、`tool_call_id`、工具名、完整参数以及风险/范围元数据。相同调用 ID 稳定，任一关键输入变化都会得到不同 ID。
- 确认结果使用精确枚举 `approved / rejected`，不接受含糊布尔或任意字符串。ID 不匹配、用户拒绝、确认界面不可用、缺少 run 上下文都返回固定安全失败说明。
- `ToolManager.execute()` 新增可选权限上下文与确认结果；参数通过后再决策，handler 只在 `allowed` 结论下运行。所有拒绝仍生成关联原 `tool_call_id` 的 `ToolResult(is_error=True)`。
- 批准结果在 `ToolManager` 内通过线程锁原子消费，阻止并发或重试对同一确认结果重复产生副作用。已消费集合上限为 10000；容量满后默认拒绝，不通过淘汰旧记录重新允许重放。
- 默认 `confirmation_ui_available=False`。因此当前桌面不会弹出确认框，`ask` 以及 `allow` 下的中高风险/显式确认工具都会默认拒绝；测试只用可信构造上下文模拟未来 UI 往返，不把协议测试描述为桌面功能已完成。
- 参考 CowAgentByYan 权限策略中“未知能力失败关闭”“作用域检查不是 OS Sandbox”的边界，但没有复制其 `read-only / workspace-write / full-access` 命令解析器。YanAgent 当前先实现工具目录级的 `deny / ask / allow` 和身份 scope，文件/命令参数级路径策略按 P06 建设。
- 新增 `docs/P03_04_PERMISSION_FOUNDATION.md`，同步 README、需求文档 v1.11、路线图、P03 前序状态、P02 后续状态和岗位映射；P03-04 标记完成，下一项更新为 P03-05。

### 涉及文件

- 权限契约与策略：`yanagent/tools/permissions.py`
- 统一执行入口：`yanagent/tools/manager.py`
- 工具公开接口：`yanagent/tools/__init__.py`
- 自动化测试：`tests/test_tool_permissions.py`、`tests/test_tool_execution.py`
- 实现说明：`docs/P03_04_PERMISSION_FOUNDATION.md`
- 状态与导航：`README.md`、`docs/DEVELOPMENT_REQUIREMENTS.md`、`docs/IMPLEMENTATION_ROADMAP.md`、`docs/P03_01_TOOL_REGISTRY.md`、`docs/P03_02_SAFE_TOOLS.md`、`docs/P03_03_TOOL_EXECUTION.md`、`docs/P02_04_DESKTOP_SESSIONS.md`、`docs/P02_05_ISOLATION_RECOVERY.md`、`docs/TARGET_ROLES.md`
- 开发记录：`workProcess.md`

### 验证结果

- 新增 11 项 P03-04 测试：作用域身份约束、完整上下文规范化、三模式语义、中高风险/显式确认、scope 拒绝、确认 ID 稳定与参数绑定、批准/拒绝、跨 Run 挪用拒绝、handler 前失败、一次性批准消费和 Session 归属放行均通过。
- 权限与统一执行定向共 24 项测试通过；其中 `deny / ask / allow` 拒绝用例的 handler 执行次数为 0，批准重放用例第一次成功、第二次失败，最终执行次数为 1。
- P03 工具专项测试由 34 项增至 45 项；全量 `unittest discover` 共 182 项通过，最终单次回归耗时 9.957 秒。该耗时只记录本机本次运行，不作为性能或吞吐结论。
- `python -m compileall -q yanagent tests` 通过。Windows 异步测试在受限沙箱内创建事件循环本机 socket 时发生等待，改在获准的本机环境运行后立即通过；这是测试执行环境限制，不是权限代码死锁。
- `git diff --check`、敏感值扫描和最终工作区检查通过；没有引入真实 API Key、凭据或外部网络调用。

### 开发难点与评分

整体难度：**8/10**。难点不是写三个 `if`，而是避免“批准”成为万能绕过：需要同时绑定运行、身份、工具、参数和安全元数据，明确 scope 与资源 ACL 的边界，并保证并发重放时最多一个执行进入 handler。

| 难点 | 难度 | 容易出现的问题 | 实现方式与证据 |
|---|---:|---|---|
| 三模式与风险组合 | 7/10 | 把 `allow` 解释为中高风险全自动；把 `ask` 当普通失败而没有可关联请求 | 明确模式表；medium/high 与显式确认在 allow 下仍确认；纯决策测试覆盖三模式和三类确认触发 |
| 确认结果防挪用 | 9/10 | 只绑定工具名，批准后参数或 Session 被替换；跨 Run 复用批准 | 规范 JSON 指纹同时绑定运行、身份、调用 ID、参数和安全元数据；参数变化与跨 Run 测试验证 ID 不同/拒绝 |
| 并发与重放 | 8/10 | 两个协程同时消费同一批准，产生两次外部副作用；无限记录造成内存增长 | 锁内检查并消费 ID；重放测试执行次数为 1；固定容量满后失败关闭 |
| scope 语义与 Sandbox 边界 | 8/10 | 仅有 `scope="session"` 就误认为已校验归属；把工作区分类冒充路径或 OS 隔离 | 每类 scope 要求可信身份字段；默认只开放 global；文档明确目录级能力边界不替代路径检查/容器 |
| 未接 UI 的安全退化 | 6/10 | 为方便联调把 ask 静默当 allow，导致生产环境无按钮却执行敏感操作 | 默认 UI 不可用；所有确认型调用返回固定拒绝，只有显式可信上下文和匹配批准才能执行 |

### 岗位要求关联与实践证据

- **小米职责3、职责6～7（Tooling、Sandbox 边界、安全稳定性与可维护性）**：实现风险、作用域、确认协议和 handler 前失败关闭，明确目录级策略不是 OS Sandbox；没有容器隔离、命令/文件完整 ACL、企业系统或 MCP 授权。
- **字节质量 Agent 职责2～3（多工具执行管控、调试与评测框架）**：权限结论、确认 ID 和结构化失败为后续工具编排提供可测试管控点，45 项工具回归形成确定性证据；没有模型多工具规划、质量业务流或效果评测。
- **腾讯职责1～3及要求2/6（工具执行引擎、Tool Use、质量保障和系统思维）**：将工具元数据、运行身份和执行入口组合成失败关闭权限层，并验证重放/越权/异常路径；尚未完成 Agent Loop、Planning、Reflection 或 Benchmark。
- **开源机制拆解实践**：对照 CowAgent 权限策略的模式、工具分类和“参数级检查不是硬沙箱”说明，选择适合 YanAgent 阶段的显式上下文与确认协议；这不等于完成 CowAgent 全部命令策略或使用 LangGraph/AutoGen 等框架。
- **Verification Loop 实践**：先列出越权、无 UI、跨 Run、参数替换和确认重放失败矩阵，再用纯决策与真实 handler 计数测试验证；这是权限工程验证回路，不等于 Agent 自主修复闭环。

### 面试可讲事实与边界

- 可以表述：为自研 Agent Runtime 设计三模式工具权限层，低风险工具和需确认工具采用不同路径，并以可信身份上下文限制 global/user/agent/session/workspace 范围。
- 可以表述：确认请求 ID 绑定运行、身份、工具调用和参数，批准结果原子一次性消费；通过跨 Run 挪用和重放测试证明拒绝发生在 handler 副作用前。
- 可以表述：参考开源 Agent 的权限策略后，明确区分工具目录级授权、参数级资源 ACL 与 OS Sandbox，避免把字符串 scope 夸大为硬隔离。
- 不可以表述：桌面已经有确认弹窗、模型已经会自动调用工具、工作区文件路径已被完整隔离、已有容器 Sandbox、HTTP 工具列表或 P03 全阶段接口联调。这些属于 P03-05、P04 和 P06。

### 后续事项

- 下一项严格执行 P03-05：接通工具列表接口，并综合覆盖重复注册、非法参数、权限拒绝、超时和执行失败。
- P04 将模型工具调用、权限决策、handler 结果和下一轮模型请求组成真实 Agent Loop；届时需决定确认事件如何进入流式事件协议。
- P06 文件与命令工具必须在 scope 之外继续实现规范路径、工作区根检查、危险参数拒绝和更强隔离，不能把当前 `workspace` 标签直接视为安全沙箱。

## 2026-10-28：P03-05 工具列表接口与阶段综合验收

### 需求

按照 `docs/DEVELOPMENT_REQUIREMENTS.md` 和最新 `AGENTS.md` 完成 P03-05：接通桌面工具列表，并综合覆盖重复注册、非法参数、权限拒绝、超时和执行失败。完成后对 P03 阶段做整体验收，但不提前实现 P04 的模型工具循环或旁路 HTTP 工具执行接口。

### 实际完成内容

- 在 `YanAgentApplication` 中注入应用级 `ToolManager`。生产缺省路径创建独立注册表并注册 P03-02 的 `calculator` 与 `current_time`；测试和未来独立 Agent 可以显式注入自己的注册表。
- 显式注入注册表时严格保留调用方实例，包括空注册表，不会因为“没有工具”而自动补入默认定义，避免测试、不同 Agent 或未来受限运行环境被静默扩大能力。
- 新增 `YanAgentApplication.tools_payload()`，从线程安全目录快照生成桌面接口负载。仅导出 `name + description`，不暴露 handler、参数 Schema、风险、scope、确认对象或任何配置凭据。
- 将 `GET /api/tools` 从固定 `{"tools": []}` 占位响应改为真实应用目录。返回顺序继承 `ToolManager.catalog()` 的名称排序，结果每次独立生成，调用方修改响应不会污染注册表。
- 保持目录与授权分层：工具出现在能力页只表示已经注册，不表示当前请求得到执行授权。实际调用仍必须通过 P03-03 参数校验和 P03-04 模式、作用域、风险及确认检查。
- 刻意没有增加 `POST /api/tools/execute`。P04 的身份、历史、Assistant 工具调用消息和模型后续轮次尚未接好时开放任意执行端点会形成绕过 Agent Loop 的旁路。
- 新增 P03 综合验收：同名注册拒绝且不覆盖；坏参数与 `deny` 的 handler 执行次数为 0；计算器返回 `20` 并关联原调用 ID；慢工具得到结构化超时；未知异常不泄露正文，下一次调用仍成功。
- 对照 CowAgentByYan `/api/tools` 的桌面契约，只复用 `name + description` 的产品接口形状；YanAgent 目录来自显式注册表快照，没有复制参考项目的动态类扫描、插件加载或 MCP 工具发现。
- 新增 `docs/P03_05_TOOL_INTERFACE.md`，同步 README、需求文档 v1.12、路线图、P02/P03 后续状态和岗位映射；P03 全阶段标记完成，下一项更新为 P04-01。

### 涉及文件

- 应用级注册表和目录负载：`yanagent/chat.py`
- 桌面 HTTP 接口与启动日志：`app.py`
- 自动化测试：`tests/test_tool_interface.py`
- 实现与验收说明：`docs/P03_05_TOOL_INTERFACE.md`
- 状态与导航：`README.md`、`docs/DEVELOPMENT_REQUIREMENTS.md`、`docs/IMPLEMENTATION_ROADMAP.md`、`docs/P02_04_DESKTOP_SESSIONS.md`、`docs/P02_05_ISOLATION_RECOVERY.md`、`docs/P03_01_TOOL_REGISTRY.md`、`docs/P03_02_SAFE_TOOLS.md`、`docs/P03_03_TOOL_EXECUTION.md`、`docs/P03_04_PERMISSION_FOUNDATION.md`、`docs/TARGET_ROLES.md`
- 开发记录：`workProcess.md`

### 验证结果

- 新增 5 项 P03-05 测试：默认真实目录、显式空目录隔离、真实回环 `/api/tools`、重复注册/执行前拒绝、计算成功/超时/异常恢复全部通过。
- 回环 HTTP 响应稳定返回 `calculator / current_time`，每项仅包含 `name / description`；旧的空数组占位已被真实注册结果替换。
- 综合拒绝测试中，缺少必填参数与 `deny` 均返回失败 `ToolResult`，handler 执行次数保持 0；重复注册抛出 `ToolAlreadyRegisteredError`。
- 综合执行测试中，`calculator-1` 返回 `20`；慢 handler 返回超时；未知 `RuntimeError` 正文没有进入结果；同一管理器下一次调用返回 `recovered`。
- P03 工具专项测试由 45 项增至 50 项；全量 187 项自动化测试通过，最终单次回归耗时 12.920 秒。该耗时只记录本机本次运行，不作为性能结论。
- 桌面 `npm run build` 通过：Vite 完成 2152 个模块转换，主进程 TypeScript 编译通过。构建保留既有字体运行时解析、Browserslist 数据过期、混合动态/静态导入和大 chunk 警告，本次没有把既有警告误报为新增错误。
- Python 编译、`git diff --check`、敏感值扫描和最终工作区核对通过；本阶段没有外部网络请求或真实凭据。

### 开发难点与评分

整体难度：**6/10**。接口代码本身很短，主要难点是选择正确生命周期和公开边界：注册表必须与应用共享而不是每次 GET 临时创建，目录又不能成为绕过权限或 Agent Loop 的执行入口。

| 难点 | 难度 | 容易出现的问题 | 实现方式与证据 |
|---|---:|---|---|
| 注册表生命周期 | 7/10 | 每次请求新建管理器导致动态注册丢失；使用全局可变单例导致测试/Agent 相互污染 | 由 `YanAgentApplication` 持有并支持构造注入；默认与注入空目录测试验证两条路径 |
| 目录与执行授权分层 | 7/10 | 页面能看到工具就被误认为有权执行；为了联调增加无身份 POST 执行端点 | GET 仅列注册目录，执行仍走 ToolManager 权限；文档明确未提供旁路执行接口 |
| API 信息最小化 | 5/10 | 把 handler、参数、风险或确认内部对象直接序列化给桌面；响应被修改反向污染注册表 | 显式选择 name/description，并基于 catalog 快照重建；字段集合和污染隔离测试验证 |
| 阶段综合验收 | 6/10 | 各专项测试单独通过，但组合入口中参数、权限、超时或异常顺序改变 | 使用一个真实 ToolManager 连续覆盖成功、前置拒绝、超时、未知异常和后续恢复 |

### 岗位要求关联与实践证据

- **小米职责1/3/6～7（Agent Runtime、Tooling、安全稳定性和可维护性）**：完成应用级工具发现接口和统一执行失败矩阵，证明工具目录与授权层分离；没有企业工具、MCP、容器 Sandbox 或生产负载指标。
- **字节质量 Agent 职责2～3（工具执行管控、调试和可复用框架）**：通过真实 HTTP 与结构化失败矩阵验证注册、校验、权限、超时和恢复能够协同工作；没有质量业务工作流、自动生成测试、代码评审 Agent 或效果评测。
- **腾讯职责1～3及要求1～2/6（工具执行引擎、Tool Use、Python 和质量保障）**：形成从应用目录到统一执行器的稳定接口并保留 50 项工具测试；尚未完成模型工具选择、多轮 Agent Loop、Planning 或 Reflection。
- **开源机制拆解实践**：对照 CowAgent 工具页接口选择兼容的最小响应形状，同时保留 YanAgent 显式 ToolDefinition/ToolManager 架构；不等于复制或完成参考项目的插件与 MCP 工具生态。
- **Verification Loop 实践**：将注册、发现、成功、前置拒绝、超时、未知失败和恢复组成可复现的阶段验收；这是工程验证闭环，不等于模型自主发现并修复缺陷。

### 面试可讲事实与边界

- 可以表述：为自研 Agent Runtime 建立应用级工具注册表和桌面发现接口，目录按名称稳定输出并只暴露必要展示字段。
- 可以表述：用真实回环 HTTP 和综合失败矩阵验证重复注册、参数、权限、超时、异常脱敏及失败后恢复，P03 共保留 50 项工具测试。
- 可以表述：把“工具可发现”和“工具获准执行”分层，避免工具管理页面或无身份 HTTP 接口绕过 Runtime 权限。
- 不可以表述：模型已经自动选择并调用工具、桌面已经显示工具执行卡片/确认弹窗、已接入 MCP/企业系统、文件和命令工具已经具备 OS Sandbox。这些属于 P04、P06 和 P08。

### 后续事项

- 下一项严格执行 P04-01：在统一上下文中加入身份、系统规则、工具使用说明、历史和当前输入，并保持内部消息格式供应商无关。
- P04-02 才使用 Fake Provider 接通 `模型 → 工具 → 模型` 非流式循环，保存 Assistant 原始工具调用和对应 Tool Result。
- P04-04/P04-05 再处理流式工具事件、桌面工具卡片和持久化还原；确认 UI 仍需单独接入可信确认结果。

## 2026-10-28：能力页空白修复

### 需求

修复桌面点击“能力”后整页白屏的问题，不扩展 MCP 配置功能范围。

### 实际完成内容

- 将 `GET /api/mcp/servers` 的空集合从对象 `{}` 修正为数组 `[]`，与桌面 `McpServersResult.servers` 契约保持一致。
- 保留 `/api/tools` 和 `/api/skills` 现有行为；本次只修正能力页并行加载时的数据形状错误。
- 增加真实回环 HTTP 回归测试，防止空 MCP 配置再次返回对象并触发前端 `servers.some(...)` 运行时异常。

### 涉及文件

- HTTP 接口：`app.py`
- 自动化测试：`tests/test_tool_interface.py`
- 开发记录：`workProcess.md`

### 验证结果

- `tests.test_tool_interface` 共 6 项测试通过，包含新增的空 MCP 列表真实回环 HTTP 回归测试；本机单次运行耗时 1.153 秒。
- 原有 `/api/tools` 目录、注册隔离、权限拒绝、超时和异常恢复测试继续通过，本次修复未影响工具目录与执行链路。

### 开发难点与评分

整体难度：**1/10**。问题是明确的接口数据形状不一致；关键是通过真实 HTTP 测试固定 `servers` 必须为数组，而不是只修改一行后依赖人工点击验证。

### 尚未完成事项

- 本次不实现 MCP 服务器的新增、保存、测试和运行管理；这里只修复当前空配置占位响应。

## 2026-10-28：P04-01 Prompt 与上下文组装

### 需求

按照 `docs/DEVELOPMENT_REQUIREMENTS.md` 和最新 `AGENTS.md` 完成 P04-01：模型请求中加入可信身份、系统规则、工具使用说明、完整历史和当前输入，继续使用供应商无关的内部 `Message` 格式，并让普通与 SSE 流式入口使用同一上下文契约。本次不提前实现 P04-02 的工具执行循环。

### 实际完成内容

- 新增 `PromptContextBuilder`，将运行时身份、固定系统规则、工具说明、完整持久化历史和当前 User 输入稳定组装为 `System → 历史 → 当前 User`。System Message 只进入本轮模型请求，不写入 `messages` 表。
- 新增不可变的 `RuntimeIdentity` 与 `ModelContext`。身份包含 `user_id / agent_id / session_id / request_id`，拒绝空值、超长值和控制字符；有 SessionStore 时身份从受信作用域取得，不接受用户正文覆盖。
- 系统规则明确事实约束、凭据脱敏、回复语言、工具使用边界和运行时职责：模型只能选择本轮真实提供的工具，必须使用原生 ToolCall，缺少真实 Tool Result 时不得声称已经执行。
- 复用统一 `Message` 契约复制历史和当前输入；模型请求前验证对话顺序及 Assistant ToolCall 与 Tool Result 的调用 ID 配对，拒绝持久化 System 注入和未完成工具轮次。
- 从应用级 `ToolManager` 取得真实模型 Schema，并复制为本轮快照。工具重名、字段不完整、参数顶层不是对象或非标准 JSON 会失败关闭；没有工具时显式发送空列表。
- 普通 `provider.complete(...)` 与流式 `provider.stream(...)` 现在都接收同一组 `context.messages / context.tools`，避免普通链路有 Prompt、流式链路仍使用旧格式。
- 保留阶段边界：模型返回 ToolCall 时现有聊天入口仍抛出 `UnexpectedToolCallError`，不会假装工具已执行；真正的 `模型 → 工具 → 模型` 循环和 Assistant/Tool 消息回写留给 P04-02。
- 修正测试 Echo Provider 对“首条一定是 User”的旧假设，改为读取最后一条当前 User 消息；否则新增 System Prompt 后会把长提示词逐字符流式回显并导致测试超时。
- 新增 `docs/P04_01_PROMPT_CONTEXT.md`，同步 README、实施路线、需求文档 v1.13、P02/P03 后续状态和岗位映射。

### 涉及文件

- Prompt、身份与上下文快照：`yanagent/context.py`
- 应用组装入口和普通 Provider 参数：`yanagent/chat.py`
- SSE 流式 Provider 参数：`yanagent/runtime/streaming.py`
- 自动化测试：`tests/test_prompt_context.py`、`tests/test_chat_history.py`、`tests/test_chat_integration.py`
- 实现说明：`docs/P04_01_PROMPT_CONTEXT.md`
- 状态与导航：`README.md`、`docs/DEVELOPMENT_REQUIREMENTS.md`、`docs/IMPLEMENTATION_ROADMAP.md`、`docs/P02_04_DESKTOP_SESSIONS.md`、`docs/P02_05_ISOLATION_RECOVERY.md`、`docs/P03_01_TOOL_REGISTRY.md`、`docs/P03_02_SAFE_TOOLS.md`、`docs/P03_03_TOOL_EXECUTION.md`、`docs/P03_04_PERMISSION_FOUNDATION.md`、`docs/P03_05_TOOL_INTERFACE.md`、`docs/TARGET_ROLES.md`
- 开发记录：`workProcess.md`

### 验证结果

- 新增 6 项 P04-01 测试：稳定顺序、四类可信身份、系统规则和工具摘要、完整工具历史配对、消息/Schema 快照隔离、空工具，以及 System 注入、未完成工具轮次、非法身份和工具重名失败路径全部通过。
- Prompt、历史和普通/流式聊天定向共 26 项测试通过；普通入口和 SSE Echo Provider 均验证首条为 System、末条为当前 User，并收到 `calculator / current_time` 的真实 Schema。
- 全量 `unittest discover` 共 194 项自动化测试通过，本机单次运行耗时 11.063 秒；Python 编译和 `git diff --check` 通过。本次只修改 Python 后端、测试和文档，没有桌面源码变化，因此未重复执行 `npm run build`。
- 本次没有外部网络请求、真实 API Key 或真实 DeepSeek 调用。既有 P01 的真实普通/流式模型证据继续保留，但不能据此宣称 P04-01 新 Prompt 已完成真实模型工具选择联调。

### 开发难点与评分

整体难度：**7/10**。核心不是拼一个字符串，而是建立模型输入与持久化历史之间的清晰边界，让身份、规则、工具 Schema 和工具调用关联在普通/流式两条路径上保持一致，同时不越过 P04-02 的执行范围。

| 难点 | 难度 | 容易出现的问题 | 实现方式与证据 |
|---|---:|---|---|
| 身份与系统规则可信边界 | 7/10 | 从用户文本提取身份导致 Prompt 注入；换行破坏固定结构；历史 System 消息覆盖运行规则 | 身份由 SessionStore/Runtime 传入并校验控制字符；持久化 System 失败关闭；非法身份与注入测试验证 |
| 持久化历史与模型上下文分层 | 8/10 | 每轮把 System Prompt 写入数据库；裁剪/改写历史污染真实记录；未完成 ToolCall 被下一条 User 掩盖 | System 只构建内存快照；历史/当前深复制；模型请求前检查完整工具配对，数据库仍保存原始业务消息 |
| 普通与流式一致性 | 7/10 | 普通调用携带工具但 SSE 仍传空列表；不同链路使用不同 Prompt 顺序 | `begin_chat()` 统一生成 `ChatContext`，两条 Provider 入口直接消费同一 messages/tools；定向 26 项测试通过 |
| 阶段边界 | 7/10 | 工具 Schema 已发送后直接在聊天入口临时执行，绕过权限、持久化和循环限制；或把 ToolCall 当普通文本 | 本次只开放模型选择能力，ToolCall 明确报错；P04-02 再统一接 ToolManager 和消息回写 |
| 旧测试隐含假设 | 6/10 | Echo Provider 固定读取第一条消息，新增 System 后回显长 Prompt 并表现为 SSE 超时 | 改为读取末条当前 User；普通和流式测试同时断言 System/User 顺序及真实工具 Schema |

### 岗位要求关联与实践证据

- **小米/大模型应用方向的模型与 Prompt 接入（DYG-要求2～3、XM-职责7）**：建立供应商无关的 Prompt/Context 构建层，将身份、规则、工具描述和多轮历史统一传给 Provider，并验证普通/流式一致性；没有完成多模型路由、Prompt 效果评测或生产 A/B 指标。
- **腾讯要求4与 Tool Use 工程基础**：模型现在收到严格的函数 Schema 和工具使用协议，为后续 ToolCall 提供稳定输入；本阶段没有执行工具、Planning、Reflection 或真实模型工具联调。
- **字节质量 Agent 职责2的上下文构造基础**：保持完整工具请求/结果关联，拒绝半轮历史和 System 注入，并用快照隔离防止 Provider 污染仓储数据；没有质量业务知识注入、自动测试生成或评测平台。
- **Skills 方向的可扩展点**：Context Builder 已形成统一系统信息入口，后续 P07 可以按优先级注入 Skill 指令；当前没有实现 SKILL.md 发现、解析、触发或版本管理，不能表述为 Skills 已接入。
- **Verification Loop 实践**：将顺序、身份、Schema、工具配对、普通/流式一致性和失败路径固化为确定性测试；这是上下文契约验证，不等于模型自主修复或线上效果评测。

### 面试可讲事实与边界

- 可以表述：为自研 Agent Runtime 设计独立 Prompt/Context Builder，把可信身份、系统规则、完整历史、当前输入和工具 Schema 组装成统一内部消息，并供普通与流式 Provider 复用。
- 可以表述：区分数据库完整历史与单次模型上下文，System Prompt 不落库，消息和 Schema 使用快照，工具调用历史必须按 ID 完整配对后才允许发起下一轮模型请求。
- 可以表述：通过 6 项新增和 26 项定向测试验证 Prompt 注入拒绝、非法身份、工具重名、空工具和两条调用链一致性。
- 不可以表述：模型已经能执行工具、桌面已经展示工具卡片、P04-01 新 Prompt 已完成真实 DeepSeek 工具选择验收、已有 Token 裁剪/摘要、Skills 或 MCP 注入。这些属于 P04-02～P04-05、P05、P07 和 P08。

### 后续事项

- 下一项严格执行 P04-02：先使用 Fake Provider 完成非流式 `模型 → 工具 → 模型`，保存 Assistant 原始 ToolCall 与对应 Tool Result，并验证下一轮输入顺序。
- P04-03 再增加多调用、最大轮数、总超时和连续失败限制；P04-04/P04-05 再接流式工具事件、桌面工具卡片与持久化恢复。
- P05-04 才实现 Token 预算、完整轮次裁剪和摘要；P07～P09 再将 Skills、MCP、记忆和知识检索按可信来源注入上下文。

## 2026-10-29：P04-02 非流式 Agent Loop

### 需求与完成范围

按照 `docs/DEVELOPMENT_REQUIREMENTS.md` 和最新 `AGENTS.md` 完成 P04-02：先使用 `FakeProvider` 接通非流式 `模型 → 工具 → 模型`，保存模型原始 Assistant ToolCall，再保存相同调用 ID 的 Tool Result；只要模型继续请求单个工具就进入下一轮，直到得到最终回答。本次严格保留 P04-03 边界，不提前实现同一响应多个 ToolCall、最大轮数、总超时和连续失败限制。

### 实际开发内容

- 将 `yanagent/runtime/agent_loop.py` 从占位实现改为供应商无关的非流式循环。每轮直接使用 P04-01 组装的 `Message` 与工具 Schema 调用当前 Provider，不创建第二套模型消息格式。
- 模型返回 ToolCall 后先验证加入该消息后的完整对话，再保存原始 Assistant Message；随后通过 P03 的 `ToolManager.execute()` 完成参数校验、权限决策、超时和 handler 调用，把成功或失败结果转换为同 `tool_call_id`、同工具名的 Tool Message 保存并追加到下一轮模型输入。
- 未知工具、非法参数和权限拒绝不会被误当成 Provider 故障，而是作为 `is_error=True` 的 Tool Result 回交模型，使模型有机会解释或调整；Provider 自身失败仍结束整个 Run，且不会伪造最终 Assistant 回答。
- 一次用户请求只创建一个 Run；所有模型轮次 Usage 累计到该 Run，最终普通 HTTP 结果增加 `turns`，继续返回真实 `user_seq / bot_seq`。无数据库的离线入口保留相同内存循环语义。
- 当前同一模型响应若包含多个 ToolCall，会在保存 Assistant 或执行任何工具前抛出稳定的 `multiple_tool_calls_unsupported`，防止只保存/执行一部分。P04-03 将补顺序多调用和循环限制。
- 保留 Bridge 阶段边界：SQLite 仍保证并发消息序号唯一，但同一 Session 的两个模型 Run 尚未串行，业务消息可能交错；P04-02 只验收单 Run 工具链，P05-02 再完成同 Session 排队。
- 在 `yanagent/runtime/__init__.py` 使用延迟导出兼容 `AgentLoop` 与既有 `AgentRuntime`，避免 `chat → runtime.agent_loop → storage → runtime` 的循环导入；普通聊天入口改为调用 AgentLoop，流式入口保持原路径并继续明确拒绝 ToolCall。
- 增加 `[agent_loop.py][函数名]` 中文日志，记录循环轮次、工具调用、结果状态、持久化序号和最终累计信息；日志不输出 API Key 或原始敏感错误正文。
- 新增 `docs/P04_02_NON_STREAMING_LOOP.md`，同步 README、需求文档 v1.14、路线图、历史阶段状态和岗位映射；下一项更新为 P04-03。

### 修改文件

- 核心：`yanagent/runtime/agent_loop.py`、`yanagent/chat.py`、`yanagent/runtime/__init__.py`
- 错误与 HTTP：`yanagent/errors.py`、`app.py`
- 测试：`tests/test_agent_loop.py`、`tests/test_chat_integration.py`、`tests/test_scaffold.py`
- 文档：`README.md`、`docs/P04_02_NON_STREAMING_LOOP.md`、`docs/DEVELOPMENT_REQUIREMENTS.md`、`docs/IMPLEMENTATION_ROADMAP.md`、`docs/P04_01_PROMPT_CONTEXT.md`、`docs/TARGET_ROLES.md`、P02/P03 状态文档和本记录

### 验证证据

- 新增 5 项 `tests/test_agent_loop.py` 行为测试，并删除 1 项“AgentLoop 必须未实现”的旧占位测试。
- 两轮计算器 ToolCall、第三轮最终回答用例验证三次模型输入依次增长，数据库顺序为 `User → Assistant ToolCall → Tool → Assistant ToolCall → Tool → Assistant`，调用 ID、工具名、序号和累计 Usage 均保持一致。
- 未知工具、坏参数和 `deny` 权限均以失败 Tool Result 回交第二轮模型；同轮多调用在部分持久化/副作用前失败；工具执行完成后的模型认证失败保留完整 Assistant/Tool 对、Run 标记失败且不产生伪回答。
- AgentLoop、聊天集成和脚手架定向测试通过；全量 `unittest discover` 共 198 项通过，最终单次耗时 11.558 秒；`compileall`、运行时导入烟雾检查和 `git diff --check` 通过。该耗时只记录本机本次运行，不作为性能结论。
- 本次只修改 Python 后端、测试与文档，没有桌面源码变化，因此未重复执行 `npm run build`；没有网络请求、真实 API Key 或真实 DeepSeek 工具调用，不能把 Fake Provider 证据描述为真实模型联调。

### 难度评分

整体难度：**8/10**。核心困难不在 `while` 循环，而是保证模型协议、工具权限、副作用、数据库消息顺序、Run 终态和累计 Usage 在成功与失败路径上仍然属于同一次请求，并且不越过下一阶段的稳定性范围。

| 难点 | 难度 | 容易出现的问题 | 实现方式与证据 |
|---|---:|---|---|
| 消息关联与落库顺序 | 9/10 | 只保存 Tool Result；丢失模型原调用 ID；模型失败后生成假的最终回答 | 每轮先验证完整对话，再保存 Assistant ToolCall，执行并保存同 ID Tool；六消息顺序和工具后模型失败测试验证 |
| 权限与失败反馈 | 8/10 | 绕过 ToolManager 直接调用 handler；把未知工具/拒绝当网络异常结束，模型看不到错误 | AgentLoop 只走统一执行入口；三类失败均生成 `is_error=True` Tool Message 并进入下一轮模型输入 |
| Run 与累计 Usage | 7/10 | 每个模型轮次创建一个 Run；只记录最后一轮 Token；失败产生多个终态 | 一次用户请求复用一个 Run；字段逐轮累计且未知保持 `None`；成功/认证失败测试验证唯一终态 |
| 阶段边界与部分副作用 | 8/10 | P04-02 临时支持半个多调用；无限循环被错误宣称可长期运行 | 多调用在副作用前稳定拒绝，文档明确当前没有循环上限；多调用和限制留给 P04-03 |
| 模块依赖 | 7/10 | chat 导入 AgentLoop 后触发 runtime/storage/chat 循环导入，应用无法启动 | runtime 包对既有类型延迟导出；导入烟雾测试、定向及全量回归通过 |

### 岗位要求关联与实践证据

- **XM 职责1/6 与工具调用执行管控**：实现模型决策、统一工具执行、结构化结果回写和最终回答的闭环，权限/参数拒绝发生在 handler 副作用前；当前没有工作区文件/命令工具、OS Sandbox 或企业内部工具接入。
- **DYQ 职责2～3（多工具调用管控、可调试框架）**：复用 ToolManager 的 Schema/权限/异常边界，并将调用 ID、轮次和失败语义固化为确定性测试；“多工具”这里只指工具体系，P04-02 尚不支持同一响应并列多个 ToolCall。
- **DYG 职责1/4 与端到端 Agent 流程**：形成可运行的单 Agent 模型工具闭环，并参考 CowAgentByYan 的循环和消息完整性设计；没有复制其完整并行、steering、重试或恢复逻辑，也没有真实业务效果指标。
- **TX 职责1及要求2（工具执行引擎与 Tool Use）**：把 Provider、ToolManager、SessionStore 和 RunStore 串成一个可验证执行路径，覆盖成功、拒绝、协议错误和模型失败；尚未完成 Planning、Reflection 或 Benchmark。
- **Verification Loop 实践**：先列出孤立 Tool Result、部分多调用、权限旁路、Token 丢失和模型失败等风险，再用 Fake Provider 与真实 SQLite 逐项验证。这是工程验证回路，不等于 Agent 自动修复闭环。

### 面试可讲事实与边界

- 可以表述：实现供应商无关的非流式 Agent Loop，模型 ToolCall 先按原消息持久化，再经统一校验/权限执行，Tool Result 使用相同调用 ID 回交模型，直到获得最终回答。
- 可以表述：一次用户请求保持一个 Run，累计多轮模型 Usage；失败路径保留已真实发生的完整 Assistant/Tool 记录，不伪造回答。
- 可以表述：通过 5 项新增行为测试验证两轮工具链、六消息落库、结构化失败回馈、部分副作用防护和工具后模型失败。
- 不可以表述：已支持同轮多工具、完整循环限流、流式工具事件、桌面工具卡片/确认、崩溃后半轮自动恢复或真实 DeepSeek 工具闭环；这些属于 P04-03～P04-05 及后续稳定性工作。
- 不可以表述：同一 Session 并发模型请求已经串行化；当前只有数据库写入序号安全，Bridge 排队属于 P05-02。

### 后续事项

- 下一项严格执行 P04-03：按模型原顺序处理同一响应中的多个 ToolCall，并加入最大模型轮数、总超时、单工具超时复核和连续失败限制。
- P04-04 再将工具调用接入 SSE 事件，P04-05 处理桌面工具卡片、历史还原和崩溃后半轮解释/恢复。
- 在 P04 阶段验收前补真实 DeepSeek 工具调用；当前 P01 的真实普通/流式证据不能替代 P04 新闭环的真实验证。

## 2026-10-29：聊天全链路 yanDebug 调试日志

### 实际完成内容

- 在桌面 `/message` 请求入口、流任务登记与执行、会话历史读取、统一上下文组装、流式 Provider 调用、OpenAI-compatible SSE 请求、完整响应解析、Assistant 落库和 SSE 完成处增加中文流程日志。
- 所有新增日志统一包含 `yanDebug` 关键字和阶段编号，关键阶段携带 `request_id`；并发请求日志发生交错时，可以按请求标识还原单次聊天流程。
- 日志只记录流式标识、Session/Request 标识、消息与工具数量、模型名、输出字符数、结束原因和数据库序号，不记录用户消息正文、API Key、Authorization 或上游原始响应正文。
- 保留流式增量的正常处理，不逐个 Token 打印日志，避免长回答导致控制台刷屏和明显的额外 I/O。

### 涉及文件

- `app.py`
- `yanagent/runtime/streaming.py`
- `yanagent/chat.py`
- `yanagent/models/openai_compatible.py`
- `workProcess.md`

### 验证结果

- `compileall` 通过。
- Provider HTTP、流式 Runtime 和聊天集成共 27 项定向测试通过。
- 单独以 INFO 日志级别执行真实本地 HTTP/SSE 集成用例，输出包含 `yanDebug` 请求入口、流任务、Provider 调用、模型完成和 SSE 交付阶段；用例通过。
- 当前虚拟环境未安装 Ruff，因此没有执行 Ruff；以编译、测试和后续 `git diff --check` 检查本次修改。

### 难点与评分

整体难度：**4/10**。主要难点是让异步流式链路的日志能按 `request_id` 关联，同时避免为了调试打印消息正文、API Key 或每个文本增量。实现上使用固定阶段编号和安全计数字段，只在请求、上下文、模型请求/完成、持久化及 SSE 终态打印一次关键日志。

### 尚未完成事项

- 本次日志面向 PyCharm 中的 Python 后端全链路；桌面 TypeScript 渲染器未增加 `console` 日志。如需观察“点击发送”和“气泡收到首个 delta”的前端细节，应使用 Electron/Chromium JavaScript 调试器，不应把高频前端增量全部写入后端日志。

## 2026-11-02：专用 yan_debug 日志与临时独占输出

### 实际完成内容

- 新增 `yanagent/debug_log.py`，提供统一的 `yan_debug(source, function, message, **values)` 工具函数，自动使用 `pformat` 将消息、工具 Schema 和模型回复格式化为多行调试内容。
- 新增 `YANAGENT_DEBUG_ONLY=1` 临时开关；启用后根日志处理器屏蔽普通日志，专用 Logger 直接输出 `yan_debug` 内容，避免 `/poll`、健康检查和调度查询淹没模型调用链。
- 将 OpenAI-compatible 普通/流式请求与完整回复，以及非流式 Agent Loop 的手工调试日志迁移到统一函数；没有把 API Key、Authorization 或密码传给该函数。
- 本地 PyCharm 的 `YanAgent Backend Debug` 运行配置已加入独占日志环境变量；正式运行未设置该变量时仍保留原有日志行为。

### 涉及文件

- `yanagent/debug_log.py`
- `yanagent/models/openai_compatible.py`
- `yanagent/runtime/agent_loop.py`
- `yanagent/runtime/streaming.py`
- `app.py`
- `tests/test_debug_log.py`
- `.idea/workspace.xml`（仅本地调试配置）

### 验证结果

- `compileall` 通过。
- 独立冒烟验证确认普通 Logger 内容被隐藏，`yan_debug` 内容正常输出。
- 新增专用同步测试验证独占过滤与多行对象格式，避免依赖网络和异步运行环境。
- Provider 组合测试的前 10 项同步编解码测试通过；进入首个异步测试时，当前受限 Windows 环境在创建 `asyncio` Proactor 内部 socket pair 时阻塞，堆栈停在标准库 `socket._fallback_socketpair`，因此未将该环境问题记为业务测试通过。

### 难点与评分

整体难度：**3/10**。主要难点是不能简单把根日志级别调高，否则专用 INFO 日志也会一起消失。实现上给根处理器安装临时拒绝过滤器，同时让专用 Logger 使用独立 stdout Handler 且不向根 Logger 传播，从而只保留明确通过 `yan_debug` 发出的内容；关闭开关后恢复普通传播模式。

### 尚未完成事项

- 当前独占模式仅用于本地流程观察，不应长期替代正式错误日志；调试结束后从运行配置移除 `YANAGENT_DEBUG_ONLY` 或将其设为 `0`。
- 流式增量仍未逐片打印，当前只打印请求上下文和最终组装回复，以免每个 Token 刷屏；如需观察单个 SSE 原始片段，可在 `strict_json_loads(raw)` 后临时调用同一工具函数。

## 2026-11-02：外部后端断点长暂停适配

### 实际完成内容

- 调整 Electron 的外部后端调试模式：检测到 `YANAGENT_EXTERNAL_BACKEND_PORT` 后立即将后端状态标记为 ready，不再进入 30 秒 `/api/health` 启动等待。
- 外部模式不启动周期健康监控和自动恢复，避免 PyCharm 长时间暂停线程时被桌面端误判为后端失联并触发初始化失败。
- 普通开发启动和正式安装模式未修改，仍保留启动健康检查、30 秒超时、运行期健康监控及有界自动恢复。

### 涉及文件

- `desktop/src/main/python-manager.ts`
- `workProcess.md`

### 验证结果

- `npm run build:main` TypeScript 编译通过。
- 通过代码路径复核确认外部模式不会调用 `waitForReady()` 和 `startHealthMonitor()`；普通模式仍在 Python 进程启动后调用原有 `waitForReady()`。

### 难点与评分

整体难度：**2/10**。关键是只放宽显式外部调试模式，不能全局删除健康保护。实现采用构造时已确定的 `externalPort` 分支提前返回，使 IDE 调试与正式运行的生命周期策略保持隔离。

### 尚未完成事项

- 外部模式现在信任 IDE 进程，即使 Python 尚未监听端口，Electron 也会先展示主界面；应先启动 `YanAgent Backend Debug`，再执行 `npm run dev:external`。
- 断点暂停期间正在进行的单个 HTTP/SSE 请求仍可能在客户端或上游模型侧超时；本次修改只取消桌面壳对外部后端的启动超时与健康恢复。

## 2026-11-03：P04-03 多调用与限制

### 需求与完成范围

按照 `docs/DEVELOPMENT_REQUIREMENTS.md` 和最新 `AGENTS.md` 完成 P04-03：普通非流式 Agent Loop 支持同一模型响应中的多个 ToolCall，严格按模型给出的顺序执行；加入最大模型轮数、整次循环总超时、既有单工具超时接入和连续工具失败熔断，并为达到限制的 Run 提供稳定、唯一的失败终态。本次不提前实现 P04-04 流式工具循环、P04-05 桌面工具卡片或 P05 确认 UI/Bridge 调度。

### 实际开发内容

- 将 `AgentLoop` 从“每轮只允许一个 ToolCall”扩展为同轮多调用顺序执行。模型的 Assistant Message 一次保存整组调用，随后每个 Tool Result 按调用列表顺序落库并写回上下文，结果继续引用原 `tool_call_id`。
- 默认最大模型轮数为 20。最后允许轮次可以直接返回最终文本；如果该轮仍请求工具，则在保存该轮 Assistant 或执行副作用前抛出 `agent_loop_max_turns`，避免产生模型已无下一轮可消费的工具结果。
- 默认整次非流式循环总超时为 600 秒。每次模型等待和工具等待都只能使用剩余预算；工具阶段耗尽总预算时取消当前等待，并为当前及同组剩余调用写入 `is_error=True` 的超时 Tool Result，再以 `agent_loop_timeout` 结束 Run，防止为了限时制造悬空调用。
- 保留 P03 `ToolManager` 默认 30 秒单工具超时。单工具超时继续取消 handler 并生成结构化失败结果，而不是直接伪装成模型超时；该失败会计入连续失败保护。
- 默认连续失败上限为 3。任一成功工具结果会把计数清零；达到上限后同组剩余工具不再真实执行，但会补齐明确的失败结果，随后抛出 `agent_loop_consecutive_tool_failures`。这既阻止无限副作用，也保持整组调用 ID 可验证。
- 空白文本且没有 ToolCall 的回复现在以既有 `empty_model_response` 结束，不能再保存为空的最终 Assistant。
- 新增三个循环限制错误类并沿用 `AgentError`/`YanAgentApplication.chat` 的现有终态路径；限制错误将当前 Run 原子转为一次 `failed`，外部取消仍单独保持 `cancelled`。
- 构造参数允许测试和后续配置入口覆盖默认限制，同时严格拒绝布尔值、非有限超时、零值和过大值。关键模型轮次、工具序号、剩余调用熔断、连续失败数和限制终态均增加 `[agent_loop.py][函数名]` 中文日志，不输出消息正文或密钥。
- 用户此前已把 `AppConfig.request_timeout` 默认值改为 600 秒；本次全量回归发现 `config.example.json` 与 P01 配置文档仍写 60，现保留用户设置并只把示例和说明同步到 600，恢复配置一致性测试。
- 新增 `docs/P04_03_MULTI_CALL_LIMITS.md`，同步 README、需求文档 v1.15、路线图、P02～P04 历史状态和岗位映射；下一项更新为 P04-04。

### 修改文件

- 核心循环与错误：`yanagent/runtime/agent_loop.py`、`yanagent/errors.py`
- 测试：`tests/test_agent_loop.py`、`tests/test_errors.py`
- P04-03 文档：`docs/P04_03_MULTI_CALL_LIMITS.md`、`README.md`、`docs/DEVELOPMENT_REQUIREMENTS.md`、`docs/IMPLEMENTATION_ROADMAP.md`、`docs/TARGET_ROLES.md`、P02/P03/P04 历史状态文档
- 既有配置一致性：`config.example.json`、`docs/P01_02_CONFIG_ERRORS.md`

### 验证证据

- `tests/test_agent_loop.py` 从 5 项扩展到 12 项，覆盖同轮两个工具顺序执行、跨轮工具循环、最大轮数、连续失败、同组剩余调用熔断、慢模型总超时、多工具组中途总超时、单工具超时取消、空回复、权限/参数失败和模型异常。
- 同轮成功用例验证第二次模型输入尾部为 `Assistant → Tool → Tool`，调用 ID 和结果分别保持 `multi-1 / 2`、`multi-2 / 4`；SQLite 历史为 `User → Assistant → Tool → Tool → Assistant`。
- 连续失败同组用例验证前三个未知工具达到阈值后，第四个计算器没有真实执行，但数据库仍保存第四个相同调用 ID 的明确失败 Tool Message，完整历史继续通过工具配对校验。
- 总超时工具组用例验证慢工具被剩余预算取消，后续工具没有产生副作用，并保存 `Assistant → Tool(timeout-1) → Tool(timeout-2)` 的闭合调用组。
- Agent Loop 与错误定向测试通过；最终全量 `unittest discover -s tests` 共 **206 项通过**，耗时 19.810 秒。该耗时只记录本机本次执行，不作为性能结论。
- `compileall -q app.py yanagent tests` 和 `git diff --check` 通过。Windows 沙箱内创建 `asyncio` 内部 socket pair 会阻塞，因此异步测试按批准在沙箱外运行；没有网络请求或真实 API Key。
- 本次 P04-03 没有修改桌面业务实现，未重复执行桌面生产构建；用户工作区中既有的外部调试模式和临时 `stream: false` 修改均保留，没有覆盖或提交。

### 难度评分

整体难度：**8.5/10**。难点不是把单个 `call` 改成 `for`，而是限制可能在一组工具执行到一半时触发；如果直接抛错，会留下带多个 ToolCall 的 Assistant，却只有部分 Tool Result，后续历史将无法再通过统一契约。实现必须同时约束副作用、补齐消息配对、维持调用顺序，并保证 Run 只有一个明确终态。

| 难点 | 难度 | 容易出现的问题 | 实现方式与证据 |
|---|---:|---|---|
| 同轮多调用顺序与配对 | 8/10 | 只执行第一个；并发打乱顺序；把每个调用拆成伪 Assistant；结果 ID 错配 | 一条 Assistant 保存完整调用组，按列表索引顺序执行/落库；成功用例断言下一轮输入与 SQLite 顺序 |
| 限制触发后的历史完整性 | 10/10 | 总超时或连续失败发生在组中间，留下待完成 ToolCall，使 Session 后续不可用 | 达到限制后停止剩余真实副作用，但为当前/剩余 ID 构造受控失败 Tool Result；两个同组熔断测试验证完整配对 |
| 总超时与单工具超时分层 | 9/10 | 外层一次 `wait_for` 粗暴取消整个循环；把工具超时误报为模型超时；取消后继续执行下一工具 | 剩余总预算分别包围模型/工具等待，ToolManager 保留独立 30 秒边界；慢模型、慢工具和同组总超时分别验证 |
| 最大轮数副作用边界 | 8/10 | 最后一轮仍执行工具，却没有下一模型轮次消费结果；或最后一轮正常答案被错误拒绝 | 先接受本轮模型响应；无工具时正常完成，有工具且轮数达到上限时在持久化/执行前失败 |
| 终态和错误分类 | 7/10 | 达限后 Run 仍为 running、重复写终态或错误码混为 `unexpected_error` | 三个稳定 `AgentError` 子类复用现有 chat 失败路径；连续失败端到端用例断言 Run 的状态和错误码 |

### 岗位要求关联与实践证据

- **XM 职责1/3/6 与大模型 Agent 执行框架**：实现模型决策到多工具顺序执行、结果回写和有界终止，权限与超时仍在统一 ToolManager 边界内；没有实现企业内部文件/命令工具、OS Sandbox 或线上监控平台。
- **DYQ 职责2～3（多工具调用管控、可调试框架）**：同轮多个 ToolCall 具有确定顺序、调用 ID、中文阶段日志和限制错误码，并使用 Fake Provider/SQLite 固化成功及失败轨迹；没有质量业务专用工具、自动测试生成或线上效果指标。
- **DYG 要求2～4（模型 API、上下文、多步 Agent 流程）**：基于 OpenAI-compatible Tool Calling 契约维护多轮上下文，对轮数、时间和失败次数建立安全停止条件；本阶段没有多模型路由、Prompt 评测或真实 DeepSeek 多工具稳定性数据。
- **TX 职责1～3及要求2（工具执行引擎、任务编排、Tool Use）**：形成顺序多工具的最小编排与熔断机制，明确模型请求、本地副作用和结果回传的边界；尚未实现并行 DAG、Planning/Reflection、长任务恢复或 Benchmark。
- **Verification Loop 实践**：先通过全量测试发现配置默认值漂移，再通过同组总超时测试反推“不能使用粗粒度外层超时”的消息完整性问题，修正后重新完成 206 项回归。这是工程验证闭环，不等于模型自主验证或线上评测。

### 面试可讲事实与边界

- 可以表述：实现非流式多工具 Agent Loop，同一模型响应中的调用按原顺序执行，Assistant 调用组和每个 Tool Result 通过调用 ID 完整持久化。
- 可以表述：为 Agent Run 建立最大轮数、总超时、单工具超时和连续失败熔断；限制在多工具组中间触发时停止后续副作用并补齐受控失败结果，避免损坏会话历史。
- 可以表述：通过 12 项循环行为测试和 206 项全量回归验证成功、多调用、权限/参数失败、空响应、模型异常和三类限制路径。
- 不可以表述：P04-03 已完成真实 DeepSeek 多工具可靠性验收、流式工具事件、桌面工具卡片/确认、并行工具、Bridge 排队、重试或崩溃恢复；这些仍属于 P04-04～P05。
- 不可以表述：现有权限上下文等价于操作系统沙箱，或 19.810 秒测试耗时代表任何性能提升。

### 后续事项

- 下一项严格执行 P04-04：将模型增量、完整 ToolCall、工具开始/结束和最终累计结果接入流式事件协议，同时复用 P04-03 的顺序、超时和失败限制语义。
- P04-05 再完成桌面工具卡片、历史还原和持久化联调；P05-03 接入确认 UI，当前 `ask` 且无确认界面仍默认拒绝。
- 在 P04 阶段验收前补一次真实 DeepSeek 工具闭环人工验证；真实模型是否在同一响应返回多个工具具有不确定性，不能用单次结果替代 Fake Provider 的确定性测试。

## 2026-11-04：P04-04 流式循环

### 需求与完成范围

按照 `docs/DEVELOPMENT_REQUIREMENTS.md` 和最新 `AGENTS.md` 完成 P04-04：流式聊天接入模型增量、完整 ToolCall、本地工具执行、工具开始/结束事件和多轮累计 Usage；工具参数只有在 Provider 完整解析后才允许执行。流式与非流式必须复用 P04-03 的消息配对、同轮顺序、最大轮数、总超时、单工具超时和连续失败限制。本次不提前勾选 P04-05 桌面工具卡片/历史还原，也不实现 P05 确认 UI、Bridge 排队或崩溃恢复。

### 实际开发内容

- 将 `AgentLoop` 从“仅由 `complete()` 驱动的非流式循环”抽成统一模型工具循环。默认 `model_turn` 仍调用 `ModelProvider.complete()`，所以普通聊天保持原行为；流式 Runtime 注入消费 `ModelProvider.stream()` 的轮次函数，不复制第二套工具调度和限制逻辑。
- 为统一循环加入工具开始与结束观察器。Assistant ToolCall 通过对话校验并落库后才触发开始观察器；Tool Result 落库并加入下一轮模型上下文后才触发结束观察器。观察器只负责事件投影，不改变工具执行结果。
- `AgentRuntime._run_stream()` 现在可以执行多轮流式工具闭环。每轮 `text_delta` 立即转成桌面 `delta`；`tool_call_delta` 只等待 Provider 拼接；唯一 `completed` 产生完整 `ModelReply` 后才交给 AgentLoop。
- 新增 `message_end / tool_start / tool_end` 后端事件。含工具调用的模型轮次先用 `message_end` 分隔文本与工具阶段；`tool_start` 携带完整参数对象，`tool_end` 携带成功/失败状态、结果和执行耗时。普通无工具回答继续保持原有 `delta → done`，避免破坏既有 HTTP/桌面契约。
- 最终 `done` 携带最终答案、结束原因、累计 Usage、总模型轮数、用户消息序号和最终 Assistant 序号。累计值来自统一 AgentLoop，不再只返回最后一轮用量。
- 流式 Runtime 不再调用旧的 `finish_chat()` 保存最终回答，因为统一 AgentLoop 已负责保存中间 Assistant/Tool 和最终 Assistant；这样避免最终消息重复落库。
- 将工具权限上下文构造收口到 `YanAgentApplication.tool_permission_context()`，普通与流式路径使用相同可信用户、Agent、Session 和 Run 身份，不各自复制权限参数。
- 工具参数未完成便结束的流不会执行 handler、不会发送 `tool_start`，而是以既有 `empty_model_response` 结束。未知工具则发送失败 `tool_end`，把相同调用 ID 的错误 Tool Result 回写模型，允许下一轮解释失败并正常收尾。
- 新增 `docs/P04_04_STREAMING_LOOP.md`，同步 README、开发需求、路线图、P02～P04 历史说明和岗位映射；下一项更新为 P04-05。

### 修改文件

- 统一循环与流式 Runtime：`yanagent/runtime/agent_loop.py`、`yanagent/runtime/streaming.py`
- 事件与权限上下文：`yanagent/events.py`、`yanagent/chat.py`
- 自动化测试：`tests/test_streaming_runtime.py`
- 文档：`docs/P04_04_STREAMING_LOOP.md`、`README.md`、`docs/DEVELOPMENT_REQUIREMENTS.md`、`docs/IMPLEMENTATION_ROADMAP.md`、`docs/TARGET_ROLES.md`、P02/P03/P04 历史状态文档、`workProcess.md`

### 验证证据

- `tests/test_streaming_runtime.py` 从 5 项扩展到 8 项。核心用例用 Fake Provider 连续两轮返回计算器调用、第三轮返回最终文本，断言 SSE 顺序为 `message_end → tool_start → tool_end → message_end → tool_start → tool_end → delta → delta → done`。
- 同一用例验证两次 `tool_start.arguments` 分别为完整的 `1+2` 和 `3*4`，两个 `tool_end` 结果为 `3` 和 `12`；第三次模型输入包含前两轮 Assistant ToolCall 与对应 Tool Result。
- SQLite 历史断言为 `User → Assistant → Tool → Assistant → Tool → Assistant`，没有重复最终 Assistant；Run 进入一次 completed，累计 `total_tokens` 为三轮预设的 73。
- 不完整参数用例只提供 `tool_call_delta` 而不提供 `completed`，断言流只产生 error，既没有 `tool_start` 也没有工具执行机会。
- 未知工具用例断言 `tool_end.status=error`，失败 Tool Result 带原调用 ID 进入第二轮模型输入，随后仍产生 done 最终答案。
- 流式、HTTP、历史和 AgentLoop 组合回归 40 项通过；最终 `python -X utf8 -m unittest discover -s tests -v` 共 **209 项通过**，耗时 16.671 秒。该时间只记录本机单次执行，不作为性能提升结论。
- `python -X utf8 -m compileall -q yanagent tests` 和 `git diff --check` 通过。Windows 受限沙箱无法创建 asyncio 内部 socketpair，异步测试按批准在沙箱外运行；全部新增测试使用 Fake Provider 与本地安全工具，没有网络请求或真实 API Key。
- 本次没有修改桌面业务代码，也没有覆盖用户当前保留的 `desktop/src/main/python-manager.ts`、`desktop/src/renderer/src/store/chatStore.ts` 和 `yanagent/config/settings.py` 调试改动；未重复执行桌面生产构建。

### 难度评分

整体难度：**8.5/10**。核心难点是流式响应不是“一次返回一个 ToolCall”，而是先收到若干不完整 JSON 片段；同时已有 P04-03 已经定义了严格的多工具顺序、限制和持久化规则。如果在 Runtime 重新写一套循环，最容易出现流式与非流式限制不一致、参数未完成就执行、工具卡片永远 running、最终消息重复保存或 Usage 只统计最后一轮。

| 难点 | 难度 | 容易出现的问题 | 实现方式与证据 |
|---|---:|---|---|
| 增量参数与副作用边界 | 9/10 | 收到半段 JSON 就执行；参数解析失败后留下 running 工具卡片 | `tool_call_delta` 只观察，Provider 生成完整 `completed/ToolCall` 后才交给 AgentLoop；不完整流测试断言无 `tool_start` |
| 两种调用方式复用一个循环 | 9/10 | 流式路径复制 `while True`，以后最大轮数、超时和失败规则发生漂移 | AgentLoop 注入 `model_turn`，默认 complete、流式注入 stream 消费器；40 项组合回归同时覆盖两条路径 |
| 事件与落库时序 | 9/10 | UI 先显示工具但 Assistant 未保存；tool_end 先于结果回写；断线后历史无法解释 | Tool start/end 观察器分别位于 Assistant 保存后和 Tool Result 保存后；SQLite 顺序与 SSE 顺序同时断言 |
| 最终答案和累计 Usage | 8/10 | done 只带最后一轮 Usage；Runtime 再保存一次最终 Assistant | done 直接使用 `AgentLoopResult` 的累计 Usage、turns 和 assistant_sequence；历史断言只有一个最终 Assistant |
| 兼容既有纯文本流 | 7/10 | 所有回答都新增 message_end，导致既有 HTTP 合约失败 | 回归首先发现差异，随后把 message_end 收紧为仅工具轮次发送；原 HTTP SSE 用例与全量 209 项重新通过 |

### 岗位要求关联与实践证据

- **XM 职责1/3/6（Agent 框架、Tooling、稳定性）**：完成模型增量、工具生命周期事件、本地执行和结果回写的流式闭环，并复用统一超时/失败限制；没有实现企业内部 MCP、云端 Runtime、OS Sandbox 或线上监控。
- **DYQ 职责2～3（多工具调用管控、易扩展易调试框架）**：统一流式/非流式模型轮次接口，事件包含工具名、调用 ID、完整参数、状态和耗时，中文日志能定位文件与函数；没有质量业务工具、线上调度或效果指标。
- **DYG 职责1/4、要求2～4（Agent 架构、Prompt/上下文、模型 API）**：在 OpenAI-compatible 增量协议上保持多轮上下文和原生 Tool Calling 结构，确保每轮模型输入可回放；本次使用 Fake Provider 自动化验证，未声称真实 DeepSeek 工具可靠性。
- **TX 职责1～3及要求2（Tool Use、执行引擎、任务编排）**：形成 `模型流 → 完整调用 → 本地工具 → 结果回写 → 下一模型流` 的最小事件化编排，失败工具可作为结构化结果进入下一轮；尚未实现 Planning/Reflection、并行 DAG、长任务恢复或 Benchmark。
- **Python / TypeScript 工程能力**：本次自主修改 Python 异步 Runtime、统一循环、线程安全 SSE 队列的事件类型及 SQLite 集成测试；桌面 TypeScript 已具备消费这些事件的旧代码，但本次没有把“已有处理分支”冒充 P04-05 桌面联调成果。

### 面试可讲事实与边界

- 可以表述：实现了流式多工具 Agent Loop，模型文本增量实时输出，工具参数片段完整组装后才允许本地执行，工具开始/结束事件和最终累计 Usage 通过同一 SSE Run 交付。
- 可以表述：流式与非流式复用一个 AgentLoop，通过可注入模型轮次隔离 `complete()` 与 `stream()` 的读取差异，统一沿用轮数、超时、失败熔断和消息配对规则。
- 可以表述：通过 Fake Provider 构造两轮工具、第三轮答案，验证事件、三次模型输入、SQLite `A/T` 历史和 Run Usage；全量 209 项回归通过。
- 不可以表述：已完成真实 DeepSeek 工具闭环、桌面工具卡片人工验收、确认 UI、Bridge 并发排队、工具执行中完整取消、崩溃恢复或线上性能优化。
- 不可以表述：权限上下文等价于 OS Sandbox，或本次测试耗时证明性能提升。

### 尚未完成事项

- 下一项 P04-05：让桌面在真实流式模式展示工具卡片，完成历史过程还原，验证退出/重启及半轮工具记录的可解释行为。
- P04 阶段最终验收前，使用真实 DeepSeek 人工执行一次“查询当前时间并说明结果”的工具闭环，并如实记录模型、事件和失败情况。
- P05-03 再接入确认 UI 与工具执行中的完整取消传播；当前需要确认的工具在无确认界面时仍默认拒绝。
- P05 后续处理同 Session 排队、上下文预算、连接断开、重试副作用和崩溃恢复。

## 2026-11-04：P04-05 桌面与持久化联调及 P04 阶段验收

### 需求与完成范围

按照 `docs/DEVELOPMENT_REQUIREMENTS.md` 和最新 `AGENTS.md` 完成 P04-05：桌面在主聊天链路中使用流式请求并消费工具生命周期事件；关闭再打开会话后，可以从 SQLite 原始 `Assistant ToolCall / Tool Result / 最终 Assistant` 还原同一轮的文本和工具卡片；进程退出、取消、报错或断流后，不留下无法解释且永久转圈的半条工具记录。P04 最后同时补真实 DeepSeek `current_time` 工具闭环证据。本次不提前实现 P05 的正式 AgentBridge、同 Session 排队、确认 UI、Token 预算、重试/去重或可继续执行的崩溃恢复。

### 实际开发内容

- 桌面消息发送恢复 `stream: true`，因此 P04-04 的 `message_end / tool_start / tool_progress / tool_end / done` 事件真正进入主聊天界面。`tool_start` 创建 running 卡片，`tool_end` 写入成功/失败、结果与耗时，最终回答仍显示在同一 Assistant 轮次。
- 在桌面 `attachStream()` 中增加统一的 running 卡片收口函数。`cancelled`、`error`、`done` 或未到终态的 SSE 断流发生时，本轮仍 running 的工具会变成带明确原因的 error；断流后继续使用历史重载覆盖临时状态，避免界面永久转圈。
- `DesktopSessionService` 同时注入同一用户和 Agent 作用域的 `SessionStore` 与 `RunStore`。构造时检查两个仓储的可信归属一致，防止历史聚合时跨用户或跨 Agent 关联 Run。
- 历史接口先读取完整原始历史，再按 User 切分轮次。包含工具的轮次聚合为一个 Assistant 过程气泡：中间模型文本成为 content step；每个 ToolCall 生成带调用 ID、工具名和参数的 tool step；对应 Tool Message 填入结果、错误状态与耗时；最后 Assistant 同时成为最终正文和末尾 content step。
- 历史分页改为在聚合后的桌面消息上执行。一个含多个模型轮次和工具结果的用户任务不再被原始消息页边界拆开；普通无工具消息的顺序、`_seq`、最新页方向和 `until_seq` 用户消息定位保持兼容。
- `RunStore` 增加按 Session 批量读取 Run 的归属查询，避免历史适配层为每个轮次执行一次查询。目标 Session 不属于当前作用域时继续返回 `session_not_found`，不会泄露其他用户是否存在相同会话标识。
- 历史适配层结合 Run 状态解释未完成过程：活动 Run 仍显示 running；failed/interrupted Run 把没有结果的工具卡收口为 error，并说明没有留下可验证完成结果；cancelled Run 使用既有取消标记并说明取消；已有最终 Assistant 时保留有效最终文本。
- AgentLoop 在 Tool Result 落库前计算执行耗时，并写入 Tool Message 元数据。实时 `tool_end` 和重启后的历史卡片因此使用同一个持久化耗时来源，不再只有当次 SSE 能看到耗时。
- 新增 `scripts.verify_p04_real_tool.py`。脚本加载本机忽略配置但不打印 API Key，使用统一 PromptContextBuilder、真实 OpenAI-compatible Provider、AgentLoop 和本地 ToolManager；为低风险验收显式使用 `allow`，不修改用户保存的 `ask` 设置。
- 新增 `docs/P04_05_DESKTOP_PERSISTENCE.md`，同步 README、开发需求 v1.17、实施路线、P02～P04 历史状态和岗位映射；P04 标记已完成，下一项更新为 P05-01。

### 修改文件

- 桌面实时过程：`desktop/src/renderer/src/store/chatStore.ts`
- 历史投影与 Run 关联：`yanagent/sessions/desktop.py`、`yanagent/sessions/runs.py`、`app.py`
- 工具耗时持久化：`yanagent/runtime/agent_loop.py`
- 自动化测试：`tests/test_desktop_sessions.py`、`tests/test_run_store.py`、`tests/test_streaming_runtime.py`
- 真实模型验收：`scripts/verify_p04_real_tool.py`
- 文档：`docs/P04_05_DESKTOP_PERSISTENCE.md`、`README.md`、`docs/DEVELOPMENT_REQUIREMENTS.md`、`docs/IMPLEMENTATION_ROADMAP.md`、`docs/TARGET_ROLES.md`、P02/P03/P04 历史状态文档和本记录

用户此前保留的 `desktop/src/main/python-manager.ts` 外部后端调试模式和 `yanagent/config/settings.py` 600 秒默认请求超时没有被本任务修改或回退。`chatStore.ts` 中临时的 `stream: false` 与 P04-05 目标直接冲突，因此本任务只把该发送开关恢复为仓库基线的 `stream: true`，并在同文件增加工具卡终态收口。

### 验证证据

- `tests/test_desktop_sessions.py` 新增 2 项行为测试。一项保存 `User → A(call1) → T(result1) → A(call2) → T(result2) → A(final)`，HTTP 历史只返回 User 和一个 Assistant 过程气泡，并断言两个调用 ID、参数、结果、success、0.125/0.25 秒耗时、Usage、最终正文和末尾 content step；另一项保存退出恢复后的 Assistant 半条 ToolCall，断言返回 `run_state=interrupted`、tool status=error 且结果包含“中断”。
- `tests/test_run_store.py` 扩展完整归属测试，断言 `list_for_session()` 只返回当前作用域 Run，其他用户即使猜中 Session ID 也得到 `session_not_found`。
- `tests/test_streaming_runtime.py` 扩展两轮工具闭环用例，断言实际 AgentLoop 落库的每个 Tool Message 都具有非负浮点 `execution_time`。
- 桌面历史、RunStore 和流式 Runtime 定向 **19 项测试通过**，耗时 5.143 秒。
- 全量 `python -u -X utf8 -m unittest discover -s tests -v` 共 **211 项通过**，耗时 20.847 秒。Windows 受限沙箱内线程服务关闭会卡住，因此按批准在沙箱外执行；自动化测试使用回环 HTTP、Fake Provider 与本地安全工具。
- `desktop/npm run build` 通过：renderer 共转换 2152 个模块，Vite 构建通过，main 进程 TypeScript 编译通过。既有字体运行时解析、Browserslist 数据较旧、主 bundle 体积和动态/静态混合导入警告仍存在，但没有构建错误。
- `python -X utf8 -m compileall -q app.py yanagent tests scripts` 与 `git diff --check` 通过。
- 真实模型验收使用本机 OpenAI-compatible `deepseek-flash`：第 1 轮标准返回 `current_time` ToolCall；YanAgent 本地成功执行并产生日期、时间、星期、UTC+08:00；第 2 轮模型读取真实 Tool Result 后生成中文最终回答。共 2 个模型轮次、1 次成功工具调用、1.854 秒、累计 1886 tokens。凭据未进入源码、文档或脚本输出。

### 难度评分

整体难度：**8/10**。核心难点不在画一张工具卡，而在于实时 SSE、内部模型历史和桌面历史是三种不同表示：实时事件可以逐步更新，模型历史必须严格保留 Assistant/Tool 调用配对，桌面历史又需要把多条内部消息合并成用户能理解的一次执行。如果直接改变模型历史格式，会破坏下一轮 Tool Calling；如果前端直接渲染每条内部消息，会出现空 Assistant、孤立 Tool Result 和分页拆轮；如果只处理正常 `tool_end`，崩溃或断流后卡片会永久 running。

| 难点 | 难度 | 容易出现的问题 | 实现方式与证据 |
|---|---:|---|---|
| 内部历史与桌面投影分离 | 9/10 | 为了 UI 聚合而改写 SQLite 消息，导致模型下一轮看不到标准 A/T 配对 | 原始 Session 历史不变，只在 DesktopSessionService 投影为 steps；真实 AgentLoop 与历史 HTTP 分别测试 |
| 工具轮次分页 | 8/10 | 一个多工具 Run 被按原始消息页拆开，前一页只有调用、后一页只有结果 | 先按 User 分轮并聚合，再对桌面消息分页；普通历史与 `until_seq` 回归保持通过 |
| 中断半记录解释 | 9/10 | 崩溃后未知工具是否完成，UI 永久 running 或错误地显示成功 | 联合 Run 终态与已保存 Tool Result；无结果的中断调用明确 error，不自动重做、不声称完成 |
| 实时卡片终态竞态 | 8/10 | 取消、error、done 或断流顺序变化留下转圈卡片，或重复覆盖正常 tool_end | 统一只收口仍为 running 的卡片，正常 success/error 不受影响；断流继续历史重载 |
| 耗时一致性 | 7/10 | SSE 能看到 execution_time，重启历史却丢失 | 在 Tool Message 落库前写元数据，同一值再交给 tool_end 观察器；流式持久化测试断言 |
| 真实模型阶段验收 | 7/10 | 只证明 Fake Provider，或为了验收改写用户长期权限配置 | 独立脚本显式授权低风险时间工具，配置只读、密钥不输出；真实两轮 Tool Calling 成功 |

### 岗位要求关联与实践证据

- **XM 职责1/3/6～7（Agent 框架、Tooling、稳定性和质量）**：将模型工具循环投影到实时桌面和持久化历史，建立调用 ID、结果、状态、耗时和 Run 终态的可追踪闭环；211 项回归和真实模型脚本是可复现证据。没有企业内部工具平台、线上指标或 OS Sandbox。
- **DYQ 职责2～3（多工具调用管控、易扩展易调试框架）**：多轮工具历史按顺序还原，异常退出记录具有明确状态，Run 批量查询保留作用域隔离；接口、中文日志和测试能定位从模型调用到 UI 卡片的转换。没有质量业务专用工具、线上自动测试生成或效果看板。
- **DYG 职责1/4、要求2～4（Agent 架构、多步流程、模型 API 与上下文）**：真实 DeepSeek 使用原生 Tool Calling 选择 `current_time`，本地执行后把 Tool Result 作为第二轮上下文，最终生成事实回答；这证明一次真实闭环，不等于多模型可靠性、SFT/RL 或 Prompt 效果评测。
- **TX 职责1～3及要求2（Tool Use、执行引擎、任务编排）**：实现 `模型 → 本地工具 → 模型 → 桌面/历史` 的完整单 Agent 轨迹，并对失败、中断和顺序建立确定语义；尚未实现 Planning/Reflection、并行 DAG、长任务恢复或 Benchmark。
- **Python / TypeScript 工程能力**：同一任务修改 Python 异步 AgentLoop、SQLite 适配与 HTTP 测试，以及 TypeScript/Zustand SSE 状态收口；通过 Python 全量测试和 Electron renderer/main 生产构建验证跨栈契约。

### 面试可讲事实与边界

- 可以表述：实现桌面流式工具卡片及持久化历史投影，将标准 `Assistant ToolCall / Tool Result` 内部轨迹聚合成带参数、结果、状态和耗时的可读步骤，同时保持模型上下文原始结构不变。
- 可以表述：设计中断半记录语义；重启后结合 Run 终态把没有完成结果的工具请求标为可解释错误，不自动重放可能已有副作用的工具。
- 可以表述：用真实 DeepSeek 完成 2 轮 `current_time` Tool Calling，并通过 211 项测试和桌面生产构建完成 P04 阶段验收。
- 不可以表述：已实现确认 UI、同 Session 串行队列、工具执行状态表、崩溃后自动续跑、外部写操作恰好一次、上下文压缩、线上性能优化或完整 Agent Harness；这些属于 P05 及以后。
- 不可以表述：一次 `deepseek-flash` 时间工具成功代表所有模型、工具或多工具组合都具有同等可靠性；Fake Provider 测试仍是确定性失败矩阵的主要证据。
- 本次没有启动桌面做截图式视觉验收；证据是前端事件代码、HTTP 历史契约测试和 renderer/main 生产构建。视觉样式仍可由用户在正常桌面运行中复核，但不影响已验证的数据闭环。

## 2026-11-20：P05-01 AgentBridge 收口

### 实际完成的内容

- 新增正式 `AgentBridge`，由 HTTP Server 持有并负责关闭；原有 `AgentRuntime` 作为内部执行引擎继续负责常驻事件循环、运行记录、SSE 事件、取消与过期清理。
- Bridge 当前缓存一个 `("local", "default")` 实例。非默认用户或 Agent 请求返回明确的不支持错误，为 P05-02 身份路由留出扩展点。
- 新增标准 `RunRequest → AgentBridge.dispatch() → RunResult` 非流式路径，复用现有 Agent Loop，并汇总最终正文、模型轮数、累计 Usage 和身份信息；缺少 request_id 时由 Bridge 生成。
- 统一提供 HTTP 使用的非流式调用、流式任务登记、常驻循环协程执行、SSE 事件读取、取消和关闭方法。现有 HTTP 请求/响应格式保持不变，Handler 的旧 `runtime` 属性名兼容指向 Bridge。
- 流式任务仍由运行引擎在开始时准备并固定 `PreparedChat` 配置与 Provider 快照；Bridge 负责统一入口和实例生命周期，不改变任务中的配置快照语义。
- 更新 P05-01 状态及路线图，并新增 `docs/P05_01_BRIDGE.md` 说明范围边界。

### 涉及的文件

- `yanagent/runtime/bridge.py`
- `yanagent/runtime/__init__.py`
- `yanagent/runtime/streaming.py`（本次未修改；作为 Bridge 内部运行引擎）
- `app.py`
- `yanagent/errors.py`
- `docs/P05_01_BRIDGE.md`
- `docs/DEVELOPMENT_REQUIREMENTS.md`
- `docs/IMPLEMENTATION_ROADMAP.md`
- `workProcess.md`

### 验证结果

- 本次未新增或运行自动化测试；未做启动、HTTP/SSE 或真实模型联调。
- 工作区在本次操作前已有 `README.md` 修改和 `.yan-loop-test-7_8fk6sw/data/yanagent.db` 删除，本次未触碰这些既有变更。
- 当前实现按 P05-01 收口，不能据此宣称同 Session 排队、身份隔离或并发控制已经验证；这些仍属于 P05-02。

### 岗位要求关联与实践证据

- 对应 `docs/TARGET_ROLES.md` 的“Agent 核心闭环”和“路由、任务调度与多入口”：增加统一 Bridge 调度边界，连接标准 Run 契约、运行实例、任务入口、事件订阅和资源关闭。
- 当前可证明的是代码结构已从 HTTP 直接持有 Runtime 改为持有 Bridge；自动化和运行证据尚未补充，不声称并发稳定性、身份隔离或多 Agent 已具备。
- 面试可讲实现取舍：先用 Bridge 组合既有 Runtime，保持桌面 HTTP/SSE 协议兼容，逐步把任务入口和生命周期迁入统一边界；身份路由与排队策略留给单独阶段。

### 难点评分

整体难度：**6/10**。难点是既要为标准 `RunRequest/RunResult` 提供真正可调用的 Bridge 入口，又不能让本次架构调整破坏已运行的 HTTP/SSE 调用面。实现上由 Bridge 组合单个 Runtime，并集中转发任务、事件、取消和关闭；Server 改为持有 Bridge，Handler 保留原有 `runtime` 属性访问形式。缓存目前只有一个默认身份项，所以它是生命周期收口，不是完整身份路由。

### 尚未完成的事项

- 为 `dispatch`、默认身份限制、Bridge 关闭/重复关闭及 HTTP/SSE 兼容补行为测试并运行。
- P05-02：身份范围路由、同一 Session 排队、不同 Session 并发及排队取消语义。
- P05-03 以后：运行控制、上下文预算、重试与恢复。

## 2026-11-20：P05-02 身份与并发

### 实际完成的内容

- `AgentBridge` 按 `(user_id, agent_id)` 创建并缓存运行实例；非默认身份使用独立的 `SessionStore` 和 `RunStore`，复用数据库、模型配置、Provider 工厂、工具目录和上下文构建器。
- 流式和非流式聊天统一按 `(user_id, agent_id, session_id)` 进入 Runtime 异步队列。同一完整键串行执行；不同 Session 或身份键可分别推进，不共用队列锁。
- 非流式请求在入队前生成 `PreparedChat`，请求的配置与 Provider 快照不会因排队期间修改配置而变化。
- 流式 `RunRecord` 增加 queued/running/terminal 状态。在锁前取消会完成为 `cancelled_before_start`，不进入模型/工具循环；运行中取消继续走已有协程取消路径。`/cancel` 返回总取消数及排队/运行中分类字段。
- Bridge 对事件读取和取消只查询已有身份实例，不因无效查询新建实例；身份范围分开后，跨身份读取不到对方 Run。
- 桌面 HTTP 入口仍固定为本地 `local/default`；标准 Bridge `RunRequest` 可以选择路由身份，但该字段不是身份认证凭证。
- 更新 P05 阶段状态，新增 `docs/P05_02_IDENTITY_CONCURRENCY.md`，并修正 P05-01 文档中的后续阶段说明。

### 涉及的文件

- `yanagent/runtime/bridge.py`
- `yanagent/runtime/streaming.py`
- `yanagent/chat.py`
- `app.py`
- `docs/DEVELOPMENT_REQUIREMENTS.md`
- `docs/IMPLEMENTATION_ROADMAP.md`
- `docs/P05_01_BRIDGE.md`
- `docs/P05_02_IDENTITY_CONCURRENCY.md`
- `workProcess.md`

### 验证结果

- `python -X utf8 -m compileall -q app.py yanagent` 通过，确认 Python 文件可编译。
- 未新增或运行自动化测试，也未启动桌面或进行双模型/真实并发联调；同会话顺序、不同会话并发、身份仓储隔离和取消竞态目前是实现，不应描述为已通过行为验证。
- 桌面 HTTP 接口仍只路由 `local/default`。没有新增用户认证或开放客户端自报 user_id；其他身份隔离目前通过 Bridge API 和各自仓储实现。

### 岗位要求关联与实践证据

- 对应 `docs/TARGET_ROLES.md` 的 Session/上下文数据隔离及路由/任务调度条目：缓存键包含 user/agent，队列键再加入 session，数据库仓储也按身份作用域创建；取消记录并反馈排队与运行中两种阶段。
- 当前证据是实现和 Python 编译结果；没有并发运行测试，不能声称已实测避免消息交错或具备线上多租户认证。
- 面试可讲的设计点：以身份作用域拆分 Runtime 与持久化仓储，以三元组队列键保证同 Session 串行；锁只在等待期间阻塞同键任务，不同键在同一事件循环中并发让出执行。

### 难点评分

整体难度：**8/10**。主要难点是让非流式与流式共享同一 Session 顺序，同时让不同 Session 并发，并正确处理取消和拿锁之间的竞态。Runtime 在自己的事件循环内按完整三元组管理异步锁；RunRecord 用条件锁原子读取/切换状态，取消时记录生效前状态，据此反馈排队取消或运行中取消。流式任务在拿到 Session 锁后才把 RunRecord 切换到 running；排队阶段被取消会生成未启动终态。身份实例用 scoped stores 避免同名 Session 跨用户共用历史。

### 尚未完成的事项

- 补并运行同 Session 顺序、不同 Session 并发、用户/Agent 仓储隔离、取消排队/运行任务及 HTTP 响应兼容的行为测试。
- 当前取消分类是基于流式 RunRecord；非流式同步 HTTP 请求仍未注册可取消的 RunRecord，非流式请求的显式取消跟踪留给 P05-03。
- 多用户 HTTP 身份认证未实现；接入远程入口前必须由可信身份层构造 RunRequest。
- P05-03：完整任务控制、工具取消传播、追加指令安全检查点和批准/拒绝 UI。

### 后续事项

- 下一项严格执行 P05-01：将 P01 临时任务管理收口为正式 AgentBridge，明确任务、配置快照、实例缓存、事件订阅和资源释放边界。
- P05-02 再处理完整身份路由、同 Session 排队和不同 Session 并发；当前 SQLite 序号唯一不等于业务轮次不会交错。
- P05-03 接入确认 UI、批准/拒绝回传、运行中追加指令和工具取消传播；当前保存的 `ask` 且无确认界面仍安全拒绝。
- P05-06 建立工具执行状态持久化、崩溃后已有步骤识别及显式继续/重试入口；P04-05 只保证半记录可解释，不自动恢复副作用。

## 2026-11-20：P05-03 任务控制

### 实际完成的内容

- 在桌面流式路径接入工具批准/拒绝：运行时发出确认事件，桌面打开确认框并提交决定；后端按 confirmation ID 与 Run ID 校验一次性结果，只有批准后才运行工具。拒绝结果会作为工具失败回到 Agent Loop。
- 完成取消传播：用户取消活动流式 Run 后，取消信号沿 Runtime、AgentLoop、ToolManager 传递到工具等待/执行协程；工具 manager 记录取消并继续抛出 `CancelledError`，运行时完成 Run 终态和 SSE 收尾。
- 增加运行中纯文本追加：接口校验 Run 和 Session 归属，限制文本长度；先将指令和 queued 状态保存到 Run 元数据，再登记内存队列并通知桌面。
- AgentLoop 在模型轮次间检查追加队列，并在最终 Assistant 保存后再检查一次。检查点将消息按序追加到 Session，更新 Run 指令状态与 Session 序号后才发出注入事件；结束前未注入的追加指令标记为 rejected，桌面显示未接收状态。
- 桌面流式输入在运行期间允许继续发送纯文本，附件禁用；确认框连接现有全局确认组件；SSE 与 HTTP 响应通过 `instruction_id` 处理先后到达竞态。
- 更新 P05 状态和路线图，新增 `docs/P05_03_TASK_CONTROL.md`。实现范围限定为桌面流式路径；非流式桌面请求目前没有运行中取消或追加指令入口。

### 涉及的文件

- `yanagent/tools/manager.py`
- `yanagent/chat.py`
- `yanagent/events.py`
- `yanagent/runtime/agent_loop.py`
- `yanagent/runtime/streaming.py`
- `yanagent/runtime/bridge.py`
- `yanagent/sessions/runs.py`
- `app.py`
- `desktop/src/renderer/src/api/client.ts`
- `desktop/src/renderer/src/components/ChatInput.tsx`
- `desktop/src/renderer/src/i18n.ts`
- `desktop/src/renderer/src/store/chatStore.ts`
- `desktop/src/renderer/src/types.ts`
- `docs/DEVELOPMENT_REQUIREMENTS.md`
- `docs/IMPLEMENTATION_ROADMAP.md`
- `docs/P05_02_IDENTITY_CONCURRENCY.md`
- `docs/P05_03_TASK_CONTROL.md`
- `workProcess.md`

### 验证结果

- `python -X utf8 -m compileall -q app.py yanagent` 通过；`git diff --check` 通过。Git 仅提示部分文件工作区换行符将由 LF 转为 CRLF。
- 未新增或运行自动化测试，未启动桌面或进行 HTTP/SSE、真实工具批准/拒绝联调；取消竞争、指令排序和交互结果仍需行为验证。
- 当前追加指令使用 Run 元数据与 Session 消息两处持久化，不是跨表原子事务；崩溃间隙处理留给 P05-06。异步工具若屏蔽取消，或外部副作用已提交，协作式取消不能回滚。
- P05-02 预先列出的非流式显式取消跟踪没有在此实现；桌面当前流式交互具备停止按钮，非流式接口没有可用的运行中停止入口。以后开放该交互时，需要请求开始前将 Run ID 提供给客户端。

### 岗位要求关联与实践证据

- 对应 `docs/TARGET_ROLES.md` 的“工具调用与执行管控”（XM-职责1、XM-职责6、DYQ-职责2～3、TX-职责1）、“路由、任务调度与多入口”（XM-职责1～2、DYG-职责2、TX-职责1）及“可用性、稳定性与可观测性”（XM-职责6～7、TX-职责3）。
- 代码证据是 Run 范围确认、一次性批准回传、ToolManager 取消传播、检查点追加消息和持久化状态/序号。验证证据只有 Python 编译和 diff 空白检查，不代表测试覆盖或实际运行稳定性；未实现远程身份认证、非流式运行中停止或外部副作用回滚。
- 面试可说明的取舍：追加文本先持久化排队，再只在完整模型轮次之间进入上下文，并在写入 Session 和 Run 状态后通知前端；这避免把用户消息插入尚未闭合的 Assistant/Tool 消息序列，但不声称两个存储写入是原子事务。

### 难点评分

整体难度：**8/10**。最难的是在多个并发面上保持同一条追加指令的归属和顺序：HTTP 请求可能与 SSE 事件以不同顺序抵达前端；Run 可在指令写入 Run 元数据后、检查点注入前结束；AgentLoop 还必须避开尚未闭合的工具调用消息。实现用 `instruction_id` 贯穿 HTTP、Run 元数据、内存队列、Session 消息和 SSE；先落排队记录，检查点依次写 Session 消息、更新指令状态/序号、最后发事件。确认决策同样绑定 Run 与一次性确认 ID；取消沿 async Task 传至确认 Future 和工具 handler，并由流运行时统一做终态收尾。

### 后续事项

- 补并运行确认批准/拒绝、确认等待中取消、工具执行中取消、最终回复边界追加、结束后追加被拒绝等行为测试。
- 如果提供非流式桌面模式，先让调用方在发起请求前拿到 Run ID，再实现同一任务取消入口。
- P05-04 已实现上下文预算；下一项为 P05-05：故障处理。

## 2026-11-20：P05-04 上下文预算

### 实际完成的内容

- 在统一上下文层按 UTF-8 字节启发式估算系统提示、工具 Schema、对话消息、历史摘要和输出预留，并按完整 User 轮次分组。裁剪从最旧完整轮次开始，保留最新输入及其 Assistant/Tool 调用链，不修改时间线原文。
- 新增配置化的上下文窗口、最大历史轮数和 Agent 模型轮数设置，并映射到桌面现有设置字段；默认估算窗口为 64,000 Token，默认输出预留为 4,000 Token。
- 新聊天在预算或轮数超限时尝试让当前 Provider 总结被裁掉的完整旧轮次，将摘要边界和文本以 Session 元数据事务保存。摘要失败时本次请求降级为旧轮次裁剪，并保留原有历史及已有摘要。
- AgentLoop 每轮模型请求前独立按窗口和轮数再次裁剪完整历史；工具执行前根据剩余输入预算向 ToolManager 传动态结果字符上限，结果不足以保留最低回写空间时不执行工具，避免产生无法写回上下文的副作用。
- SessionStore 增加上下文状态读取/保存、清空边界和获取模型上下文历史的能力。清空只改变模型可见的上下文起点，不删除桌面历史；手动压缩保留最近两轮和全部原始记录。
- 增加用量查询、上下文清空、手动摘要 HTTP 入口，并让桌面用量卡片显示系统提示、工具、历史、摘要记忆、可用输入预算和预留输出。
- 自动摘要的模型用量并入随后 AgentLoop 的 Run 累计 Usage。手动摘要没有关联活动 Run，因此其 Token 用量当前不写入 Run 记录。

### 涉及的文件

- `app.py`
- `yanagent/chat.py`
- `yanagent/config/settings.py`
- `yanagent/context.py`
- `yanagent/errors.py`
- `yanagent/runtime/agent_loop.py`
- `yanagent/runtime/streaming.py`
- `yanagent/sessions/store.py`
- `yanagent/tools/manager.py`
- `desktop/src/renderer/src/components/ContextUsageDonut.tsx`
- `desktop/src/renderer/src/components/ContextUsagePopover.tsx`
- `desktop/src/renderer/src/i18n.ts`
- `desktop/src/renderer/src/types.ts`
- `docs/DEVELOPMENT_REQUIREMENTS.md`
- `docs/IMPLEMENTATION_ROADMAP.md`
- `docs/P05_03_TASK_CONTROL.md`
- `docs/P05_04_CONTEXT_BUDGET.md`
- `workProcess.md`

### 验证结果

- `python -X utf8 -m compileall -q app.py yanagent` 通过；`git diff --check` 通过，仅有 Git 的 LF/CRLF 提示。
- 尝试运行桌面 Renderer 构建，但 Vite/esbuild 无法读取其计算出的上级目录（`Access is denied`），因此前端生产构建未完成。这不表示前端构建成功。
- 未新增或运行自动化测试，也未连接真实模型、调用工具、重启后检查摘要边界或实际操作桌面上下文卡片。
- Token 数是每三字节约一个 Token 并加 8% 余量的启发式估算，不保证等于任何模型的 tokenizer 数；64,000 是应用默认值，不是模型服务商给出的真实上下文窗口。Provider 暂无统一输出 Token 限额参数。
- 工具结果在 handler 返回之后截断，无法约束 handler 产生大结果时的临时峰值内存。行为验证仍需覆盖摘要成功/失败、清空后新消息、结果截断、轮次配对、上下文配置和身份隔离。
- 保留工作区已有改动：`.yan-loop-test-7_8fk6sw/data/yanagent.db` 的删除状态没有恢复或覆盖。

### 岗位要求关联与实践证据

- 对应 `docs/TARGET_ROLES.md` 中“Session、上下文和数据隔离”（XM-职责1～2、DYG-职责2、DYQ-职责2）以及“性能与 Token 成本”（XM-职责7、DYG-职责1～2、TX-职责3）。实现将完整历史与模型上下文快照分开管理，摘要状态按 Session 持久化，并对输入、工具 Schema 与工具结果设置预算边界。
- 证据限于代码静态编译与 diff 空白检查。没有 tokenizer 精确对照、Token 成本基线、压缩率、延迟或行为测试数据，不能声称已实际降低成本或完成运行稳定性验证。
- 面试可讲的实现点：以完整 User 轮次为裁剪单位，避免把 Assistant 的 ToolCall 与 Tool Result 拆开；清空/压缩通过摘要边界和 Session 元数据实现，不破坏原始历史；模型调用前和工具结果回写前各做一次预算检查。

### 难点评分

整体难度：**9/10**。最难的是在“保留可回看的完整历史”和“限制每轮模型实际输入”之间划清边界，同时不能裁出半个工具调用循环。实现上用 Session 元数据记录摘要涵盖到的序号，用 User 消息划分完整对话轮次，模型请求只接收裁剪后的副本；每轮 AgentLoop 因工具调用而增加消息后重新估算，工具结果再根据剩余预算截断。另一个难点是预算统计横跨系统提示、独立 Schema、对话、摘要和输出预留；当前用明确标注的字节启发式保证无需绑定供应商 Tokenizer，但因此要坦诚保留估算误差边界。

### 后续事项

- 补并运行自动摘要成功/超时/空摘要降级、Session 摘要状态重启持久化、清空后新消息、单/多工具循环结果截断及预算不足不执行、配置边界与多身份隔离等行为测试。
- 解决 Renderer 构建在当前受限环境中的上级目录读取问题，再完成 UI 构建与桌面交互验证。
- 下一项按计划推进 P05-05：空响应策略、限流重试与退避、重复调用保护和连接断开处理。

## 2026-11-23：P05-05 故障处理

### 实际完成的内容

- 在 AgentLoop 的单个模型轮次外加入有限重试。首次完全空响应可补一次；429 和 5xx 最多补两次，使用 1、2 秒指数退避加随机抖动，并遵守 Retry-After 秒数或 HTTP 日期。等待与请求均受 Run 总期限控制，可取消；期限不足则保留原错误。认证、权限、格式损坏、连接不确定和超时不自动重试。
- JSON/SSE 传输读取并解析 Retry-After，仍只负责单次请求。重试只调用当前 model_turn，不回放 AgentLoop 或已完成工具；已执行的 ToolResult 随同相同上下文发送给重试请求。空响应若返回 Usage 会累计，无法取得的失败请求计费不猜测。
- 增加工具只读元数据 read_only，默认 False，显式为 calculator/current_time 标为 True。按当前 Run 的工具名和键排序 JSON 参数生成 SHA-256 指纹；写工具同参数只尝试一次，只读工具同参数最多尝试三次。调用前登记尝试，失败/超时也不能因换 call ID 重新执行；重复请求仍回写对应 ToolResult，避免消息配对损坏。保护限于同 Run 内存，不等于跨 Run 或崩溃幂等。
- 流式模型在已经出现文本或工具参数增量后失败时返回 model_stream_interrupted，明确关闭迭代器，禁止重放部分内容；未完整解析的工具参数不执行。下游 SSE 断开保持原 Run 后台执行，通过事件 ID 和 Last-Event-ID 重连续传。桌面原 EventSource 最多等待 30 秒重连，再降级历史恢复，不重新发任务。
- 修正上一阶段上下文预算参数被误传到 AgentLoop 构造函数的问题：普通/流式路径都改为 run 参数。工具预算按实际裁剪后的模型请求统计，避免工作历史多于请求内容时误判空间不足。回归发现工具最大输出为 64 字符时被误拒绝，改为只对动态回写预算检查最小空间。
- 每次进入模型轮次前统一检查轮数上限，覆盖收到最终回答后又有追加指令继续循环的场景。新增/修改函数和关键过程提供中文说明与带文件/函数位置的日志。
- 更新需求、路线图，新增 docs/P05_05_FAILURE_HANDLING.md。下一项 P05-06；P05-01～P05-04 原有专项待验收事项继续保留。

### 涉及的文件

- `yanagent/retries.py`：统一退避策略与服务端等待提示解析。
- `yanagent/errors.py`、`yanagent/models/transport.py`、`yanagent/models/openai_compatible.py`：错误元数据、Retry-After、模型 SSE 显式关闭。
- `yanagent/runtime/agent_loop.py`：单轮模型重试、重复工具指纹、工具结果预算和轮数限制。
- `yanagent/runtime/streaming.py`、`yanagent/chat.py`：预算参数位置修正、部分流不重放和迭代器关闭。
- `yanagent/tools/manager.py`、`yanagent/tools/examples.py`：只读元数据、注册快照传递及 64 字符输出回归修复。
- `app.py`、`desktop/src/renderer/src/store/chatStore.ts`：SSE 游标续传、Windows 连接中止处理与桌面重连等待。
- `tests/test_fault_handling.py`、`tests/test_agent_loop.py`、`tests/test_chat_integration.py`、`tests/test_provider_http.py`：故障注入、受影响旧预设调整和 Retry-After HTTP 检验。
- `docs/DEVELOPMENT_REQUIREMENTS.md`、`docs/IMPLEMENTATION_ROADMAP.md`、`docs/P05_05_FAILURE_HANDLING.md`、`workProcess.md`。

### 参考代码与设计取舍

- 本次检查 CowAgentByYan 的 agent/protocol/agent_stream.py，包括 _call_llm_stream 的空响应补请求、429 退避和工具失败保护；HEAD 为 1fa66340，检查时参考仓库没有受跟踪文件差异。
- YanAgent 采用供应商无关错误类和 async 有限循环，将重试留在 AgentLoop 的模型请求边界，不把传输、Provider、Run 分别都设置重试，防止叠加放大请求数。
- 工具只读属性由可信注册代码声明，不根据低风险、并行安全或模型自报决定。默认按写操作处理，代价是权限失败或参数错误后的同参数请求也会被保守拦截；有意重复写入需核对原结果并重新发起任务。
- 只对当前进程中的同 Run 续传事件和限制执行，不声称解决外部写入的恰好执行一次；崩溃前可能已提交的副作用留给 P05-06 明确记录与恢复处理。

### 验证结果

- 新增 9 个故障测试方法，并为 Provider 增加 Retry-After HTTP 测试。连同受影响的 AgentLoop、流运行时、聊天 HTTP、Provider、工具和错误模块，共 114 项测试通过，耗时约 13 秒。使用 Fake Provider 与本机回环服务，没有调用真实模型或写外部业务系统。
- 测试覆盖完全空响应补一次/连续空失败及用量、429/5xx 恢复与上限、认证/连接不重试、Retry-After 解析与剩余期限、取消、模型重试不重做前置写工具、同轮与跨轮换 ID 仍拦截写操作、写入异常后不盲目重做、只读刷新上限、参数键序指纹一致、文本/工具部分增量失败不重放及 SSE 游标续传。
- 初次测试被受限 Windows 环境阻塞在 asyncio 创建 socketpair 的 socket.accept，尚未进入业务。用 faulthandler 定位后结束测试进程，经自动审批在允许本机回环连接的环境执行成功。
- 第一轮 111 项回归有一项失败，暴露原有 64 字符工具输出配置与动态预算阈值混用问题；修正判断后，上述 114 项全部通过。
- Python compileall 与 git diff --check 通过；Renderer 生产构建通过（原有字体引用、Browserslist 数据与较大 chunk 警告仍存在）。没有启动 Electron 做视觉或真实断网重连验收。

### 岗位要求关联与实践证据

- 对应 TARGET_ROLES.md 中“可用性、稳定性与可观测性”（XM-职责6～7、DYQ-职责2～3、TX-职责3）、“工具调用与执行管控”（XM-职责1、XM-职责6、DYQ-职责2～3、TX-职责1）以及“性能与 Token 成本”（XM-职责7、TX-职责3）的相关部分。
- 实践证据为有限重试策略、总期限约束、取消传播、工具副作用边界、重复请求失败结果及 HTTP 续传测试。测试能证明受控故障下的次数和消息行为，不代表真实供应商限流恢复率、线上稳定性、端到端成本降低或跨进程幂等。
- 面试可以说明：重试模型请求与重试工具是不同事务边界；模型第二轮失败时保留之前的工具结果重发上下文，不重新运行第一轮工具；调用前登记写工具尝试，避免把“异常”误当成“外部没有执行”；部分模型流不能直接拼接重试内容，桌面订阅断开则可以按事件游标续传。

### 难点评分

整体难度：**8/10**。难点在于确定重试边界及故障的不确定性：上游模型流、下游桌面流和本地工具执行是三条不同链路。实现将重试局限于模型请求，所有退避和请求共享 Run deadline；流式轮次记录是否出现增量，出现增量后的异常转换为不可重试的中断错误。工具由本 Run 指纹表在执行前登记，以规范化参数抵抗更换 call ID；重复调用回写新 ID 的失败 ToolResult，保持完整对话序列。下游则用不可变事件序号作为续传点，重连仅订阅原 Run，不触碰执行逻辑。副作用不确定或进程重启的问题明确留给持久化恢复设计。

### 尚未完成的事项

- P05-06：持久化工具执行状态、区分未执行/已完成/不确定的副作用，提供显式继续或重试入口，完善耗时与 Token 观测。
- 当前去重只针对同 Run 的同工具同 JSON 参数；语义相同但参数表达不同、新 Run 或崩溃后需要持久化幂等键与业务侧核对，不能依赖本表。
- 桌面自动重连需要实际断网/恢复操作验收；真实模型 429、服务器故障和长期运行仍需外部环境验证。旧阶段完整验收不因本次模块回归自动通过。

## 2026-11-23：P05-06 恢复与观测

### 实际完成的内容

- 将数据库前向升级至 Schema v3，新增 run_steps 保存每次模型尝试和工具步骤，包含完整 user/agent/session/request 归属、pending/running/completed/failed/uncertain/skipped 状态、错误码、已知 Usage、开始/结束时间和耗时。既有 v1/v2 迁移内容保持原样，通过新增迁移保留历史与 Run。
- 普通任务在进入 Session 队列前持久化 queued Run。普通流式任务在 HTTP 返回已接受之前保存排队信息和原始用户需求；取得会话锁后转 running，排队取消也写终态。尚未写 User Message 的排队任务可以在桌面历史中定位，并在用户显式恢复时补回原需求。
- AgentLoop 对每次模型请求及重试分别登记步骤，收到响应后保存已知 Token，模型失败或取消时仍保留错误及此前用量。准备阶段成功摘要的用量在循环开始时初始化，摘要请求本身尚不单独记为模型步骤；未知服务端计费不猜测。
- 工具执行采用先意图、再执行状态、后结果的持久化顺序。同轮工具意图批量保存；ToolManager 在权限、确认和预算通过后、handler 前等待持久化回调，日志写入失败便阻止 handler。工具结果先写日志再写 Session，支持识别“工具已完成但 Tool Message 尚未写入”的崩溃间隙。
- 进入 handler 后的错误、取消、超时和崩溃均保守标为 uncertain；尚未进入 handler 的调用收口为 skipped。运行收尾及启动恢复只更改记录，不执行工具或回滚外部副作用。
- 恢复服务只补齐尾部缺少的 Tool Message。已完成结果直接复用日志；未启动调用明确标注未执行；旧版本没有执行日志的调用与不确定调用明确要求核对，不伪造成功。新普通任务也会保护当前会话尚未解决的不确定写指纹。
- 增加显式继续与重试入口：按最新 Session Run 和完整身份校验，在同一事务内占用来源、创建新 request_id 的子 Run、关联 parent_request_id 并保存恢复 User 锚点。恢复子 Run 继承祖先已完成写操作保护，不能因模型更换 call ID 重新执行。原 Run 保留原终态，通过 recovered_by 关联后续任务。
- 不确定写操作只开放核对后的继续路径；用户确认表示基于现有记录继续，不解除不确定写操作的保护，也不允许自动重试这些写操作。只读失败可通过显式重试重新获取；已知未执行操作由模型重新决定。
- 启动恢复会识别最终 Assistant 已保存的任务为 completed，避免再次请求模型；还会按 run_instruction_id 修复追加指令已写 Session、尚未更新 Run 的间隙，其余遗留排队指令标为 rejected，防止重复注入。
- 新增诊断 GET 和恢复 POST 接口；桌面实时/历史气泡提供“执行记录与恢复”，展示任务及步骤耗时、已知 Token、错误码、状态与可用动作。恢复提交后仍复用原有 SSE、取消及 Session 排队机制。
- 更新需求、路线图和 P05-05 后续说明，新增 docs/P05_06_RECOVERY_OBSERVABILITY.md。P05 实现范围已齐，整体仍待专项产品验收；下一开发项为 P06-01。

### 涉及的文件

- `yanagent/storage/database.py`：Schema v3 执行步骤表与归属索引。
- `yanagent/sessions/executions.py`：执行步骤仓储、规范参数指纹、状态和用量累计。
- `yanagent/sessions/recovery.py`：诊断、尾部工具结果重建、写保护继承及原子恢复子 Run。
- `yanagent/sessions/runs.py`：queued/running 转换、保留失败用量、启动步骤和追加指令恢复、已保存最终答案识别。
- `yanagent/sessions/desktop.py`：Run 诊断定位、历史耗时与 Token、没有消息锚点的排队任务展示。
- `yanagent/chat.py`：准备恢复快照、排队持久化、恢复锚点复用、步骤依赖和保护上下文传递。
- `yanagent/runtime/agent_loop.py`：模型尝试与工具执行日志、失败/取消收尾、继承保护及结果先日志后回写。
- `yanagent/runtime/streaming.py`、`yanagent/runtime/bridge.py`：排队生命周期、恢复路由、取消前置间隙及隔离实例启动恢复。
- `yanagent/tools/manager.py`、`yanagent/errors.py`、`app.py`：handler 前日志回调、受控恢复错误和诊断/恢复 HTTP 入口。
- `desktop/src/renderer/src/components/RunDiagnostics.tsx`、`components/MessageBubble.tsx`、`pages/ChatPage.tsx`、`api/client.ts`、`store/chatStore.ts`、`types.ts`、`i18n.ts`：执行记录、恢复动作、外部结果核对确认与界面状态。
- `tests/test_run_recovery.py`、`tests/test_database.py`、`tests/test_chat_history.py`：14 项恢复专项、v2 升级保留 Run 验证，以及长历史摘要预设适配。
- `docs/DEVELOPMENT_REQUIREMENTS.md`、`docs/IMPLEMENTATION_ROADMAP.md`、`docs/P05_05_FAILURE_HANDLING.md`、`docs/P05_06_RECOVERY_OBSERVABILITY.md`、`workProcess.md`。

### 参考源码与设计取舍

- 检查 CowAgentByYan 的 agent/protocol/agent_stream.py 中取消/中断时补齐工具结果的代码，以及 agent/memory/conversation_store.py 中 unfinished_runs 与历史状态聚合。参考 HEAD 为 1fa66340，检查时没有受跟踪文件差异。
- 本项目增加独立执行日志，将“从未启动”和“可能产生副作用但没有可靠结果”区分开。SQLite 可以原子保护本地恢复占用、子 Run 与消息锚点，不能把外部写操作和本地提交组成跨系统事务，所以运行中崩溃必须保留不确定状态。
- 不从任意 Python 指令地址继续，而是以完整模型/工具消息为边界创建新 Run。已完成写操作结果可复用，待执行操作重新交给模型决策；不确定写操作保持保护并要求人工核对，避免将异常解释成没有执行。
- 模型步骤耗时使用单调时钟；取消收尾/重启遗留步骤只能根据保存的墙钟时间估算，重启数值可能含停机时间。任务耗时不包含排队等待；工具步骤耗时包含权限确认等待与执行。

### 验证结果

- 最终 `unittest discover -s tests -q` 全量 **236 项通过**，约 25 秒。包含新增 14 项恢复专项、1 项 v2→v3 迁移测试；使用真实 SQLite、仓储重建、Fake Provider、本机 HTTP/SSE 和实际 Session 队列，没有调用真实模型或写入外部业务系统。
- 覆盖工具完成后尚未写 Tool Message、进入 handler 前后崩溃、旧版本无日志、写保护跨恢复祖先继承、日志失败不运行 handler、取消后未知副作用、失败 Run 已知 Token/错误保留、双重恢复只成功一次、身份/Session 隔离、已保存答案识别、追加指令持久化间隙、排队需求恢复、HTTP 恢复子任务与已接受排队任务取消终态。
- 首轮全量回归发现 P02 的 501 条历史测试仍假设所有原文直接发模型，缺少 P05-04 摘要响应预设；修改为验证完整历史被读取并进入摘要、原始记录仍为 503 条。HTTP 专项也发现恢复路由没有分配新 Run ID，已修正并通过真实回环接口验收。
- Python 静态编译和 git diff --check 通过。Renderer 生产构建通过，保留已有字体引用、Browserslist 和 bundle 体积提示。
- TypeScript 全量静态检查未通过，报错来自既有 ChannelsPage.tsx 的 IconComponent size 类型与 Lucide 不兼容，以及 types.ts 中重复 user_seq；用 HEAD 核对为本次修改前已有代码。本次新增恢复组件和操作没有被报告类型错误；没有把 Vite 构建通过等同于全仓 TypeScript 类型检查通过。
- 测试和构建在允许本机回环连接、父目录读取的审批环境执行；受限 Windows 的 socketpair 阻塞问题沿用 P05-05 已定位的结论，没有更改操作系统权限或测试依赖。
- 未启动 Electron 点击操作、强杀真实模型服务、执行真实写工具或核验外部系统副作用。崩溃测试以数据库时点与新仓储实例模拟重启，不能证明业务系统恰好执行一次。

### 岗位要求关联与实践证据

- 对应 TARGET_ROLES.md 的“可用性、稳定性与可观测性”（XM-职责6～7、DYQ-职责2～3、TX-职责3）、“工具调用与执行管控”（XM-职责1、XM-职责6、DYQ-职责2～3、TX-职责1）、“Session、上下文和数据隔离”（XM-职责1～2、DYG-职责2、DYQ-职责2）及“性能与 Token 成本”（XM-职责7、TX-职责3）的相关部分。
- 实现证据包括模型尝试/工具步骤与 Run 关联、错误与耗时落库、已知用量保留、恢复父子关系、工具状态机、归属查询及同 Session 原子恢复。运行证据是 236 项离线测试、真实本机 HTTP 恢复链路与 Renderer 构建；未测量线上恢复率、真实供应商成本降低或长时间稳定性。
- 面试可讲的边界：已完成结果能从日志补回，已进入 handler 但没有返回结果不能判为未执行；外部副作用与 SQLite 无法自动组成原子事务，因此保留 uncertain 并要求核对。恢复入口创建新 Run、继承写保护，不删除原执行轨迹，也不重放整个工具循环。

### 难点评分

整体难度：**9/10**。最难的是对崩溃间隙作正确判断：Assistant 调用已保存但意图未登记、意图已登记但 handler 未启动、handler 已产生副作用但日志未完成、日志已完成但 Tool Message 未写入，都需要不同处理。实现采用 pending→running→completed 的持久化边界，先日志后消息；日志不足时只收敛到 uncertain，绝不伪造成功。第二个难点是恢复与并发：沿用 Session 队列锁，并把来源占用、子 Run 与恢复 User 锚点放入同一事务；恢复祖先中的写指纹持续传入新的 AgentLoop，阻止跨重启或换 call ID 后的盲目重复。第三个难点是让错误路径也留下可信观测数据：每次模型尝试单独记录，已知 Usage 在失败前即累计，Run 终态不再覆盖成空对象，取消时补齐步骤状态。

### 尚未完成的事项

- P05-01～P05-04 仍有专项产品验收待补，尤其是桌面批准/拒绝、追加指令时序和长对话摘要交互；本项全量离线回归不自动代替这些验收。
- 尚未实现外部副作用跨系统原子提交、语义等价参数去重或业务幂等键。未知写操作的保护不会仅凭继续确认解除，当前没有独立人工裁决外部结果的接口。
- 恢复仅接受同一 Session 最新失败/中断/取消 Run，使用当前配置；不支持多进程共同操作同一数据库的分布式运行租约。摘要请求暂不单独生成步骤，供应商未返回的失败请求 Token 无法准确记录。
- 需补 Electron 真机点击及外部副作用核对验收；全仓 TypeScript 基线问题单独处理。下一开发项为 P06-01：多模型与备用链。

## 2026-11-25：P06-01 多模型与备用链（11 月 24 日开始，25 日收尾）

### 实际完成的内容

- 增加供应商目录与 Provider 工厂，支持 openai-compatible、openai、deepseek、qwen、claude、gemini 六类入口。前四类复用现有 Chat Completions 适配器；Claude 使用 Messages，Gemini 使用 generateContent/streamGenerateContent，均接到统一 ModelReply 和 ModelStreamEvent。
- 原生文本及函数工具支持完整响应、工具请求、工具结果回传和 SSE。Claude 按 text/tool_use/tool_result 转换，Gemini 按 functionCall/functionResponse 转换。完整参数形成后仍由 AgentLoop 调用本地 ToolManager，适配器本身不执行工具。
- 增加可维护的模型目录和文本、流式、工具协议能力声明。内置名称仅作为示例，可通过既有模型设置维护或隐藏；不宣称目录是实时厂商列表，也不宣称任意用户填入的模型都有工具能力。
- 增加 provider_configs 保存供应商独立凭据、地址与目录，保留旧平铺配置兼容。全局模型切换、旧配置入口及环境变量切换均隔离凭据；切供应商而未指定新模型时清空旧模型。清除活动密钥会同步档案，避免旧密钥被自动恢复。公开嵌套配置脱敏，模型设置动作不会把环境密钥回写到文件。
- 实现 GET/POST 会话设置接口，复用输入框现有模型菜单。会话只存供应商/模型引用和可选权限覆盖；SQLite 事务合并 metadata.model_settings，保留上下文摘要。重建仓储后仍可恢复会话选择，之后修改设置不改变已准备任务的快照。聊天、手动压缩和用量查询共用会话模型选择逻辑。
- 增加默认关闭、最多四项的备用链，候选位置在每个 Run 中独立且仅向后推进。连接、超时、429、5xx、完全空响应可切换；认证、权限、拒答、非法请求和坏响应结构不切换。同供应商保留 Retry-After 等待，所有请求继续受 Run 总期限和取消约束。
- 流在输出任何文字或工具参数后失败，明确中断而不拼接备用回答。工具执行后的模型故障只重发带 Tool Result 的当前上下文，不重新执行前置 handler；原有写工具指纹与恢复保护继续生效。空响应已知 Usage 在切换及有限补请求之间累计一次，未知用量不补零。
- ModelReply 增加默认可省略的内部 provider_metadata，用于实际供应商、模型、备用轨迹及必要的 Gemini 工具签名。Assistant 保存签名供下轮原样回传；答案不输出 thought 文本，调试日志隐藏 opaque 签名，模型步骤只接收白名单诊断字段。桌面执行记录展示实际模型与切换原因，备用链编辑限制与后端对齐。
- 更新配置示例、需求进度、路线图，新增 docs/P06_01_MULTI_MODELS.md。下一项 P06-02；P05 整体产品验收和 P06 其他步骤没有被本项标记完成。

### 涉及的文件

- `yanagent/models/catalog.py`、`factory.py`、`native.py`、`settings.py`：供应商声明、选择与备用链、原生协议及模型设置适配。
- `yanagent/models/openai_compatible.py`、`yanagent/contracts.py`、`yanagent/debug_log.py`：实际来源标识、内部协议状态和调试日志脱敏。
- `yanagent/config/settings.py`、`yanagent/errors.py`、`config.example.json`：配置验证、凭据隔离及默认结构。
- `yanagent/chat.py`、`yanagent/sessions/store.py`、`app.py`：全局设置、会话持久化选择与 HTTP 入口。
- `yanagent/runtime/agent_loop.py`、`yanagent/sessions/executions.py`：备用空响应的已知用量交接、模型实际来源持久化。
- `desktop/src/renderer/src/components/RunDiagnostics.tsx`、`pages/settings/ChatFallbackCard.tsx`、`types.ts`、`i18n.ts`：实际模型展示、四项链限制、完整/重复输入检查及说明。
- `tests/test_multi_models.py`、`tests/test_config.py`：多模型验收与旧单供应商限制预设调整。
- `docs/P06_01_MULTI_MODELS.md`、`docs/DEVELOPMENT_REQUIREMENTS.md`、`docs/IMPLEMENTATION_ROADMAP.md`、`workProcess.md`。

### 参考依据与设计取舍

- 检查 CowAgentByYan 的 channel/web/core/providers.py 设置及凭据选择，以及 tests/test_fallback_provider_credentials.py 的备用凭据回归；参考 HEAD 为 1fa66340，检查时参考仓库无受跟踪文件差异。本次未修改参考项目。
- 对照 DeepSeek、Claude、Gemini、Qwen 官方接口文档，链接记录在专项说明。复用兼容适配器降低重复维护；原生服务保留原生消息和鉴权，避免以兼容接口名义隐藏工具历史差异。
- 备用链限制在模型调用边界，而不是重新运行 Run。不同供应商有独立地址及密钥，切换时一并选择；保持旧模型名或密钥看似可请求，却可能发到错误服务。Qwen 地址随账号地域变化，故要求用户明确填写。
- Gemini 的工具签名属于续接协议状态，不能当作可展示的思考内容。只保存函数调用及其签名；回传可以保留，日志和诊断不可扩散任意厂商字段。完整 Thinking 与模型窗口配置留给 P06-02。

### 验证结果

- 新增 20 项多模型专项；最终全量离线测试 256 项通过，覆盖真实 SQLite、重建仓储、本机 HTTP、Fake Provider 及原生 SSE 帧。兼容四类入口验证配置和鉴权，详细文本/工具/流语义复用既有共享适配器测试；Claude/Gemini 另有原生契约测试。
- 专项包括工具声明/结果回传、Gemini 签名续接且不泄露日志、原生拒答/坏结构/截断流、首帧前后切换策略、真实 AgentLoop 的前置写 handler 只执行一次、空响应切换/补请求已知用量、全局与环境凭据隔离、密钥清除、会话持久化、快照固定及 HTTP 身份/未知字段拒绝。
- 2026-11-24，现有 openai-compatible/deepseek-flash 配置真实完整响应和流式调用均成功，已知总 Token 分别为 46 和 42。测试仅发「只回复 OK」，没有发项目内容、历史或调用本地工具。这不代表 DeepSeek 官方直连和其他厂商已通过真实验证。
- Renderer 最终生产构建、Python compileall 和 git diff --check 通过。保留字体引用、Browserslist 和较大 bundle 提示。
- TypeScript 全仓检查仍失败，错误仅为 ChannelsPage 的 IconComponent/Lucide size 类型以及 types.ts 两处重复 user_seq；与先前 P05-06 记录和 HEAD 基线一致。本次没有将 Vite 构建成功表述为 TypeScript 全仓通过，也没有顺带修复其他阶段遗留问题。
- 一次专项失败是重建 Session 测试错把返回的嵌套 model.provider 当作顶层 provider；修正断言后通过。检查中还补齐了环境切换凭据隔离、可省略工具描述及空响应 Usage 交接的边界验证。
- 上次 TypeScript 检查因自动审批服务额度不足未执行，11 月 25 日继续后审批及检查已恢复。全量测试与构建在允许本机 socketpair 和 Node 父目录读取的审批环境执行，没有更改操作系统权限。

### 岗位要求关联与实践证据

- 对应 TARGET_ROLES.md 中 Agent 核心链路（XM-职责1、DYQ-职责2、TX-职责1）、可用性/稳定性/可观测性（XM-职责6～7、DYQ-职责2～3、TX-职责3）、Python/TypeScript 工程（XM-要求2、DYQ-要求2、TX-要求1）与开源拆解及复盘（XM-要求4/6、DYQ-要求3～4、TX-要求5～6）的相关部分。
- 已实现证据为统一工厂、原生工具消息转换、供应商独立配置、会话选择与不可变任务快照、有限备用策略、实际模型轨迹和用量交接。验证证据为 256 项离线测试、20 项专项、本机 HTTP 设置链路、Renderer 构建及现有兼容模型两种真实调用；这些不等于线上 SLA、跨地域容灾能力或企业级多租户部署经验。
- 面试可讲：同样的工具闭环可以跨协议，前提是工具调用与结果正确配对；切备用必须切凭据及地址，不能只改模型 ID；模型请求失败与工具副作用失败属于不同边界；部分流不能自动重放，否则答案及工具参数可能被拼接或重复。内部协议状态可保存但必须与用户答案/日志分开。
- 未测量真实供应商切换成功率、端到端延迟改善或费用降低；没有训练、微调模型，也没有完成所有模型高级能力。后续仍需多厂商真实工具闭环、效果与成本评测。

### 难点评分

整体难度：**8/10**。第一处难点是保持三种协议的工具历史语义一致：Claude 以 tool_use/tool_result 块衔接，Gemini 以 functionCall/functionResponse 和必要签名衔接，兼容接口则通过 tool_calls/tool_call_id 衔接；统一适配后由同一个执行循环运行工具，避免每个供应商独立实现权限和持久化。第二处是切换安全：每次选择目标档案，文件和环境入口也执行隔离，显式清空不能由旧档案复活，任务配置与后续设置互不影响。第三处是故障边界：备用只重发当前模型输入，已输出增量禁止换模型拼接，写工具已执行则保持结果并沿用指纹保护。第四处是已知用量交接，空响应切换后若最后候选仍空，需要把累计消耗交给上层有限重试并清空内部计数，避免漏计或重复累计。

### 尚未完成的事项

- OpenAI 官方、DeepSeek 官方直连、Qwen、Claude 和 Gemini 缺少对应凭据，真实调用未测；未在 Electron 点击验收所有模型选择和备用设置，未实测跨供应商限流故障。
- P06-02：进一步统一 Thinking、结束原因、缓存/推理 Token、模型上下文窗口和输出预算差异。当前只提供文本与函数工具基础接入，没有图像、语音或完整原生服务端工具。
- 模型目录是内置示例加用户维护，不是远程发现服务；备用内部请求暂无逐供应商费用/耗时拆分，失败服务端未返回的 Token 不可准确得知。
- P06-03～06 的 Workspace、文件命令、网页、多模态及产物并行尚未开发；P05 专项产品验收与既有全仓 TypeScript 问题继续单独跟进。

## 2026-11-25：P06-02 响应差异统一

### 实际完成的内容

- 新增 models/normalization.py，以白名单映射三种协议的结束原因、Token 口径、Thinking 控制与窗口预算。未知/缺失结束原因不再作为成功，拒答和安全过滤仍保持不可借备用链绕过的错误；Claude pause_turn 和未支持的服务端工具不自动继续执行。
- ModelReply 新增独立 reasoning 字段，默认空串且从调试 repr 隐藏。Provider 增加 reasoning_delta，Runtime 转为既有桌面 reasoning SSE，完成时校验已发文字/公开思考与完整响应一致。答案字段与公开思考分开，未知 reasoning/thinking 对象不被字符串化拼入答案。
- DeepSeek/Qwen 仅按明确的公开 reasoning_content 提取；DeepSeek 必要思考历史在同模型工具轮次继续回传。Qwen 如返回 encrypted_content，则只原样保存与回传，并增加 preserve_thinking，不解释密文。OpenAI Chat 仅控制已知 reasoning_effort 和公开 Token，不伪造其不提供的思考正文或 Responses 摘要。
- Claude 支持 thinking_delta、signature_delta 及 redacted_thinking，显示公开 thinking 文本、隐藏签名及 redacted 数据。完整响应及 SSE 均保存原生内容块的原序，正文、思考、工具交错时也不重排；同模型续接保持签名块完整。
- Gemini 公开 thought=true 文本单独显示，所有原生 parts 及签名保持原序回传。原生 functionCall 缺少 ID 时，只生成内部 ToolCall 配对 ID，不修改已签名 part，也不对原本无 ID 的 functionResponse 强加 ID。切换供应商/模型不携带旧模型签名，统一工具消息仍保持配对。
- 调试日志对内部 provider_state、公开 reasoning 和厂商签名/密文等字段隐藏。桌面历史只返回允许展示的公开内容与 thinking 步骤，必要原生状态保存在内部 Assistant metadata；不把状态原文散落到答案、错误说明或模型步骤白名单中。
- 统一 Usage：兼容接口保留输入/输出/总量及缓存/推理子计数；Claude 将独立缓存读/写计数纳入输入；Gemini 将已知思考计数纳入输出，供应商 total 原样保留。累计流帧取最新字段，不逐帧相加；缺失、null 和零区别保留，子计数不重复加入已有总量。
- 输出或上下文截断的部分正文仍可保存并显示提示；完全没有正文且已耗尽上限时返回 model_output_limit，不误当普通空响应重试。工具调用与结束原因必须匹配，即使截断参数是合法 JSON 也不能执行。流已有公开思考增量后，同样禁止重放或换模型拼接；转换中断错误时继续携带已知 Usage。
- 模型目录可维护 context_window 和 max_output_tokens，model_options 可明确选择 Thinking 协议及预算。窗口由全局用户上限/模型声明/备用链约束共同决定；全局 0 时使用明确模型窗口，未知继续保守默认。聊天准备、摘要判断、手动用量与普通/流式循环共用解析，Provider 发送一致的有效输出上限。必要协议状态计入保守上下文估算。恢复目录默认值会清除旧预算，同时保留用户显式 Thinking 协议选项。
- 桌面沿用思考区域，完成时提交到步骤并可刷新还原；展示统一输入、输出、总量、缓存及推理 Token，保留旧字段兼容。新增输出/上下文截断提示，设置界面按准确模型声明可用的思考强度选项。
- 更新需求与路线图至 v1.19，新增 docs/P06_02_RESPONSE_NORMALIZATION.md，下一项 P06-03 Workspace。没有把 P05 产品验收、全部模型型号、Responses API 或多模态写成已完成。

### 涉及的文件

- `yanagent/models/normalization.py`：公开字段映射、用量口径、结束原因、思考协议和预算解析。
- `yanagent/models/openai_compatible.py`、`native.py`、`factory.py`：请求控制、公开思考增量、原生签名/密文续接、结束与备用边界。
- `yanagent/contracts.py`、`events.py`、`errors.py`、`debug_log.py`：独立 reasoning、类型化事件、输出限额错误和日志隐藏。
- `yanagent/config/settings.py`、`models/settings.py`、`context.py`、`chat.py`：模型选项/目录、输出请求参数、共享上下文预算及协议状态估算。
- `yanagent/runtime/agent_loop.py`、`runtime/streaming.py`、`sessions/desktop.py`：累计最终响应、独立桌面事件、失败已知用量及历史还原。
- `desktop/src/renderer/src/components/MessageBubble.tsx`、`store/chatStore.ts`、`types.ts`、`i18n.ts`：思考步骤提交、用量显示和截断提示。
- `tests/test_response_normalization.py`、`tests/test_provider.py`、`tests/test_multi_models.py`：新增 19 项专项与旧协议预设适配。
- `docs/P06_02_RESPONSE_NORMALIZATION.md`、`P06_01_MULTI_MODELS.md`、`DEVELOPMENT_REQUIREMENTS.md`、`IMPLEMENTATION_ROADMAP.md`、`workProcess.md`。

### 参考依据与设计取舍

- 参考 CowAgentByYan HEAD 1fa66340 的 agent/protocol/agent_stream.py 中公开思考事件、缓存用量、Gemini 签名与窗口预留处理，以及 channel/web/core/providers.py 的模型目录。没有修改参考仓库或将其完整循环替换进 YanAgent。
- 查阅 DeepSeek Thinking/工具回传、Qwen Thinking/密文、Claude Thinking/终止原因、Gemini generateContent 与 OpenAI Reasoning 官方文档，链接记录在专项说明。对接口变化采用可声明的 thinking_protocol 覆盖，不把少量已知型号规则包装成全部模型支持。
- 展示与续接分开：用户关闭公开思考展示不表示可以删掉工具轮次需要的签名。Claude/Gemini 的原生块保留原序，同模型回传；桌面只看到适配器允许展示的内容。上下文估算将必要状态计入，宁可保守多算，也不把长签名和思考当作零 Token。
- 不根据 response 的任意未知字段猜测正文，不解密 opaque 状态，不把模型输出上限耗尽视为无限补请求理由。服务端工具和新协议明确报不支持，而不是在现有函数工具执行链路中猜测行为。

### 验证结果

- 新增 19 项 P06-02 专项，全量 275 项离线测试通过，覆盖三种用量口径、缺失/null/零、思考开关、完整/流式公开字段、签名增量、交错内容原序、Gemini 内部 ID、密文回传、未知与截断结束、流停止后多余帧、备用不重放、目录预算与重置、自动窗口、日志隐藏及真实后台循环/SQLite 历史。
- 2026-11-25 使用现有 openai-compatible/deepseek-flash 配置，完成第一轮非流式 calculator 请求、本地一次计算及第二轮流式答案。两次已知总 Token 为 413、436，第二轮缓存命中 256。只发送 1+1 问题，没有发项目文件或已有聊天历史。本次 reasoning_tokens=0、公开思考字符/事件均为 0，所以真实调用只证明工具续接、答案和用量归一化，不证明真实 Thinking 可视化已验收。
- Renderer 生产构建通过；Python compileall 与 git diff --check 通过。TypeScript 检查仍只报告原有 ChannelsPage 图标 size 类型和重复 user_seq；没有报告本次新增功能的类型错误，未顺带修复基线问题。保留原有字体引用、Browserslist 及 bundle 体积提示。
- 首轮回归揭示旧测试仍要求忽略缓存、允许任意/缺失结束原因和不设置输出参数；更新为验证新白名单、缓存与输出上限。缺失用量仍保留未知，没有为了测试通过推算兼容接口未提供的 total。一次新增运行时测试缺少 SessionStore 的显式 user/agent 归属，补齐测试配置后通过。
- 自动测试使用虚构凭据、离线协议帧、本机 HTTP/后台事件循环和临时 SQLite；需要本机 socketpair 的运行通过审批执行。没有启动 Electron 点击全部思考设置，没有调用无凭据的厂商服务，也没有进行模型训练。

### 岗位要求关联与实践证据

- 对应 TARGET_ROLES.md 的模型/Prompt 接入（DYG-要求2～3、DYG-加分1、TX-要求4、XM-职责7）、统一协议（XM-职责1/3、DYQ-职责3、TX-职责1）、上下文与稳定性（XM-职责1～2/6～7、DYQ-职责2～3、TX-职责3）及 Python/TypeScript 工程和开源复盘相关条款。
- 已实现证据包括三种协议对同一 ModelReply/ModelStreamEvent 的转换、公开显示与续接状态隔离、模型准确窗口/输出声明、跨供应商 Token 口径和统一截断策略。运行证据是 275 项离线测试、19 项专项、Renderer 构建及一次真实两轮计算器闭环；没有测量线上延迟、费用下降、真实多厂商故障恢复率或任务效果提升。
- 面试可讲：缓存/推理计数不能机械相加，各服务的 input/output 口径不同；签名原序回传是协议续接要求，不是把内部推理展示给用户；模型结束原因决定是否可执行工具，合法 JSON 不能证明被截断的调用可执行；上下文窗口、用户限制、输出预留和备用候选必须一起约束输入。
- 剩余差距为真实多厂商验证、服务端精确 token-count、动态型号/能力发现、Thinking 效果评测和价格/账单核对。应用层字段适配不等于理解或恢复模型隐藏思维，也不等于训练/微调经验。

### 难点评分

整体难度：**9/10**。难点一是把公开思考、正文和不透明续接状态拆开，同时支持完整及流式：Claude 的签名独立增量、Gemini 的签名 part 和缺省工具 ID 都不能被普通重建逻辑修改，交错块必须保留原序。难点二是计数口径：Claude 输入缓存需要补入，OpenAI 缓存和推理是已有总量的子集，Gemini 的候选与思考又是分开的；实现用协议专属映射、累计快照与未知值区分，避免重复求和。难点三是窗口和终止语义联动：预算需要覆盖自动摘要、工具循环、备用候选与实际请求输出；截断时拒绝执行工具、无答案耗尽额度时不重试。专项通过原生帧、真实后台循环与 SQLite 分别验证这三层边界。

### 尚未完成的事项

- 当前兼容服务没有返回真实 Thinking 文本；其他厂商缺少凭据，公开思考、原生签名和缓存口径的真实账号验收待补。厂商参数随型号变化，未知型号应显式设置 thinking_protocol 或禁用，不能保证默认型号判断适用于所有服务。
- 不支持 OpenAI Responses 摘要、Claude/Gemini 原生服务端工具或所有未来字段；模型窗口来自用户声明而非远程权威目录，Token 仍为保守估算，没有精确 tokenizer/官方计数和费用计算。
- 已完成 Assistant 的公开思考与协议状态可持久化；未完成的单个增量暂存在本次事件流，不承诺强杀重启后逐字还原。
- 下一项 P06-03：工作区选择/创建、会话项目关联、文件树与路径边界；P05 专项产品验收和原有 TypeScript 基线问题继续单独跟进。

## 2026-11-25：P06-03 Workspace

### 实际完成的内容

- 接通已有桌面项目选择器和文件面板，实现选择本机现有目录、在托管 projects 下创建项目、恢复默认工作区、项目显示名/排序与忘记记录。移除记录只解除当前身份会话关联，不删除磁盘文件；新建后关联失败仅回收本次空目录，不递归清理用户内容。
- Schema 前向升级至 v4，新增 workspace_projects 按完整 user/agent/规范路径保存授权记录。会话项目在 metadata.workspace_project 下与模型设置、摘要事务合并，重建仓储后可恢复。默认目录为独立 YanAgent 数据目录下按身份哈希隔离的 default/projects，不复用 CowAgent 目录。
- 会话列表返回 project 元数据，多空间时按项目分组。排队/运行中拒绝切换或移除关联，PreparedChat 固定 workspace_root，Run 与可信系统上下文记录该路径；明确工作区关联不代表已经读取文件，也不增加模型未提供的工具。
- 文件服务支持逐级文件树、文件名搜索、定位、UTF-8 文本查看和用户手动编辑。树最多 500 项并剪掉依赖/Git 目录；查找限制条数、深度、时间和返回数。单次文本 512 KiB，截断、有损解码和 NUL 内容不可编辑。有限预览明确提示，不提供可能被误解为原文件的下载入口；多媒体、原文件下载与产物属于后续范围。
- 统一解析相对及绝对文件路径，按组件检查当前会话根，拒绝 ..、兄弟目录、控制字符、Windows UNC/设备/ADS/盘符相对和保留名称。全部符号链接与重解析点（含内部链接、Junction）拒绝，普通文件硬链接计数不为 1 时拒绝读写。
- Windows 逐级以 OPEN_REPARSE_POINT 打开目录并禁止共享删除，核验句柄属性及最终路径后读取；POSIX 实现 dir_fd/O_NOFOLLOW 分支。避免先做一次字符串 realpath 校验后再任意打开。路径控制仍是应用层边界，未写成 OS/容器沙箱。
- 手动保存使用整数毫秒 mtime 与 SHA-256 ETag，防止纳秒精度在 JavaScript 中丢失、或外部同时间戳修改漏检。不同服务实例在同进程共用写锁，写同目录独占临时文件并 flush/fsync，再检查版本后原子替换。替换失败保留原文并清理临时文件，强制覆盖不绕过路径/链接/大小/编码检查。
- 新文件接口要求本次后端进程随机凭证。Renderer 经 preload 向主窗口受限 IPC 请求，主进程只接受当前本机后端地址，通过 Node fetch 取得；后端拒绝浏览器 Origin/null/Sec-Fetch-Site 的凭证获取。凭证不写配置、日志或普通预览链接，文件请求及凭证获取拒绝重定向。
- 文件预览使用绑定身份、会话、根、路径和一小时期限的 HMAC 凭证，验证和读取共享关联锁，避免换项目时读到另一根的同名文件；预览为 text/plain，带 nosniff、sandbox CSP 和 no-referrer/no-store，不作为活动 HTML 执行。普通 Web 文件管理没有因本项自动开放。
- 选择器呈现切换失败，文件树和编辑器防止旧异步结果覆盖新会话/新项目同名文件。更新需求/路线图至 v1.20，新增 docs/P06_03_WORKSPACE.md；模型文件/命令工具仍留给 P06-04。

### 涉及的文件

- `yanagent/workspace_paths.py`：本机路径策略、链接/硬链接拒绝、Windows 目录句柄与 POSIX 描述符访问。
- `yanagent/workspaces.py`：项目记录、会话绑定、有限文件树/搜索/文本访问、冲突和原子编辑、只读预览凭证。
- `yanagent/storage/database.py`、`sessions/desktop.py`：Schema v4、项目分组和会话列表元数据。
- `yanagent/chat.py`、`context.py`、`app.py`：工作区快照、可信路径上下文、Run 元数据与实际 HTTP 契约。
- `desktop/src/main/index.ts`、`preload.ts`：主进程取凭证及只允许主窗口的 IPC。
- `desktop/src/renderer/src/api/client.ts`、`store/workspaceStore.ts`、`components/WorkspaceSelector.tsx`、`FileTree.tsx`、`FilePreview.tsx`、`WorkspacePanel.tsx`、`types.ts`、`i18n.ts`：凭证请求、ETag、异步隔离和有限预览/编辑入口。
- `tests/test_workspaces.py`、`tests/test_database.py`：22 项工作区专项与旧版本迁移夹具更新。
- `docs/P06_03_WORKSPACE.md`、`DEVELOPMENT_REQUIREMENTS.md`、`IMPLEMENTATION_ROADMAP.md`、`workProcess.md`。

### 参考依据与设计取舍

- 检查 CowAgentByYan 的 channel/web/api/workspace.py 及现有复制桌面接口，收尾核对参考 HEAD 为 c75c37d。未修改参考项目，也未复用其跨项目回退到系统资产根的放行逻辑。
- 参照 Microsoft CreateFileW/GetFinalPathNameByHandleW 与 Python os 的 dir_fd/文件属性官方文档。选择拒绝所有链接的保守策略，代价是部分内部链接/云盘占位文件不可用；比按当前 realpath 判断链接目标在根内更容易给出稳定可验证的边界。
- 数据层使用新增迁移而非修改旧表初始化 SQL；项目授权按完整身份，目录名由身份哈希和受限单名构造。UI 改名/忘记与磁盘改名/删除分开，减少误删除风险，文件操作不从会话正文推导授权。
- 文件访问凭证通过已有 Electron 主进程桥扩展，不依赖可被任意网页读取的配置/CORS 接口。短期单文件凭证与全功能桌面凭证分开；远程 API 地址不接收本机文件权限，外部 IDE 后端也能通过本机 Node 取凭证。
- 原子替换解决半写文件；mtime+ETag 是乐观冲突检测，不是对外部编辑器的跨进程事务。同权限恶意进程、ACL/扩展属性完整保留和掉电目录持久化没有被宣称解决。

### 验证结果

- 最终全量 297 项离线测试通过，工作区专项 22 项通过。使用真实临时文件和 SQLite，包含中文目录/内容、作用域与会话隔离、选择/创建/重启、有限搜索与 500 项上限、路径穿越、设备/ADS 路径、硬链接、真实 Windows Junction、读取期间父目录不能改名、二进制/非 UTF-8/超限拒绝编辑、ETag 同时间戳冲突、同进程并发写与替换失败保留原文。
- 验证 queued Run 阻止换项目/移除、只改记录不删文件、模型设置元数据保留、PreparedChat 路径快照固定且不注入文件内容、会话项目分组、真实 v3→v4 保留历史与执行表。新建关联失败也检验只回收本次空目录。
- 本机 HTTP 验证实际 projects/workspace URL、未知身份/越界受控拒绝、浏览器 Origin/null 和无凭证拒绝、单文件签名预览防篡改/换项目失效；用实际 Node fetch 验证主进程无浏览器 Origin 的取凭证与后续请求头链路。
- 完整 npm run build 通过，包括 Renderer 和主进程 TypeScript 编译；Python compileall 与 git diff --check 通过。全仓 Renderer TypeScript 检查仍保留原有 ChannelsPage 图标类型和重复 user_seq 问题；未将 Vite 构建通过等同于全仓类型检查通过。原有字体、Browserslist 和 bundle 提示保留。
- 测试经审批在允许本机 socketpair、Windows 临时文件/链接及 Node 父目录读取的环境运行，没有读写用户真实项目或示例 xxo.txt，没有调用真实模型。未启动 Electron 真机点击系统选择框和编辑器；POSIX 分支本机未验。
- 开发中发现纳秒 mtime 超出 JavaScript 安全整数范围，改为毫秒加哈希；还补齐了换项目与预览读取之间的关联锁，以及有限预览不应作为二进制/原文件下载的界面约束。

### 岗位要求关联与实践证据

- 对应 TARGET_ROLES.md 中统一协议（XM-职责1/3、DYQ-职责3、TX-职责1）、Session 与数据隔离（XM-职责1～2、DYG-职责2、DYQ-职责2）、工具执行管控基础（XM-职责1/6、DYQ-职责2～3、TX-职责1/要求2）和 Python/TypeScript 工程及开源复盘条款。
- 实现证据包括完整身份项目表、事务元数据合并、不可变工作区快照、路径组件检查、句柄不跟随链接、文本读写限制、ETag/原子替换和桌面进程凭证。验证证据为 297 项离线回归、22 项专项、真实 Junction/句柄/HTTP/Node 调用及桌面两端编译；没有企业多租户上线、OS Sandbox 或线上性能数据。
- 面试可以说明：工作区路径不是任意文件读取权限；字符串前缀比较不能证明子路径归属，realpath 后再打开存在时间窗口；Windows reparse 与 POSIX symlink 需区别处理；授权选择、会话绑定、实际文件访问和模型工具执行是不同层。时间戳不够做内容版本，且纳秒整数在前端会丢精度；原子替换与冲突检测解决不同问题。
- 尚无模型文件/命令 handler、业务文件效果评测、完整跨平台运行验证和多进程锁。本项不等于完成“模型修改任意项目并构建”的全链路，也不等于岗位所述的 OS/容器或小程序沙箱能力。

### 难点评分

整体难度：**9/10**。最难的是把项目授权、路径解析和实际打开文件连成可验证边界：仅保存路径或检查 realpath 不够，Windows 逐级目录句柄需要拒绝重解析并暂时阻止改名，POSIX 则以 dir_fd/O_NOFOLLOW 打开；硬链接还要单独拒绝。第二处是本地 UI 与通用 HTTP 的权限边界，新增桌面 IPC、本机地址确认和短期单文件签名，避免 CORS 通用接口成为任意网页读盘入口。第三处是持久化和编辑一致性：元数据事务保留上下文/模型，mtime+ETag 检测冲突，同目录原子替换保留失败前原文，关联锁避免已签名预览在换根时读取另一文件。测试用真实 Windows Junction、句柄、并发保存和 v3 数据库升级确认，而非只检查字符串函数。

### 尚未完成的事项

- 需要重启后端及桌面后完成系统选目录、项目列表、编辑冲突和切会话的真机点击验收；普通浏览器无 preload，本阶段不开放完整 Web 文件管理。
- POSIX 分支尚未真机验证；全部链接/重解析点保守拒绝，云盘占位、网络盘和特殊设备不承诺支持；不提供完整 ACL/扩展属性保留和跨进程强一致保存。
- 默认分组固定在前，任意默认组拖动位置未单独持久化；搜索有明确上限，不是完整内容索引。图片、二进制、原文件下载和产物接入后续阶段。
- 下一开发项 P06-04：注册模型文件与命令工具，接入权限、确认、取消、输出和操作记录。现在模型仍不能仅凭聊天中的路径自动读取/修改文件。P05 产品专项与原有 TypeScript 基线继续单独跟进。

## 2026-11-25：P06-03 桌面联调修复——空根路径 400 与凭证错误提示

### 问题与实际完成内容

- 用户反馈新建项目显示“模型服务拒绝访问”403，文件面板又显示“参数不合法”400。只读检查确认当前本机后端凭证入口可返回凭证，没有打印凭证、创建用户项目或强制结束桌面进程。
- 定位 400 为实际桌面 URL 带 path= 空值，含义是当前工作区根；初版测试只使用省略 path 的 URL，未覆盖真实请求形状，严格查询函数误拒绝空值。增加显式 allow_empty，仅用于工作区 path/session，重复查询、空必填和其他接口规则不放宽。
- 将工作区凭证缺失/失效与预览链接失效分成 workspace_access_denied、workspace_preview_expired，保留 HTTP 403，不再用模型账号权限说明。旧桌面进程没有新 preload 方法时，在请求前提示完全退出并重新启动，不能静默省略凭证继续访问。
- 更新两项工作区回归，用真实桌面根目录 URL、默认空 session、携带凭证的新建项目 POST 验证；检查重复空参数仍拒绝，以及工作区/预览错误不再出现“模型权限”。新增项目只在测试临时目录创建，没有动用户输入的项目 x。

### 文件与验证

- 修改 app.py、yanagent/workspace_paths.py、workspaces.py、desktop/src/renderer/src/api/client.ts、tests/test_workspaces.py，并更新 P06-03 说明、需求、路线图和本记录。
- 工作区专项由 22 增至 24 项通过；全量 299 项离线回归通过；完整桌面 Renderer/主进程构建、Python 静态编译与差异检查通过；既有 Renderer 类型基线问题没有在本次修改。
- 原有本机后端尚需重启加载 Python 修复，桌面需完全退出后重启加载 preload 和新界面。没有把单纯重建磁盘文件表述为已替用户重启运行中的应用，也未将 403 直接断言为某个用户进程已过期；进程内是否加载旧桥需重启后点击复验。

### 岗位关联与难点

- 对应 TARGET_ROLES.md 的统一协议、稳定性和 Python/TypeScript 联调（XM-职责1/6～7、DYQ-职责2～3、TX-职责1/3）。实践证据是精确请求形状回归、领域错误分离和失败关闭的凭证边界，不代表真实线上故障恢复率提升。
- 难度 **5/10**：关键在于区分界面参数与安全凭证两个不同问题，不能通过全面允许空参数或绕过文件授权来“修好”。保留默认严格校验，仅根路径允许空值；权限错误使用具体领域说明，避免引导用户错误修改模型 API Key。
- 待用户重启后复验实际桌面创建/文件树；后续模型文件工具仍按 P06-04 开发。

## 2026-11-25：P06-04 文件与命令工具

### 需求与实际完成内容

- 用户要求开始 P06-04。基于 P06-03 工作区，把模型主动读取、写入、精确编辑、列目录和搜索接入默认工具目录，并接通命令执行、后台查询/停止、确认与既有操作记录。P06-03 此前仅支持界面手动文本编辑，不能用聊天里的路径代替模型工具；本项消除这层断点。
- 有 SessionStore 的生产默认应用新增 read_file/write_file/edit_file/list_directory/search_files/execute_command/process_status/stop_process，连同原计算器和时间共 10 个工具。显式自定义工具注册表及无仓储测试模式保持原有目录，不强制给测试和调用方增加本机权限。
- 权限上下文使用 PreparedChat 固定的真实工作区与 user/agent/session/run；ToolManager 在 handler 内用 ContextVar 绑定，finally 恢复。没有让模型通过 arguments 选择身份、授权根或任意 PID，跨会话交错调用验证读取不同目录。
- 文件操作复用组件边界、Windows 逐级固定目录和 POSIX 描述符，不跟随符号链接/Junction/硬链接别名。UTF-8 文本最多 512 KiB；已有文件写入要求读取所得 SHA-256 etag，修改前与发布前核验，精确编辑默认唯一匹配；新建禁止覆盖。独占临时文件、flush/fsync 与同目录原子发布保留失败前原文，异常清理临时文件。可以明确创建父目录，不能把文本伪装成 .docx 等二进制文件。
- 目录/内容搜索采用字面量和固定条目、深度、时间、读取字节上限，跳过版本库及依赖目录；有限结果包含截断信息。结构结果在 JSON 序列化后再控制体积，避免转义字符使执行器截出半段 JSON；既有更小上下文预算仍可进一步限流。
- 命令在 Windows 默认选 PowerShell，POSIX 默认 Bash；cwd 单独传入且检查根内目录。PowerShell EncodedCommand 保留中文和引号，设置 UTF-8 输出/错误停止，保留原生命令退出码。只继承系统环境白名单，不注入后端 API Key；编码支持自动、UTF-8、GB18030、CP1252，UTF-8 尾部截断及流式半字符不会因此误判为 GBK。
- 前台命令默认 20、最多 25 秒；后台默认 120、最多 600 秒并立即返回内部 process_id。读取线程排空合并 stdout/stderr，最多保留 48 KiB 尾部缓冲，模型最多 12000 字符。命令最长 4096 字符，长脚本先写工作区文件再运行，避免 Windows UTF-16/Base64 扩张后的命令行长度问题。
- Windows 用 Python 门闩先阻塞执行，绑定 kill-on-close Job 后再放行，确保普通后代进入同一 Job；终止后查询 Job 活动进程归零，避免目录仍占用。POSIX 使用独立进程组。每会话最多 4 个活动命令，注册表最多 32 记录并回收已完成项；同会话后续 Run 可查询，其他身份、会话或换根后的同名进程拒绝访问。
- 成功 Run 允许后台命令保留至自身期限，失败/取消回收该 Run 命令，Runtime 关闭同步兜底回收，处理监控协程尚未启动就取消的情况。process_status 可有限等待，重复查询受总轮数/总时间约束，而非普通读取的三次上限。进程内存注册表不承诺后端重启恢复，命令副作用不能回滚。
- 写入、编辑、命令、停止进程保持必须确认，即使模式 allow 也不会绕过。确认事件传完整参数副本与工作区；桌面使用可滚动 JSON 文本原样展示，带参数确认不再由全局 Enter 自动批准，也不聚焦允许按钮。命令确认明确说明当前用户权限及 cwd 不构成沙箱；其他工具不显示无关命令提示。
- 沿用 ToolCall/ToolResult、run_steps 与工具卡片：执行意图先落库，批准后先标记 executing 再发生副作用，结果回写模型，最终正文由下一轮模型生成。后台启动记录与后续查询结果可从历史查看，不把“已启动”当成“构建已完成”。
- 更新需求与路线图 v1.21，下一项 P06-05；新增专项使用/设计文档，不修改既有开发记录。

### 涉及的文件

- 新增 yanagent/tools/execution_context.py、files.py、processes.py：可信上下文、文件工具、命令与进程管理。
- 修改 yanagent/tools/manager.py、permissions.py：handler 上下文绑定、领域错误回传、完整参数确认；yanagent/workspace_paths.py 不再把 handler 的 ValueError 子类主动说明误吞成通用路径错误。
- 修改 yanagent/chat.py、context.py：生产默认目录、工作区权限、失败 Run 进程回收和文件数据/命令边界提示。
- 修改 yanagent/runtime/agent_loop.py、streaming.py：查询重复次数受整体预算约束、Runtime 退出回收与完整确认事件。
- 修改 desktop/src/renderer/src/components/ConfirmDialog.tsx、store/confirmStore.ts、store/chatStore.ts、types.ts、i18n.ts：可审阅参数、工作区、明确命令权限说明及防误按确认。
- 新增 tests/test_file_command_tools.py，更新 tests/test_agent_loop.py 的默认工具目录断言；更新 docs/DEVELOPMENT_REQUIREMENTS.md、IMPLEMENTATION_ROADMAP.md，新增 docs/P06_04_FILE_COMMAND_TOOLS.md 和本记录。

### 参考与设计取舍

- 本次实际读取 CowAgentByYan HEAD 1fa66340 的 agent/tools/bash/bash.py、background.py、decode.py、search_files/search_files.py。参考后台句柄、有限缓存、编码降级与统一搜索意图；没有复制自动注入密钥、任意根回退或 cmd.exe 默认方式。参考项目保持只读，HEAD 与前次记录不同只陈述本次读取结果，不推断用户的分支操作。
- 核对 Python 子进程/管道和 Microsoft Job Objects 官方文档。使用 Popen + 有限 reader 线程适配常驻事件循环，避免 communicate 累积无界输出；Windows Job 统一回收普通后代，但明确它是生命周期能力，不是文件系统沙箱。
- 文件授权根和任意命令权限明确分开：文件 handler/命令初始 cwd 可做路径边界；用户批准的 Shell 可读根外/联网，不能通过检查 cwd 或正则过滤虚称完全隔离。OS/容器沙箱和打包分发没有提前表述完成。
- Word 等真正二进制文档没有新增专用生成器，文本工具主动拒绝假 docx。可在明确批准的命令中使用已安装的文档库/脚本，但不自动安装依赖、不宣称所有文件格式都支持。

### 验证结果及踩坑

- 新增 23 项专项，全部离线回归 322 项通过。使用真实临时中文目录、UTF-8 文件、SQLite、Windows PowerShell 及子进程；Fake 仅替代模型网络响应。未读写用户真实项目、未执行用户项目命令、未终止用户进程，也未调用真实模型。
- 覆盖确认批准/拒绝/无确认界面、完整参数和根展示、读后带版本编辑、外部修改冲突、精确替换多匹配、原子替换失败保留原文件/清理临时文件、路径穿越/根外/Junction/硬链接拒绝、编码/二进制/体积限制、搜索和截断合法 JSON、并发会话上下文隔离。
- 覆盖真实命令中文输出与 cwd/退出码、前台超时、外层取消、后台状态与停止、同会话后续查询及完整身份隔离、4 进程上限、环境 Key 不直接继承、输出排空和有限缓冲；创建真实孙代进程，证明期限后不能继续写迟到文件；Runtime 退出确实回收后台进程。打包模式缺外部 Python 时受控失败，防止把后端 exe 当解释器递归启动。
- 流式真实 Runtime + SQLite 验证模型请求→等待确认→批准创建 hello 文本→Tool Result→最终正文，检查历史四条消息配对和 run_steps completed；拒绝不创建文件并留下失败工具结束事件。没有将 Fake 预设回答当作真实模型能力验收。
- 完整 npm run build 通过，含 Renderer 和主进程；全量 Renderer tsc 仍报原有 ChannelsPage 图标 size 类型及重复 user_seq，不在本任务中扩展修复，也没有宣称全仓类型通过。Python compileall 和 git diff --check 通过。原字体、Browserslist、bundle 大小提示保留。
- 实际发现并修复：后台刚创建即取消时监控 finally 可能尚未进入，必须同步兜底；TerminateJobObject 返回不等于全部后代句柄立即释放，需等待活动成员退出；locked_path 把 ToolHandlerError（ValueError 子类）统一转换丢掉冲突说明；Windows CRLF 的测试应核验语义而非强制改变文件换行；Fake 流预设需要独立 stream_outcomes 且正文增量与 completed 一致，不能只塞非流式预设。
- 更新既有默认目录断言到实际 10 项，保留原 Agent Loop 消息顺序和用量断言；未通过删掉失败场景掩盖业务问题。所有难点均有系统资源或生产入口证据，未测性能改善百分比。

### 岗位要求关联与实践证据

- 工具调用与执行管控：对应 XM-职责1/6、DYQ-职责2～3、TX-职责1/要求2。证据是统一 Schema/参数校验、workspace scope、完整参数一次性确认、handler 前 executing 持久化、etag 与原子写、真实命令取消/后代回收及 Tool Result 回交模型。不是“模型直接调用本地 Python”，而是运行时按模型请求执行。
- Agent 核心闭环：对应 XM-职责1、DYG-职责1/4、DYQ-职责2、TX-职责1。生产流式链路展示模型请求、本地批准执行、记录和下一轮正文；Fake 用于确定性流程测试，真实模型任务选择质量还没有验收。
- Session/隔离与运行调度：对应 XM-职责1～2/要求3、DYG-职责2、DYQ-职责2、TX-职责1。上下文使用不可变根快照和协程局部身份，进程按完整会话与根归属，后续 Run 可查询但不能跨身份；后台留存与失败取消/Runtime 资源释放分工明确。当前无容器/OS 强隔离或线上多租户经历。
- 稳定性与可观测性：对应 XM-职责6～7、DYQ-职责2～3、TX-职责3。中文日志包含文件/函数、Run、内部进程 ID、状态/退出码；统一步骤记录、输出/扫描预算、非零/超时失败、保留原文和副作用去重沿用。没有把本机测试结果写成线上可用性或延迟指标。
- Python/TypeScript 工程与开源复盘：对应 XM-要求2/4/6、DYQ-要求2～4、DYG-职责4、TX-要求1/5～6。实际自主实现后端工具与 Job 生命周期、扩展既有复制桌面的确认 UI；对照 CowAgent 后选择不继承模型密钥、保守文本读写、命令明确权限。能够复现的面试要点是“取消协程不等于杀进程”“原子写不等于外部编辑事务”“工作目录不等于沙箱”“后台启动结果不等于任务完成”。

### 难点评分与剩余事项

整体难度：**9/10**。主要难点是命令树和异步任务的生命周期衔接：通过执行门闩保证 Windows 后代归属，在监控未进入时仍能回收，等 Job 活动成员归零再释放目录；同时处理前台 wait、后台跨 Run 查询和 Runtime 退出。第二处是副作用与确认/记录的一致性：完整参数绑定确认、执行前落库、文件 etag+原子发布与恢复去重连接。第三处是多层预算与编码：管道持续排空但有限缓存，UTF-8 半字符不能误判编码，序列化后裁剪确保结构结果不轻易损坏。

- 待重启后端与桌面后实际点击确认框、真实模型完成“读取项目→改端口→构建”联调；本次没有强制重启用户正在调试的进程。
- POSIX Bash/进程组、打包应用/外部 Python、ACL/扩展属性保留尚未实测。主动脱离 POSIX 进程组、同权限恶意进程、命令文件系统隔离和副作用回滚不作保证。
- Word/PDF/Excel 等格式依赖真正库和脚本；没有新增专用文档生成器或自动安装依赖。网页搜索/浏览器与多模态留 P06-05；产物索引/下载和并行留 P06-06；P05 产品专项和既有 Renderer 类型基线继续保留。

## 2026-11-25：P06-04 联调——模型沿用旧历史中的两工具能力说明

### 问题与实际完成内容

- 用户截图中请求读取工作区 test.txt，模型连续自称只有 calculator/current_time。只读查询当前 127.0.0.1:9876 的 health/tools，实际后端健康且目录已有 10 项，包含 read_file/write_file；核对对应会话，历史确有多次“没有读取能力”的旧回复。该次 Run 的工作区已关联目标项目，且没有对应 read_file Tool Result，不能将文字拒绝误诊为实际路径或权限检查失败。
- 通过后端启动时间与对应 Run 时间核对，不能简单归因为“磁盘代码更新但后端未启动”；工具名称目录存在不代表模型一定会调用，本项处理能力判断提示不足。没有删除历史、清空用户上下文、绕过确认或把模型文字当工具事实。
- PromptContextBuilder 增加每轮实时工具名称列表，说明历史回复和摘要中的能力陈述可能过期，必须依据当前独立 Schema。仅在 read_file 确实提供时，对明确读取请求要求先提交工具，再以真实结果回答；不允许未尝试就说没有工具或让用户粘贴内容。无工具、用户禁止工具或运行时拒绝时保留原边界，不使用全局 required tool_choice。
- 新增含合成旧历史和旧摘要的回归，验证历史原文仍保留、当前系统提示正确，实际 Chat Completions 请求 tools 完整包含 10 项；空工具上下文不虚称 read_file。针对模型遵循问题，测试能证明构造的输入，不能证明真实模型每次服从。

### 文件、验证和限制

- 修改 yanagent/context.py、tests/test_file_command_tools.py，并同步 P06-04 说明、需求、路线图和本记录。专项 24 项通过，全量 323 项离线回归通过；Python 编译、差异检查通过。此次不改桌面代码，沿用上一轮完整构建结果，不宣称新增真实点击验证。
- 外部模型完整历史重放诊断被自动审批拒绝：原因是会向外部配置端点发送私人会话、工作区及元数据，缺少针对这份具体发送的明确授权。请求未执行，没有改用其他工具或通道重放；继续用合成旧历史进行本地验证。用户会话、文件和进程保持原状，没有真实模型新响应作为修复证据。
- 待用户重启 Python 后端加载新 Prompt，再在桌面重新发送读取请求复验。当前 9876 目录实际已有 read_file；若桌面连接其他端口或模型仍错误拒绝，需按实际当前请求清单/工具结果继续定位，不能保证 Prompt 改动消除所有模型误判。

### 岗位关联与难点

- 对应 TARGET_ROLES.md 的模型与 Prompt 接入（DYG-要求2～3、TX-要求4、XM-职责7）、统一工具协议与执行管控（XM-职责1/6、DYQ-职责2～3、TX-职责1）及稳定性/复盘条款。实现证据是实时能力与历史数据的区分、旧历史保留和实际 HTTP tools 字段验证；没有将 Prompt 测试写成模型效果评测或线上成功率。
- 难度 **5/10**：需要区分实际注册表、发出的 Schema、历史中的模型自述及运行时权限错误四层事实。修复选用实时能力提示，保留历史与权限边界；不能通过删记录、自动批准或全局强制某个工具来掩盖模型错误，也不把目录检查等同真实文件读取成功。

## 2026-11-25：P06-04 再次联调——真实重放确认旧上下文触发错误拒绝

### 现象、排查和结论

- 用户再次反馈重启后仍声称只有两个工具。核对当前后端确已重启，截图对应 Run 在重启之后生成；实际目录 10 项，全局及会话模型同为 openai-compatible/deepseek-flash。前一次提示词修正未解决这条旧会话，不能继续归因为用户未重启或路径未授权。
- 沿 ChatContext→AgentLoop→stream_model_turn→Provider._payload→传输链检查工具参数，无静态丢失分支。做 4 次真实模型纯合成对照：无历史/合成旧能力陈述的非流式，以及无历史/8 轮合成重复旧能力陈述的流式，都得到 read_file 请求。示例数据均为人工 demo.txt 与虚构身份/根，不含私人历史，也没有执行返回工具。
- 对完整旧会话重放，先通过异步问题明确说明外发聊天历史和工作区路径的范围及前次自动审批拒绝原因，用户回复“同意这一次重放”。在此授权后只做 1 次流式重放，数据库始终只读，不写用户会话，不执行工具。
- 发送前核对真实 payload 含 10 项工具、28 条消息、新实时工具能力规则；模型仍返回无 ToolCall 的两工具拒绝。证明是这个具体旧上下文触发模型的错误能力判断；不能把输出当作实际目录，也不能把该轮判为 read_file 权限检查失败，因为工具根本没有被请求。尚未对某条正文或某段协议推理做因果消融，不将其归结为某个单独字段。
- 本机只统计历史协议推理字段长度和工具词标记，不回显内容。查询 DeepSeek 官方 Thinking Mode 当前规则，工具模式要求完整回传 reasoning_content，因此没有擅自丢弃原生状态以规避；没有把旧版行为当作当前协议。

### 实际交付、验证与限制

- 本次新增 docs/P06_04_FILE_COMMAND_TOOLS.md 联调证据及本记录；保留上一轮代码和测试，没有新增推测性强制 ToolCall、重复外发或自动清空用户数据的补丁。
- 核对 ContextUsagePopover 的上下文圆环“清除”按钮、ChatPage/store/clear_context 链路：只设置模型输入边界并清除摘要，保留历史展示和工作区元数据。提供用户手动选择该入口或新建会话的恢复方法，未替用户执行清空。
- 新增证据为 4 次真实合成模型调用和 1 次用户明确授权的原会话重放；均仅检查模型回复。没有实际读取目标 test.txt，也没有完成用户桌面清空后的点击复验。原 323 项离线测试/构建仍为前次结果，本次文档诊断不重复宣称新增全量测试。

### 岗位映射与难点

- 对应 TARGET_ROLES.md 模型/Prompt 接入（DYG-要求2～3、TX-要求4、XM-职责7）、工具协议（XM-职责1/3、DYQ-职责3）、上下文与隔离（XM-职责1～2、DYG-职责2）和稳定性复盘条款。实践证据是将“注册清单”“实际 HTTP payload”“模型输出”和“工具执行结果”区分，对照合成输入及授权的真实故障输入，而非把单元测试通过当作用户问题解决。
- 难度 **6/10**：轻量合成案例无法复现，必须在明确授权后用原故障上下文确认；同时不能为了快速修复而破坏工具推理原序回传或自动清掉用户模型记忆。面试可复述输入已正确而模型仍会拒绝的事实，以及历史展示与模型上下文边界分离的恢复取舍。剩余差距是更细粒度的因果定位和用户恢复后的真实文件读取验证。

## 2026-11-25：P06-05 网页与多模态

### 需求与实际完成

- 用户要求开始 P06-05，并希望能查询今日金价等实时信息。实现 Bing RSS/Tavily 搜索、网页正文提取、独立浏览器会话、受确认下载，以及桌面图片/文档附件和语音入口。默认工具由 10 增至 14，沿用原 Agent Loop、权限确认、Tool Result 和执行步骤。
- 新增 SafeHttp：只允许公网 HTTP(S) 标准端口，解析所有地址后拒绝公私混合/本机/私网/组播/保留地址，固定验证后的 IP 发请求，TLS 仍核验域名；逐跳验证有限重定向，跨主机/协议不转发 Cookie/Authorization，认证 POST 不自动跳转。读取有字节/总时间限制，不用系统代理重新解析。取消关闭活动连接，并在 DNS 返回后阻止已取消请求新建连接；没有声称能强行取消 OS DNS 系统调用。
- 搜索统一来源标题、URL、摘要、发布时间和抓取时间。Tavily 使用独立 Key 和显式时间筛选；默认 Bing RSS 无 Key，但不保证相关性、时效或时间筛选。系统提示要求实时信息先查再读来源，核对时间、品种、单位并提供链接；抓取时间不冒充报价更新时间，失败不补造价格。
- 网页提取解析 HTML/文本标题、正文、链接，忽略脚本样式，支持声明编码和有限回退。下载先经过工具确认，再拉取最多 8 MiB 到工作区新路径，独占临时文件原子新建，禁止覆盖/越界，不自动执行文件。
- 浏览器采用 Playwright，Windows 默认使用本机 Edge，无个人 profile。按完整 user/agent/session/workspace 隔离 Cookie 和页面，支持 open/read/close；全部 HTTP 资源由 SafeHttp 代取，顶层 file/data/凭据 URL 提前拒绝，阻断写请求、Service Worker、WebSocket、Worker、WebRTC/WebTransport，限制 8 会话、每会话两分钟/64 请求/8 MiB 资源。失败/取消、显式关闭、期限及 Runtime 退出释放浏览器和驱动，成功 Run 可短期复用。没有宣称完整浏览器交互、个人登录接管或 OS 沙箱。
- 附件改为用户选取字节的受限 JSON 上传，后端不按客户端任意绝对路径导入。图片用 Pillow 校验、限制像素、缩放并去元数据后规范化；UTF-8、PDF 前 10 页文本及 DOCX 正文提取为文件块。扫描 PDF 无文字明确失败；无 Excel/PPT/OCR 或任意二进制理解。工作区引用复用根/句柄边界，附件按身份/会话哈希保存并绑定当时工作区。
- 统一 text/image/file 块放在受严格校验的 Message.metadata.content_blocks，复用既有 SQLite JSON 持久化，不改旧 Schema。OpenAI 兼容转换 image_url，Claude 转 base64 image，Gemini 转 inlineData；文本保留文件来源/截断信息。预算计入提取内容和每图暂定 4096 Token 工程估算，不声称真实计费精度。上下文日志隐藏图片数据及预览凭证。
- 单附件最大 8 MiB，一次最多 4 项；每图最终最多 2 MiB，块总量另限 6 MiB；会话最多 64 附件记录。单文件预览 HMAC 绑定会话/根/ID/期限/本进程，nosniff/CSP/no-store，历史返回重新签发链接。界面历史返回附件引用而非 Base64，换根或跨会话不挪用。
- 新“联网与多模态”设置管理搜索源、浏览器、独立视觉路由、独立语音地址/Key/模型/音色；掩码往返保留密钥，展示和 repr 不泄密。含图片时可以选指定视觉模型及其供应商凭据，普通聊天模型不被永久改动。
- 麦克风调用兼容 ASR multipart 接口，识别文字回填供用户检查；回答新增“朗读回答”，调用兼容 TTS JSON 接口并播放真实返回音频，长文本按钮明确标注前 4000 字符。语音 Key 独立，未配置时明确提示，不偷用聊天 Key。不包括实时双向语音、克隆音色或直接把音频文件作为聊天图片/文本块。
- 安装项目虚拟环境 Playwright 1.65.2、pypdf 6.21.4、Pillow 12.3.0，并在 pyproject 声明范围；未修改系统 Python，未下载完整 Chromium（使用现有 Edge）。更新需求/路线图到 v1.22，下一项 P06-06；新增专项说明与参考能力矩阵。

### 文件与参考取舍

- 新增 yanagent/network.py、tools/web.py、media.py、content_blocks.py、tests/test_web_multimodal.py、docs/P06_05_WEB_MULTIMODAL.md；桌面新增 WebSettings.tsx、SpeechPlayer.tsx。
- 修改 app.py、chat.py、contracts.py、context.py、debug_log.py、config/settings.py、errors.py、models/openai_compatible.py/native.py/settings.py、runtime/streaming.py、sessions/desktop.py；前端修改 api/client.ts、MessageBubble.tsx、BasicSettings.tsx；更新 pyproject、既有工具目录断言、需求/路线图和本记录。
- 只读参考 CowAgentByYan HEAD 1fa66340 的 web_search/web_fetch、浏览器/下载及复制桌面入口；不复制自动密钥回退或任意本机路径上传。核对 Tavily Search、Playwright 网络拦截、Claude Vision、Gemini 图片输入官方文档。优先统一有限协议、显式配置和失败关闭，不将 9 个搜索商或参考项目全部模型能力写成已接入。

### 验证与实际难点

- 新增 25 项专项、全量 348 项离线测试通过；最终全量耗时 47.606 秒为本机测试运行时间，不代表性能提升。完整 npm run build 通过；Renderer 全量 tsc 仍仅为原有 ChannelsPage 图标 size 类型和重复 user_seq，未宣称全仓类型检查通过。Python compileall 与差异检查通过。
- 用实际本机 HTTP 检验慢速响应取消、服务端感知断连、私网跳转和超限读取拒绝；生产解析规则覆盖 IPv6/凭据/混合 DNS。真实 Edge 执行夹具 JavaScript 并读取动态 DOM，检查 Cookie、关闭后会话与期限资源清理。网络字节夹具注入仅用于测试，不放宽生产私网策略。
- 实际生成 PNG、含文本 PDF、DOCX、UTF-8 文件，验证解析/空扫描 PDF 拒绝、上传/预览、签名篡改/过期/换根/跨会话拒绝、三供应商图片请求、视觉凭据隔离、普通/流式附件快照及历史。语音使用字节夹具检查 ASR multipart、TTS JSON/音频保存、独立认证与缺 Key 提示，未实际调用收费语音服务。
- 真实公网请求：Python 官网提取成功；Bing RSS 短查询“今日金价”返回报价网站，长中文组合检索曾返回不相关城市结果。实际观察到搜索源质量差异，保留可配置 Tavily 和来源核验提示，不把一次能联网写成金价准确率或实时行情 SLA。
- 当前已配置兼容 DeepSeek 对人工纯红图回答“红色”；临时新会话只注册两个只读网络工具，模型第一轮请求两个 web_fetch，实际读官网/文档，第二轮给出带来源答案。未使用私人历史、用户图片或项目文件，未生成投资建议，也未修改用户原会话。
- 具体修复：语音 ToolHandlerError 是 ValueError 子类，错误捕获顺序初版吞掉可操作说明，改为先处理受控错误；浏览器顶层 file URL 不能只靠 HTTP route 防护，增加导航前校验；内部代取跨域重定向应让浏览器再导航，防止正文与同源/来源 URL 错位；取消在 DNS 之后再次检查；默认普通搜索不强加一天过滤；调试日志不输出 Base64 和签名预览 token。

### 岗位要求关联与实践证据

- 统一协议/模型接入：XM-职责1/3/7、DYG-要求2～3、DYQ-职责3、TX-职责1/要求4。具体证据是受校验内容块、三类图片协议、原生推理状态保持、独立视觉凭据和真实单图识别；不是模型训练或所有厂商账号验收。
- 工具执行与 Agent 闭环：XM-职责1/6、DYG-职责1/4、DYQ-职责2～3、TX-职责1/要求2。四个新工具经既有 Schema/作用域/确认/结果记录，真实两轮网络闭环、下载拒绝无副作用，后台浏览器可回收。搜索来源数据不提升为系统指令，未将网页恶意提示等同可信用户授权。
- 上下文/隔离与稳定性：XM-职责1～2/6～7/要求3、DYG-职责2、DYQ-职责2～3、TX-职责3。证据是完整身份浏览器/附件边界、哈希目录、HMAC、DNS 固定与逐跳检查、取消关闭 socket、有限资源和日志脱敏；没有多租户上线或完整网络/浏览器沙箱经历。
- Python/TypeScript 工程及开源复盘：XM-要求2/4/6、DYQ-要求2～4、DYG-职责4、TX-要求1/5～6。自主实现后端网络/附件/媒体适配并改复制桌面的真实上传、设置与播放器，测试系统资源与协议，而不把 UI 复制算成原创产品设计。没有成本下降或召回率提升的测量结论。
- 面试可讲事实：只校验域名后再解析会有 DNS 时间窗口；HTTP 取消要关闭底层连接；浏览器导航和资源请求要同一边界；数据 URI 不应进入日志；工具运输支持图片不等于每个模型支持图片；搜索抓取时间不等于行情更新时间；附件展示与模型输入可以共享持久化引用但须独立控制暴露内容。

### 难点评分与剩余范围

整体难度 **9/10**。主要难点是网络/浏览器真实 IO 的边界和生命周期：固定 IP 保留 TLS 主机验证、逐跳凭据处理、读取期间取消、浏览器 route 统一代取及跨域同源语义、空闲任务回收。第二处是附件从前端字节→规范化/提取→内部契约→三供应商→历史/预算的全过程，兼顾安全引用和不泄露 Base64。第三处是工程验证与模型效果分开：能构造请求不等于能看图、能返回 RSS 不等于找到相关实时信息，因此用实际红图、Edge、HTTP、网络闭环补证据，并如实标注未验账号。

- 还需重启后端及桌面，实际点击新设置、图片上传、麦克风和朗读播放器；Tavily 与语音没有 Key，当前仅协议/失败路径验证。其他模型账号、POSIX 浏览器和打包分发未实测。
- 浏览器不支持个人登录接管、表单提交或任意脚本工具；无扫描 OCR、Excel/PPT 原生解析、图片生成、视频、实时双向语音或 Embedding。矩阵中明确不可用，未用占位成功充数。
- 附件清理/产物索引和发送/下载/预览整合留 P06-06；排队任务崩溃后的完整附件恢复仍需专项验收。P05 产品验收和已有前端类型基线继续保留。

## 2026-12-14：Windows 双击启动外部调试桌面

### 需求与实际完成

- 用户确认调试流程为先在 PyCharm 启动 YanAgent Backend Debug，再在 desktop 执行 npm run dev:external，希望用 BAT 替代手动切目录和输入命令。
- 新增根目录 start-debug.bat：以自身路径定位 desktop，检查 Node/npm 和 Electron/Vite 依赖，沿用 YANAGENT_EXTERNAL_BACKEND_PORT（默认 9876），调用原有 dev:external 构建并启动桌面，失败或退出后保留控制台供查看日志。使用 call npm.cmd 使 npm 结束后仍能处理退出码，禁用延迟展开避免路径中感叹号被解释，UTF-8/CRLF 保证 Windows 中文输出和批处理读取。
- 新增 scripts/debug-desktop-check.mjs：只查询本机 /api/health，校验 name/status；非法端口和其他服务明确拒绝，连接失败/三秒未响应只提示。断点可能暂停后端线程，因此正常启动路径不会因一次探测超时启动第二个后端、结束调试进程或触发恢复。提供 --check 只验证、不启动桌面、不交互暂停的入口。
- 后端 Debug 仍由 PyCharm 启动和管理；BAT 不把普通 python app.py 冒充 IDE 断点调试，不自动安装依赖，不结束已有进程。README 补充双击方式、自定义端口和仅检查模式，阶段仍是下一项 P06-06。

### 文件与验证

- 新增 start-debug.bat、scripts/debug-desktop-check.mjs；修改 README.md 和本记录。
- node --check 与 git diff --check 通过。用临时本机 HTTP 夹具人工烟测：正确 YanAgent 返回 0、其他服务返回 3、非法端口返回 2；未连接外部网络或模型。
- 从项目以外目录通过 cmd.exe 执行绝对路径 BAT --check，成功定位依赖并运行辅助检查，当前后端未响应，返回 1，符合仅检查模式定义；中文输出正常。未真正启动 Electron 或重启用户后端，不把检查模式表述成 GUI 点击验收。
- 本项为可逆开发启动辅助，未新增自动化测试或重复整个业务回归；桌面构建仍交给原 npm 脚本。

### 岗位关联与难点评分

- 对应 TARGET_ROLES.md 的可用性/可观测性（XM-职责6～7、DYQ-职责2～3、TX-职责3）和工程/复盘条款（XM-要求2/6、DYQ-要求2、TX-要求1/5～6）。实践证据是可定位的启动错误、明确退出码、路径无关启动及保留 IDE 调试生命周期，不扩写成生产部署、沙箱或性能优化经历。
- 难度 **3/10**：关键是 Windows npm.cmd 的调用/退出码、路径引用与中文编码，以及不能把断点造成的健康无响应误判为需要重建后端。通过独立只读预检、三秒期限、错误窗口保留和 --check 烟测解决。剩余验证为用户实际双击启动桌面；后端断点仍需用户先在 PyCharm 点击 Debug。

## 2026-12-14：增加 PyCharm Run 与 Debug 两个双击启动入口

### 需求与实际完成

- 用户进一步要求把手动点击后端 Run/Debug 也放入脚本，提供两个独立 BAT。此次替代上一条记录中“仍需手动点击 Debug”的使用方式，不推进 P06-06。
- 根目录新增 start-run.bat，更新 start-debug.bat，共用 scripts/start-pycharm-desktop.ps1。Run 发送 Shift+F10，Debug 发送 Shift+F9，后端由真实 PyCharm 运行/调试配置启动，再调用原 npm run dev:external 启动桌面。普通运行没有 PyCharm 断点调试器，调试仍支持 IDE 断点。
- 使用前保留 PyCharm 的 YanAgent 项目窗口，顶部选中 YanAgent Backend Debug。先检查 Node/npm、桌面依赖、合法端口以及 .idea/workspace.xml 中已保存的配置名与 app.py；窗口按 PyCharm 进程和 YanAgent 项目标题同时定位，处理同一 IDE 进程中多个项目窗口的情况，发送前两次检查前台窗口。脚本不自动打开 IDE、不改运行配置、不结束已有后端。
- 端口已监听时拒绝重复启动，需先在 IDE 停止原后端再切换模式。触发后最多等待约 20 秒监听；Debug 未监听或健康接口停在断点时仅提示并允许启动桌面，不触发超时杀进程或健康恢复；Run 没有正常后端则报错。发现当前项目的 Electron 进程时沿用已有桌面。自定义端口需要同时设置外部桌面端口与 IDE 的 YAN_WEB_PORT。
- 两个入口均保留 --check，只验证环境/磁盘配置/健康接口，不发送快捷键、不启动程序；普通双击结束后保留窗口供查错。BAT 为 UTF-8/CRLF，PowerShell 带 UTF-8 BOM，兼容 Windows PowerShell 5.1 中文解析；未修改系统执行策略持久设置。

### 涉及文件与验证结果

- 新增 start-run.bat、scripts/start-pycharm-desktop.ps1；修改 start-debug.bat、README.md 和本记录；沿用 scripts/debug-desktop-check.mjs。
- PowerShell AST 语法解析、内嵌 C# 编译及 Node 语法检查通过；C# 验证仅编译，未从 PowerShell 调用窗口控制。两种 BAT 从项目以外目录执行 --check，均正确找到依赖、配置和对应模式；本机 9876 健康接口当时未连接，均返回 1，符合检查模式定义。非法端口 65536 在任何启动动作前被拒绝。git diff --check 通过。
- 通过 computer-use 只核对 PyCharm 的 YanAgent 窗口及当前顶部配置名；另一 VideoTextureProjection 项目窗口也在同一 IDE 下，验证了不能只按进程激活的设计依据。GUI 未完成 Run/Debug 启动操作，未将静态编译和 --check 表述为两种模式的端到端启动验收。
- 尚需实际双击两个 BAT 分别验收启动和断点。依赖 PyCharm 默认 Windows 键位和已保存的选中配置；运行配置快照不是实时 IDE 状态证明，启动时不要切换配置或窗口。IDE 未打开、配置不匹配、激活失败时给出中文错误，不退化成普通 Python 冒充调试。

### 岗位要求关联与难点评分

- 对应 XM-职责6～7、DYQ-职责3、TX-职责3 的开发可用性/调试支持，以及 XM-要求2/6、DYQ-要求2、TX-要求1/5～6 的 Windows/Python/TypeScript 工程流程关联。实践证据是两个模式共享预检、保留真实 IDE 调试器、项目窗口/端口防串用、明确日志与退出码；属于个人项目开发辅助，不等于生产部署或业务效果验证。
- 难度 **5/10**：重点是 PyCharm 单进程多窗口无法仅靠 PID 判断项目、前台焦点变化会使快捷键误投，以及断点暂停不等于启动失败。实现采用项目标题与进程交叉定位、发送前核对前台窗口、TCP 监听与 HTTP 健康检查分开处理，并让 Debug 等待结束后继续保留调试进程。面试可讲设计取舍是显式依赖 IDE 键位/配置，避免声称存在通用的 PyCharm 调试 CLI；剩余差距是两个入口的完整 GUI 启动验收和自定义键位适配。

## 2026-12-14：修复双击启动脚本的 PowerShell 类型兼容问题

- 需求：用户双击 Run 后报 Unable to find type [uint]，后端尚未启动。
- 实际修复：scripts/start-pycharm-desktop.ps1 中 PowerShell 侧的进程 ID 数组转换由 [uint[]] 改为 [System.UInt32[]]。内嵌 C# 的 uint 是合法 C# 关键字，保留原声明。Run 与 Debug 共用此文件，因此同时修复两个入口。保持 UTF-8 BOM，未修改系统设置。
- 验证补强：此前 --check 在窗口定位前退出，语法解析及 C# 编译都无法覆盖 PowerShell 运行时类型解析。现将只检查分支移到窗口枚举成功之后，仍不激活窗口、不发送快捷键或启动后端/桌面；README 同步说明此只读检查范围。
- 实际证据：本机 powershell.exe 5.1.26100.10248 确认 [uint[]] 报同样错误，而 System.UInt32[] 正常转换。两个 BAT 在受限环境执行 --check 已跨过类型转换，但无法看到交互桌面窗口；随后在实际 Windows 桌面执行 Run --check，成功定位唯一的 YanAgent PyCharm 窗口。健康接口当时未运行，返回 1 符合检查定义，不写成后端启动成功。git diff --check 通过；本次未触发 Run/Debug 或完整 Electron 启动。
- 涉及文件：scripts/start-pycharm-desktop.ps1、README.md、workProcess.md。尚需用户实际双击验证后续启动和断点。
- 岗位要求关联与实践证据：对应 XM-职责6～7、DYQ-职责3、TX-职责3 的调试可用性和工程验证部分。具体实践是区分 PowerShell 类型名称与 C# 关键字，并把真实运行路径中的只读窗口枚举纳入预检；取舍是检查需要打开 IDE，但不改变用户窗口焦点。可用于面试说明“语法/编译通过不代表宿主脚本运行时类型转换通过”，不扩写成生产稳定性或性能成果。
- 难度 **2/10**：修复本身是一处显式 .NET 类型替换；关键遗漏在于旧预检没有覆盖报错分支，已通过移动预检位置并在 Windows PowerShell 5.1 真实执行补足证据。

## 2026-12-14：P06-06 产物索引、当前聊天发送、版本快照与保守工具并行

### 需求与实际完成

- 用户已确认前一启动脚本修复可用，并明确要求开始 P06-06：产物索引、发送、下载和预览；仅允许可并行且无依赖工具并发执行；文件写入冲突可检测。本次未启动 P07，也未修改或停止用户当前运行的后端/桌面。
- 新增 ArtifactService 和 SQLite Schema v5 的 artifacts/artifact_links，按可信 user/agent/session、授权工作区根、源路径、SHA-256 及 Run/调用/用户序号记录。v4 自动向前迁移，旧 Session/Run 保留。源文件复制到独立应用数据目录的有限不可变快照，旧卡片保持当时字节，避免源文件修改或删除后历史悄悄变成其他版本；同版本去重，同一 Run 的同一路径卡片展示最后一次发送版本。
- write_file、edit_file、download_file 成功后自动收录。新增 send_file：读取当前授权工作区现有文件，向当前聊天发布卡片，供用户预览/下载，不向外部渠道发消息、不修改源文件。索引/快照幂等，作为只读操作保留至多三次受控重复机会，不声明 parallel_safe；这样同一 Run 更新文件后仍可以再发送新版本。默认生产工具从 14 增为 15。
- 产物收录再次核对可信工具身份和执行时工作区，使用固定句柄读取，核验大小、修改时间及输出散列。拒绝链接/硬链接/重解析点、特殊文件、根外路径和超限内容；单文件 8 MiB，空文件可下载，每会话 128 条版本/128 MiB，未索引的磁盘遗留快照也计入限制。收录失败不把已经成功的源文件写入改报失败，避免重复副作用。
- 接通带桌面凭证的产物列表/检索/类型过滤/分页及加入、显示名、置顶、移除。SQL 在数据库内筛选并 LIMIT/OFFSET，避免先载入全部索引。移除仅隐藏索引，不删除文件或旧聊天快照；不自动释放历史版本配额。
- 预览/下载 URL 使用单文件 HMAC，绑定身份、会话、根、版本、用途和一小时期限。换根、会话删除、后端重启换密钥、过期/篡改签名或快照字节变化均拒绝。HTTP 下载返回 attachment 和 UTF-8 文件名，预览有 nosniff/CSP/no-store/no-referrer；图片先验证实际格式，HTML 为隔离静态预览，不运行脚本或提交表单。Office/未知文件只下载，不伪称已解析或编辑文档。
- 流式发送 artifact 事件，普通响应和历史补齐卡片并刷新签名；前端复用现有 FileCard/ArtifactsPage/预览/下载界面。同一路径新版本更新聊天及自动预览队列，产物页外部打开优先用快照链接，避免打开已变更的同名源文件。HTTP 访问日志只记录方法/路由/状态，流程日志隐藏带签名 raw_url。
- 新增相邻工具分组器：只有 parallel_safe、read_only、低风险、不自带确认且无调用 ID/依赖标记的独立调用可进入同组。默认启用计算器、时间、有限文件读取/列目录/搜索和网络搜索/读取；变更工具、命令、下载、浏览器、发送文件及未知工具保持屏障，不跨越预执行。同指纹拆组，依赖上次结果的调用留下一模型轮，不提供通用 DAG 或占位符解析。
- 硬上限四个在途工具，并受连续失败剩余次数约束；ask 模式串行确认。保留每工具权限、Schema、超时、执行状态、指纹去重和总期限；并行组共享剩余结果预算，结果按模型原序配对保存，单工具耗时独立记录，取消传播到所有子任务并等待清理。失败熔断后不启动后续变更。
- 复用既有 FILE_LOCK/etag/保存前复核及原子发布，以 FileWriteConflictError/file_write_conflict 明确旧版本和同名创建冲突。不同会话或线程拿同一旧 etag 竞争时只有一个能成功。任意外部 Shell/其他进程的文件副作用仍受原边界限制，不描述成跨进程原子 CAS 或操作系统沙箱。

### 文件与验证证据

- 新增 yanagent/artifacts.py、yanagent/runtime/parallel.py、tests/test_artifacts_parallel.py、scripts/smoke-artifacts-renderer.py、docs/P06_06_ARTIFACTS_PARALLEL.md；修改数据库迁移、工具管理/执行上下文/文件与网页定义、AgentLoop、聊天/流式/事件、HTTP 与流程日志、桌面 API/卡片/自动预览队列、旧迁移/工具目录测试、README、需求/路线及忽略规则。本次保留之前未提交的 BAT 启动相关改动。
- 新增 **31 项专项**，最终全量 **379 项离线测试通过**，本机最终全量耗时 **53.429 秒**，仅为实测运行时间，不宣称性能提升。真实 Windows 硬链接/Junction、两个线程同版本写入、真实回环 HTTP、原 Schema 迁移/权限/流式/恢复/附件等旧测试全部通过。
- 并行用 asyncio 事件和 HTTP 服务线程屏障证明两个调用实际重叠，不以“速度变快”代替证据；八个慢调用观测最高四个在途。验证写屏障/显式依赖标记/未声明或可写工具串行、重复指纹上限、拒绝权限不进入 handler、ask 不并发确认、连续失败阻止后续写入、总期限/取消清理全部兄弟任务，以及两份大输出共享预算后实际下一轮模型上下文仍在窗口内。
- 产物验证真实写入后收录、拒绝确认无文件/无索引、收录失败不谎报源写入失败、空文件和含 CR/LF/0x1a/零字节的下载逐字节一致、旧快照与改写/删除源文件隔离、去重/同一 Run 最后版本、当前聊天发送/更新后再发送、身份/根/会话删除/签名用途/期限/换密钥/篡改拒绝、列表分页与元数据操作不删原文件、v4 升级保留旧会话。
- 使用真实 HTTP 验证桌面凭证、中文 Content-Disposition、签名预览/下载、安全响应头、SSE 产物事件和历史重签链接、访问日志不含签名。Fake Provider 完成发送工具→本地快照→第二轮回答，未调用收费模型或读取用户项目文件。
- **完整 npm run build 通过**。在独立临时 Edge 中加载最终 Renderer 构建，实际点击产物列表→HTML 预览→置顶→改显示名→中文文件名下载；下载字节等于源文件，HTML 内人工脚本没有执行。只用临时人工报告、本机后端和受限 IPC 替身，不接入用户原会话；不把 Renderer 实测说成 Electron 主进程或安装包验收。
- Renderer 全量 tsc 仍仅报告已有 ChannelsPage 图标 size 类型和 types.ts 重复 user_seq；未改无关类型基线，也未把 Vite 构建说成全仓类型检查通过。Python compileall 和 git diff --check 作为收尾校验。

### 实际问题、取舍与难点评分

- 难度 **8/10**。难点一是产物版本、来源和授权同时稳定：直接存活路径会让历史内容被后续覆盖，直接保存签名 URL 又会在重启后失效。采用不可变快照、数据库来源关联、按当前身份/根重签链接；索引可隐藏但旧会话版本不隐式丢失，配额及后续清理边界明确。
- 难点二是并行后不能破坏已有保护。若一次预取所有可并行工具，会越过中间的写操作；若各工具使用全部上下文预算，则组内结果合计越界；若 ask 也并发，则确认界面可能同时挂多个请求。通过相邻小组、变更屏障、共享预算、熔断余量、ask 串行和统一取消收敛解决，持久化结果仍按原顺序。
- 实际踩坑：Windows 受限运行环境禁止创建测试硬链接，默认沙箱临时目录又过长影响快照创建；测试目录改为项目内独立临时目录，硬链接/Edge/回环验收在受审核的本机测试环境执行，不放宽生产路径校验。真实 Renderer 首次加载暴露凭证跨域模式问题，桌面实际用请求头认证却带 credentials=include；调整桌面请求为 omit，浏览器模式保留原 Cookie 行为，随后实际点击通过。
- 对模型/工具去重语义做了区分：send_file 复制已有文件到当前聊天且索引幂等，不等同重新执行外部写入；允许受控再次发送，才能展示一次 Run 后续生成的新版本。源文件写入仍禁止盲目重试。
- 只读参考 CowAgentByYan HEAD 1fa66340 的产物 API、agent_stream 并行分发和既有桌面组件。保留其目录/卡片设计关联，自主实现快照索引、签名、asyncio 小组及取消；没有复制跨屏障预取全部工具、任意本机路径发送或无界线程池行为。

### 岗位要求关联与实践证据

- Agent 闭环/工具编排：XM-职责1/6、DYG-职责1/4、DYQ-职责2～3、TX-职责1/要求2。实现证据是 send_file、自动收录、SSE/普通/历史配对、相邻分组与变更屏障，Fake 两轮及真实 HTTP 并行；是个人项目工具执行工程，不扩写为通用规划器或企业多 Agent 系统。
- 身份/上下文/持久化：XM-职责1～2/要求3、DYG-职责2、DYQ-职责2。证据是根/身份/会话绑定、SQLite v5 向前迁移、版本快照、来源定位和同组预算；面试可解释“界面历史保留”和“模型当前上下文裁剪”不同，产物链接需要按当前授权重新签发。
- 稳定性/可观测性：XM-职责6～7、DYQ-职责3、TX-职责3。取消等待所有在途调用、指纹和失败保护、写冲突稳定标记、签名日志脱敏及真实控件烟测形成可复现实证；不把测试通过等同生产 SLA、吞吐提升或完整安全沙箱。
- Python/TypeScript 与开源拆解：XM-要求2/4/6、DYQ-要求2～4、TX-要求1/5～6。具体为 Python asyncio/ContextVar、SQLite 事务、句柄文件访问、HTTP 签名与 React/Zustand 卡片联动。自主实现后端和协议，不把复制来的产物页面布局算成原创设计。
- 性能相关条款 XM-职责7、TX-职责3 仅有上限四个及实际重叠证据，没有固定公网任务的串并行延迟、吞吐、成本或多核基准，不编造优化百分比。同步短文件/计算没有 await 的部分不会因此获得多核加速。

### 未完成与阶段状态

- P06-06 实现及离线/Renderer 联调已完成；下一开发项更新为 P07-01，本次未开始开发。P05 专项产品验收、其他 P06 多模态原生桌面点击、未配置供应商真实调用、POSIX 真机及打包验证仍待补，P06 整体不提前标为全部验收完成。
- 本项没有快照后台垃圾回收/自动淘汰、外部渠道发送、HTTP Range、跨进程通用文件锁或任意工具 DAG。移除索引不释放历史版本配额；已有配额限制，后续需独立的保留/清理设计。实际收费模型端到端及原生 Electron 主进程路径本次未验，用户使用新功能需要重启后端与桌面。

## 2026-12-14：P07-01 本地 Skill 发现、Frontmatter 校验和来源覆盖

### 需求与实际完成

- 用户要求开始 P07-01：扫描 SKILL.md、解析 Frontmatter、校验名称和描述，明确内置、用户及工作区覆盖优先级。按当前阶段仅完成发现与只读目录，没有开始 P07-02 的模型选择/Prompt 注入，也没有提前标记生命周期、安装或 P07 整体完成。
- 将原 SkillLoader.discover 空接口替换为真实有界发现，增加 SkillRoot、不可变 Skill/SkillDiscovery 和结构化诊断。只识别准确命名的 SKILL.md，支持集合子目录；遇到带清单的 Skill 根后停止内部递归，无效根也不把其 references/scripts 中内容提升成独立 Skill。忽略普通 Markdown、隐藏和依赖目录。
- 新增受限 YAML Frontmatter 解析：支持 UTF-8 BOM、CRLF、引号、注释、多行说明和有界 JSON 元数据。使用 PyYAML SafeLoader 子类，拒绝重复键、非字符串键、锚点/别名/显式标签、非有限数/日期对象以及超限深度/节点/标量；不以宽松字符串拆分掩盖 YAML 错误。name 必填且为 1～64 位规范小写连接符名称，并与父目录一致；description 为最多 1024 字符非空字符串，不把列表/数字/布尔转成文本；可选 version 必须为字符串。
- 确定优先级“workspace > user > builtin”，来源由可信应用目录赋予，不接受文件内自称 source/priority/权限。用户库位于专属应用数据目录 skills/用户散列目录，同用户 Agent 共享用户层、不同用户隔离；工作区层位于当前会话授权根的 .yanagent/skills；内置层位于 Python 包内 builtin。没有自动扫描 CowAgent/Codex 等其他产品的技能库，没有在只读发现时创建目录。
- 高层无效文件诊断后跳过，不覆盖下层合法版本；同层多份有效同名项阻止该名称及下层回退，不随机选取；更高层唯一合法项可显式覆盖冲突。目录结果稳定按名称排列，响应保留覆盖记录、来源根状态和 complete 标志。
- 复用固定路径/句柄读取，拒绝符号链接、Windows Junction、硬链接别名和特殊文件；读取前后核对大小/修改时间，原字节 SHA-256 作为 revision。每来源限制 1024 条目录项、128 个有效 Skill、6 层目录、2 MiB 读取和检查点期限，单文件 256 KiB、头部 16 KiB。全来源限额或期限触发时丢弃该来源部分候选，不能将部分结果当完整覆盖层；单个坏清单则不影响其他合法项。
- 发现对象保留不可变指令版本和可信来源，元数据访问返回副本，不使用共享 last_result 或跨会话解析缓存。重新读取可以看到磁盘更新，但本项不建立运行中的 Skill 使用记录、生命周期开关或文件监视热刷新。
- 接通带桌面凭证的 GET /api/skills?session_id=...，服务只使用可信应用根，不接受任意 root/path 扫描参数；返回元数据、诊断、覆盖、根和完整性，不返回正文或未知扩展字段。目录位置与描述属于本地用户数据，不能将旧的通用无凭证空列表行为直接用于真实文件目录。诊断不包含 YAML 片段或解析器原始异常，文件名中的控制字符清理后才进入日志。
- 增加内置 workspace-overview 格式示例和 package-data 声明。能力页最小接通当前会话目录、来源和诊断，显示“已发现，未启用”，不展示未接通的启停/编辑/删除/安装按钮；会话切换后用请求序号丢弃旧响应。仅为发现结果的可检查入口，不把这一只读展示写成 P07-05 的完整管理页面验收。
- 声明 PyYAML>=6.0.2,<7，并在项目虚拟环境实际安装/验证 PyYAML 6.0.4；未改变系统 Python 或启动/调试脚本。

### 涉及文件

- 新增 yanagent/skills/frontmatter.py、service.py、builtin/workspace-overview/SKILL.md、tests/test_skill_discovery.py、scripts/smoke-skills-renderer.py、docs/P07_01_LOCAL_DISCOVERY.md。
- 修改 skills/loader.py、skills/__init__.py、chat.py、app.py、pyproject.toml；桌面 API、Skill 类型、能力页及中英文提示；同步 README、需求/路线、临时目录忽略规则和本记录。未修改用户 Skill 或实际工作区文件。

### 验证结果与真实问题

- 新增 **31 项专项**，最终全量 **410 项离线测试通过**，本机最后全量耗时 **54.401 秒**，只记测试运行时间，不作为性能改善结论。完整 npm run build 通过，Python compileall/git diff --check 用于收尾；没有新增模型调用或外部服务费用。
- YAML 测试覆盖中文/冒号/注释/引号、多行/BOM/CRLF、缺失/未闭合/语法错、名称和目录不一致、空/超长/错误类型、重复键、标签/别名/合并、日期/无限数字/版本类型、深度/节点/头部/5000 位数字标量以及描述块内缩进分隔符。长标量在构造前拒绝，避免宿主 Python 的大整数限制异常逃出并打断整个目录。
- 文件测试实际覆盖三层乱序传入仍按可信优先级覆盖、无效高层回退、同层冲突/更高层显式覆盖、内部资源停止递归、集合/隐藏目录、稳定排序、磁盘改写后 revision 变化和旧对象正文不变、元数据副本、根不存在不创建、超大文件/编码/非目录/配额/期限、真实硬链接及 Junction 拒绝。测试时钟注入使期限可复现，没有用睡眠误差判断超时。
- 可信作用域测试验证用户隔离/同用户 Agent 用户层共享、两个工作区并发发现不串内容、切换项目后旧覆盖消失；人工 script.py 未执行，Fake Provider 的真实调用参数中没有新 Skill 描述或正文。当前阶段没有偷偷把 Skill 发现当 Prompt 接入。
- 真实回环 HTTP 验证缺桌面凭证拒绝、元数据 JSON/来源/坏清单诊断，以及任意根、其他 Agent 和重复查询参数拒绝。未知 Frontmatter 私有字段与正文标记均没有进入公开目录/异常。
- 独立临时 Edge 加载最终 Renderer，实际显示两个会话各自 PROJECT_session-a/PROJECT_session-b、用户库条目、来源标签和错误清单诊断；点击只读名称没有发送管理请求，启停/编辑/安装按钮未开放。人工文件自称 source=workspace、enabled=true 也没有改变可信用户来源或未启用状态。测试只使用临时本机后端和 IPC 替身，未操作用户原会话，不表述为原生 Electron 主进程或打包验收。
- 初版专项把“另一用户不能看到用户库条目”误写成“另一用户不能看到任何内置项”，真实测试暴露后修正为不泄露对应用户项；公共内置示例对所有身份可见是预期。构建发现已有 skill_source 国际化键，本次改用原键并移除新增重名，最终无新增类型问题。
- Renderer 全量 tsc 仍仅有旧 ChannelsPage 图标 size 类型及 types.ts 重复 user_seq；未改无关基线，也没有将 Vite 构建等同于全仓类型通过。

### 设计取舍、岗位要求关联与实践证据

- 只读参考 CowAgentByYan HEAD 1fa66340 的 agent/skills/loader.py、frontmatter.py、types.py 和 manager 来源入口。借鉴集合扫描及遇清单停止递归的组织方式，独立实现规范字段、明确覆盖和诊断；没有照搬缺名称推测、列表/布尔强转、语法失败容错、跟随外部链接或产品专用动态描述行为。
- 难度 **6/10**。核心难点是“发现”不能被写成“已启用执行”，同名文件不能靠偶然遍历顺序决定，还要避免一个坏 YAML 或未完成扫描污染来源覆盖。采用可信来源、同层冲突阻止、失败隔离、完整性标志和只读 UI；正文仅作为不可变后端数据，后续 Prompt 接入另立边界。
- 解析难点是标准 YAML 的隐式类型、重复键、标签/别名和资源扩张。显式声明 PyYAML 并用安全 Loader 子类，构造前做事件/深度/标量检查，构造后检查 JSON 类型及必填语义，错误只给固定代码/中文说明，不把源文件正文写进日志。没有自行实现一个看似 YAML、实际静默误读的解析器。
- 对应 TARGET_ROLES.md 的 Skills/复用模板部分：XM-职责4、XM-要求4～5、DYQ-职责3、DYG-职责5。证据是 SKILL.md 解析、三层覆盖、版本及可复现夹具；仅覆盖发现基础，不等于完成 Skills 触发、按需资源、依赖安装、Hook 或 Sub-agent。
- 关联身份/上下文条款 XM-职责1～2/要求3、DYG-职责2、DYQ-职责2，以及可观测性 XM-职责6～7/要求6、TX-职责3。实际证据为用户库根隔离、授权工作区锁、不可变内容版本、完整性/冲突诊断和页面响应归属；不将限额写成 OS 沙箱，也不声称 Token 成本优化或缓存性能提升。
- Python/TypeScript 工程条款 XM-要求2、DYQ-要求2、TX-要求1/5～6 的实践证据是 Python 文件句柄、YAML 校验/JSON 快照和 React/Zustand 只读目录对接。可讲述的面试事实：元数据自称来源不是可信来源，作者版本不能代替内容散列；共享用户库和会话工作区层的隔离规则不同；目录发现成功不是模型已经使用对应 Skill。

### 阶段状态与尚未完成

- P07-01 实现与离线/只读 Renderer 验证完成，需求勾选及路线更新为下一项 P07-02；本次不自动开始开发下一项。P07 整体、P05/P06 遗留产品/供应商/原生桌面验收仍保留。
- Prompt 元数据选择、按需正文/参考资源、Run 内所用 Skill/版本记录属于 P07-02；启停、创建编辑、安装卸载、依赖和热刷新属于 P07-03/04；完整页面管理属于 P07-05。当前依赖/权限声明只作数据，不自动安装或授权。
- 发现期限在检查点判定，不保证中断系统级文件 I/O；后续 Prompt 接入需保留 complete/diagnostics，不能把部分目录当完整授权结果。POSIX 真机、Python wheel/Electron 打包和真实模型使用 Skill 本项未验；新增数据文件已声明 package-data，但不把声明等同打包实测。

