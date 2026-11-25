# P06-05：网页与多模态

实现日期：2026-11-25。本项把公网信息、图片和文档附件、语音入口接到原有 Agent Loop，不另建绕过权限的执行器。生产默认工具由 10 增至 14 个，新增 web_search、web_fetch、download_file、browser_session。

## 使用

重启 Python 后端，并完全退出/重启桌面端加载附件协议和新设置。外部后端模式仍从 desktop 执行 `npm run dev:external`；本次没有替用户结束正在调试的进程。Python 开发环境依赖已在项目虚拟环境安装，pyproject.toml 声明 Playwright/Pillow/pypdf；浏览器 Windows 默认使用已安装的 Edge，其他系统需要安装 Playwright Chromium。

- 实时信息：“请联网查今日国际现货黄金价格，标明美元/盎司、报价时间和来源链接。”需要先查再核实来源，不同品种、首饰零售和交易所价格不能混用；查不到或来源过期应如实说明。
- 设置 → 基础配置 → **联网与多模态**：默认 Bing RSS 不需要 Key；可切换 Tavily 并填独立 Key。长中文检索的 RSS 结果有时不相关，可缩短查询或更换搜索服务。Tavily 可显式传 day/week/month/year，普通查询默认不强加时间过滤。抓取时间不是报价更新时间。
- 附件按钮/粘贴图片：PNG/JPEG/WebP 图片规范化后作为图片块发送；UTF-8 文本、PDF 文本、DOCX 文本作为文件块发送。只发附件时自动补“请分析附件内容”。工作区文件引用同样检查当前根。没有接入扫描 PDF OCR、Excel/PPT 解析或任意二进制解释。
- 图片理解默认使用当前聊天模型，实际是否支持由所选模型决定。可在新设置里指定视觉供应商 ID 和模型名，其凭据使用既有模型配置的独立供应商档案。视觉覆盖只作用于本次带图片请求，不永久切换普通聊天模型。
- 麦克风 → 录音 → 独立 ASR 接口识别 → 用户检查文字后发送。回答下方“朗读回答”调用独立 TTS 接口，返回真实音频播放器；长正文仅发送按钮明确标注的前 4000 字符。语音接口地址、Key、ASR/TTS 模型和音色单独配置，不复用聊天 Key。音频文件不能直接当图片/文本附件交给聊天模型；本项语音入口是麦克风转文字和文字合成音频。
- 下载和浏览器操作沿用工具确认；下载仅创建当前工作区新文件，不覆盖、不自动打开执行。独立浏览器可 open/read/close 和保留短期 Cookie，用来读取动态 DOM；不接入用户个人浏览器、不提交表单、不提供任意脚本执行或系统浏览器接管。
- 原会话若仍持续重复旧能力拒绝，可使用已有上下文圆环“清除”或新建对话后测试；本项不自动删除历史或重置用户上下文。

## 参考能力对照

参考 CowAgentByYan HEAD `1fa66340` 的 agent/tools/web_search/web_search.py、web_fetch/web_fetch.py、浏览器/下载工具结构及既有桌面附件和麦克风入口。采用独立实现，不复制其多服务商凭据回退或任意文件路径上传放行。

| 参考能力 | 本项接入 | 当前边界 |
|---|---|---|
| 联网搜索 | Bing RSS、Tavily，统一标题/URL/摘要/发布时间字段和抓取时间 | 其他搜索商不假装兼容；RSS 相关性/实时性由源决定 |
| 网页提取 | 受限 HTTP HTML/文本、编码识别、标题/正文/链接 | 二进制地址提示改用下载，HTTP 压缩仅接收 identity |
| 浏览器会话 | Playwright，实际 Edge/Chromium 动态页面、独立 Cookie、完整身份隔离 | 最多 8 会话；每会话 120 秒、64 请求、8 MiB 代取资源；无个人配置、POST、WebSocket、Worker 或 WebRTC |
| 下载 | 公网最多 8 MiB，确认后原子新建、散列、来源 | 无覆盖、无自动执行；索引/产物发送由 P06-06 继续 |
| 统一内容块 | metadata.content_blocks 的受校验 text/image/file，复用现有 JSON 元数据持久化 | 不改旧消息 SQL，不支持任意 URL 图片或客户端直接注入块 |
| 图像理解 | OpenAI 兼容 image_url、Claude base64 image、Gemini inlineData | 真正支持由模型/账号决定；只对当前 DeepSeek 配置做真实红图测试 |
| 文档输入 | UTF-8 文本、PDF 前 10 页文本、DOCX 正文 | 无扫描 OCR、表格版式/公式、Office 编辑或文档生成器 |
| 语音输入/输出 | 兼容 `/audio/transcriptions` multipart 与 `/audio/speech` JSON、独立密钥、桌面麦克风/播放器 | 无凭据仅离线协议验证；非实时双向语音，无声音克隆 |
| 图片生成/视频/Embedding | 继续显式不可用 | 本项要求的图片理解与文件块不等于这些能力；不将参考项目所有模型功能一并标完成 |

## 公网与生命周期

SafeHttp 只允许公网 HTTP(S) 标准端口，拒绝 URL 凭据、控制字符、本机/私网/链路本地/保留/组播地址和混合公私 DNS。解析后连接已验证 IP，TLS 仍验证原域名/SNI，不通过系统代理再次解析；最多 3 次跳转且每跳验证，跨主机或协议不转发 Cookie/Authorization，认证 POST 不自动跳转。

单响应最大 8 MiB，网页资源另限 2 MiB，搜索 RSS 1 MiB；有连接和整体期限。取消关闭活动 socket；解析结束前取消会阻止后续新连接。系统 DNS 查询本身无法强行终止，后端线程池仍有系统边界，不将此描述成可中断任意系统调用。

浏览器所有 HTTP 资源通过 route 交给 SafeHttp 代取，不使用浏览器直接访问内网。顶层 file/data/带凭据 URL 在导航前拒绝；阻断 Service Worker/WebSocket/Worker/WebRTC/WebTransport，限制页面请求及读取体积。最终跳转让浏览器重新导航以保留正确 URL/同源语义。失败/取消关闭当前会话浏览器，成功 Run 可短期复用；超时、显式 close 和 Runtime 退出均回收驱动及浏览器。不同 user/agent/session/workspace 的 Cookie 不共享。不是完整防恶意浏览器漏洞的 OS 沙箱。

## 附件和历史

客户端只上传用户选择的字节，不让后端根据任意绝对路径读取。`/api/attachments`、`/api/web/config` 和语音接口要求桌面进程凭证，JSON 上传上限 12 MiB，原附件最大 8 MiB；普通网页不能借 CORS 获取文件管理凭证。每会话最多 64 个附件记录（两个存储文件构成一条），图片最大 1600 万像素并缩到最长边 2048、JPEG 规范化去元数据，单图最终最多 2 MiB；一次最多 4 附件，模型内容块总字节另限 6 MiB。

附件存于应用数据目录的身份/会话哈希目录，随机 ID 绑定上传时的工作区；换根或跨会话不可挪用。预览 HMAC 绑定身份服务、会话、根、ID、1 小时期限和当前后端进程，类型严格、nosniff/CSP/no-store；历史接口重新签发有效引用。非图片/音频按二进制响应，不执行活动 HTML。文件提取和图片数据只进入模型内容块，不在普通 API 历史中暴露 Base64，调试日志隐藏图片和预览凭证。

Message 继续使用文本 content，结构附件放入受严格校验的 metadata.content_blocks；作为内部契约扩展，可由既有 SQLite JSON 元数据原样保存/恢复。Provider 转换对应内容数组，不把内部字段或本机路径作为远程图片 URL。模型 Token 预算对文本计入实际提取内容，对每图暂用 4096 Token 估算；这是保守工程估算，非供应商真实视觉计费/Tokenizer。

历史图片预览会刷新链接；模型侧历史图片块仍保留在已有预算/裁剪机制内。手动上下文清除保留历史引用。附件目录清理/产物管理和排队崩溃后的完整附件恢复仍需后续产品验收，不承诺自动恢复尚未进入消息历史的二进制请求。

## 验证

- 新增 25 项专项，全量 348 项离线回归通过；完整 Renderer/主进程构建通过。Renderer 全量 tsc 仍仅有已知 ChannelsPage 图标 size 类型与重复 user_seq，未把 Vite 构建等同全仓类型通过。
- 实际本机 HTTP：大小上限、私网跳转拒绝、慢流取消后服务器观察到连接关闭；公网目标策略还覆盖凭据 URL、IPv6、混合 DNS，下载夹具覆盖拒绝确认、禁止覆盖、根外拒绝和临时文件清理。
- 实际 Edge：执行页面 JavaScript 后读取动态 DOM，Cookie 存在于独立上下文，close 释放会话/期限任务；页面字节由本地夹具代取，不借测试任意访问用户浏览器。
- 实际临时 PNG/PDF/DOCX/文本及 SQLite：图片校验、文本提取、空扫描 PDF 拒绝、三协议请求结构、视觉供应商独立凭据、附件历史/流式快照、跨会话/根变更拒绝、签名防篡改、真实 JSON 上传/预览。ASR/TTS 使用模拟响应检验协议、字节、独立 Key、无凭据错误和音频存储，未调用收费语音服务。
- 公网实测：Bing RSS 短查询“今日金价”得到相关报价网站；长中文查询曾得到不相关城市信息，已如实记录，不宣称效果评测达标。Python 官网 HTTP 正文读取成功。
- 当前兼容 DeepSeek 真实识别人工纯红图片为红色；临时新会话只注册两个只读联网工具，模型一轮请求两个 web_fetch，读取 Python 官网/文档后第二轮给出带来源回答。未使用私人历史、用户图片或真实项目文件，没有替用户生成金价投资结论。
- 未实测：Tavily Key、独立语音 Key、其他视觉模型账号、Electron 新设置/附件/麦克风点击、POSIX 浏览器、打包浏览器分发和更多反爬站点。网页来源可能过期/不相关，模型须检查源；本项联网不等于行情数据供应商保证。

## 主要代码与依据

network.py 为固定 IP/重定向/有限请求；tools/web.py 为四项工具及浏览器；media.py 为导入/提取/预览/ASR/TTS；content_blocks.py 为内部块与三协议映射。chat.py/runtime/streaming.py 负责真实注册、附件快照、视觉路由及资源释放，app.py 接通受凭证保护的 HTTP。桌面 WebSettings、SpeechPlayer 与 api/client.ts 接通用户入口。

- [Tavily Search API](https://docs.tavily.com/documentation/api-reference/endpoint/search)：独立 Bearer 认证、结果数和时间筛选字段。
- [Playwright 网络拦截](https://playwright.dev/python/docs/network)：上下文路由与资源代取。
- [Claude Vision](https://platform.claude.com/docs/en/build-with-claude/vision)、[Gemini 图片输入](https://ai.google.dev/gemini-api/docs/image-understanding)：原生图片块转换依据；协议测试不等于对应账号已验。
