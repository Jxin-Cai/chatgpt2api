<h1 align="center">ChatGPT2API</h1>

> [!IMPORTANT]
> 根目录保留本分支的 Python / Next.js 服务、Live 功能和原有部署方式。上游的 [Go 版 v2](v2/README.md) 在 `v2/` 目录独立运行，使用 `v2/config.yaml` 和 `v2/data/`。两个版本的数据格式不兼容，使用 v2 时需重新导入账号。
>
> 如需运行本仓库中的 Go 源码，在 `v2/` 下将 `config.example.yaml` 复制为 `config.yaml`，修改 `api-key` 后执行 `docker compose -f docker-compose.local.yml up -d --build`。默认访问 `http://localhost:8000`。

<p align="center">ChatGPT2API 主要是对 ChatGPT 官网相关能力进行逆向整理与封装，提供面向 ChatGPT 图片生成、图片编辑、多图组图编辑场景的 OpenAI 兼容图片 API / 代理，并集成在线画图、号池管理、多种账号导入方式与 Docker 自托管部署能力。</p>

> [!WARNING]
> 免责声明：
>
> 本项目涉及对 ChatGPT 官网文本生成、图片生成与图片编辑等相关接口的逆向研究，仅供个人学习、技术研究与非商业性技术交流使用。
>
> - 严禁将本项目用于任何商业用途、盈利性使用、批量操作、自动化滥用或规模化调用。
> - 严禁将本项目用于破坏市场秩序、恶意竞争、套利倒卖、二次售卖相关服务，以及任何违反 OpenAI 服务条款或当地法律法规的行为。
> - 严禁将本项目用于生成、传播或协助生成违法、暴力、色情、未成年人相关内容，或用于诈骗、欺诈、骚扰等非法或不当用途。
> - 使用者应自行承担全部风险，包括但不限于账号被限制、临时封禁或永久封禁以及因违规使用等所导致的法律责任。
> - 使用本项目即视为你已充分理解并同意本免责声明全部内容；如因滥用、违规或违法使用造成任何后果，均由使用者自行承担。
> - 本项目基于对 ChatGPT 官网相关能力的逆向研究实现，存在账号受限、临时封禁或永久封禁的风险。请勿使用你自己的重要账号、常用账号或高价值账号进行测试。


## 赞助商

<table>
  <tr>
    <td width="190" align="center">
      <a href="https://www.atlascloud.ai/zh?utm_source=github&utm_medium=link&utm_campaign=chatgpt2api"><img src="assets/atlascloud.svg" width="163" alt="Atlas Cloud"></a>
    </td>
    <td>
      <a href="https://www.atlascloud.ai/zh?utm_source=github&utm_medium=link&utm_campaign=chatgpt2api">Atlas Cloud</a> is a full-modal AI inference platform that gives developers a single AI API to access video generation, image generation, and LLM APIs. Instead of managing multiple vendor integrations, you connect once and get unified access to 300+ curated models across all modalities. Check out <a href="https://www.atlascloud.ai/console/coding-plan">Atlas Cloud's new coding plan promotion</a> for more budget-friendly API access.
    </td>
  </tr>
</table>

## 快速开始

### Docker 运行

```bash
git clone git@github.com:basketikun/chatgpt2api.git
cd chatgpt2api
docker compose up -d
```

启动前请先在 `config.json` 中设置 `auth-key`，也可以在 `docker-compose.yml` 中通过 `CHATGPT2API_AUTH_KEY` 覆盖。

- Web 面板：`http://localhost:3000`
- API 地址：`http://localhost:3000/v1`
- 数据目录：`./data`

### WARP / FlareSolverr 稳定代理部署

如果图片链路经常遇到 Cloudflare 拦截，可以启用附带的 WARP + Privoxy + FlareSolverr 方案：

```bash
cp .env.example .env
docker compose -f docker-compose.warp.yml up -d --build
```

该 compose 会启动：

- `warp-proxy`：提供 WARP SOCKS5 出口。
- `privoxy`：把 WARP SOCKS5 转成 HTTP 代理。
- `flaresolverr`：刷新 Cloudflare clearance。
- `init-config`：幂等写入 `proxy_runtime` 默认配置。
- `app`：启动 ChatGPT2API 主服务。

默认只让上游 OpenAI / ChatGPT 请求走稳定代理，账号邮箱、CPA 等辅助链路不会被强制接管。账号自身配置的代理优先级最高，其次是稳定代理运行时，再其次是显式代理和旧版全局代理。

可在 `.env` 中调整端口和代理运行时参数，也可在后台设置页的「稳定代理运行时」面板手动保存、测试代理和测试 clearance。

### 本地开发

启动后端：

```bash
git clone git@github.com:basketikun/chatgpt2api.git
cd chatgpt2api
uv sync
uv run main.py
```

启动前端：

```bash
cd chatgpt2api/web
bun install
bun run dev
```

后续更新新版本：

```bash
docker pull ghcr.io/basketikun/chatgpt2api:latest
docker-compose down
docker-compose up -d

```

### 存储后端配置

支持通过环境变量 `STORAGE_BACKEND` 切换存储方式：

- `json` - 本地 JSON 文件（默认）
- `sqlite` - 本地 SQLite 数据库
- `postgres` - 外部 PostgreSQL（需配置 `DATABASE_URL`）
- `git` - Git 私有仓库（需配置 `GIT_REPO_URL` 和 `GIT_TOKEN`）

示例：使用 PostgreSQL

```yaml
environment:
  - STORAGE_BACKEND=postgres
  - DATABASE_URL=postgresql://user:password@host:5432/dbname
```

## 功能

### API 兼容能力

- 兼容 `POST /v1/images/generations` 图片生成接口
- 兼容 `POST /v1/images/edits` 图片编辑接口
- 兼容文本、多模态输入、函数工具、网页搜索与图片场景的 `POST /v1/chat/completions`
- 兼容面向图片场景的 `POST /v1/responses`
- 提供 GPT-Live 语音会话协议子集：`POST /v1/live/sessions` + `WS /v1/live/sessions`，统一音频、字幕和生命周期事件；旧 `/v1/realtime/*` 保留兼容。接入和能力边界见 [Live API 文档](docs/live-api.md)
- `GET /v1/models` 文本目录仅保留下述 6 个型号中账号实际可用的模型，每个型号只列出一个规范名称
- 支持通过 `n` 返回多张生成结果
- 支持生成可编辑 PPT 文件
- 支持生成可编辑 PSD 文件
- 支持 Codex 中的画图接口逆向，仅 `Plus` / `Team` / `Pro` 订阅可用，模型别名为 `codex-gpt-image-2.5`，如有需要可自行在其他场景映射回
  `gpt-image-2.5`，用于和官网画图区分；也就意味着同一账号会同时有官网和 Codex 两份生图额度

### 在线画图功能

- 内置在线画图工作台，支持生成、图片编辑与多图组图编辑
- 支持 `gpt-image-2.5`、`gpt-image-2.5-flare`、`gpt-image-2.5-sunburst`、`codex-gpt-image-2.5`，以及 `gpt-6-pro`、`gpt-5.6-instant`、`gpt-5.6-thinking`、`gpt-6.1-sol`、`gpt-6-astra`、`gpt-6-sol` 六个文本模型选择
- 编辑模式支持参考图上传
- 前端支持多图生成交互
- 本地保存图片会话历史，支持回看、删除和清空
- 支持服务端缓存图片URL
- 图片生成进度追踪，超时后可继续等待
- 图片懒加载与滚动位置记忆，优化大量图片场景性能

### 号池管理功能

- 自动刷新账号邮箱、类型、额度和恢复时间（异步进度追踪）
- 轮询可用账号执行图片生成与图片编辑
- 遇到 Token 失效类错误时自动剔除无效 Token
- 定时检查限流账号并自动刷新
- 支持密码重新登录恢复异常账号，刷新后可自动重登
- 支持网页端配置全局 HTTP / HTTPS / SOCKS5 / SOCKS5H 代理
- 支持 WARP / FlareSolverr 稳定代理运行时
- 支持搜索、筛选、批量刷新、导出、手动编辑和清理账号
- 支持四种导入方式：本地 CPA JSON 文件导入、远程 CPA 服务器导入、`sub2api` 服务器导入、`access_token` 导入
- 支持在设置页配置 `sub2api` 服务器，筛选并批量导入其中的 OpenAI OAuth 账号

### 实验性 / 规划中

- 详细状态说明见：[功能清单](./docs/feature-status.en.md)

## 效果展示

<table width="100%">
  <tr>
    <td width="50%"><img src="https://i.ibb.co/Jj8nfwwP/image.png" alt="image" border="0"></td>
    <td width="50%"><img src="https://i.ibb.co/pqf235v/image-edit.png" alt="image edit" border="0"></td>
  </tr>
  <tr>
    <td width="50%"><img src="https://i.ibb.co/tPcqtVfd/chery-studio.png" alt="chery studio" border="0"></td>
    <td width="50%"><img src="https://i.ibb.co/PsT9YHBV/account-pool.png" alt="account pool" border="0"></td>
  </tr>
  <tr>
    <td width="50%"><img src="https://i.ibb.co/rRWLG08q/new-api.png" alt="new api" border="0"></td>
  </tr>
</table>

## API

所有 AI 接口都需要请求头：

```http
Authorization: Bearer <auth-key>
```

<details>
<summary><code>GET /v1/models</code></summary>
<br>

返回当前可用的文本与图片模型列表。文本模型按每个活动账号分别读取 ChatGPT Web 模型目录，默认缓存 5 分钟；同一订阅档位的账号不共享模型权限。账号替换或移除会使目录缓存失效。临时上游故障最多沿用成功获取后 15 分钟内的目录，401/403 则立即清除该账号的旧目录。文本目录仅列出下述六个规范型号中账号实际可用的部分，不重复展示 `-wm` 或短横线别名；匿名模型目录不计入。目录表示账号获准使用的模型，不保证当前额度和上游可用性。

文本模型白名单固定为 `gpt-6-pro`、`gpt-5.6-instant`、`gpt-5.6-thinking`、`gpt-6.1-sol`、`gpt-6-astra`、`gpt-6-sol`。其他文本型号（包括 `auto`、`chat-latest`、GPT-6 Luna、GPT-5.6 Sol/Terra/Luna Work 和历史搜索模型）不再支持，即使上游仍公布它们也会返回 404。省略 `model` 时使用 `gpt-6.1-sol`；无账号权限时不会自动降级。图片模型目录仍独立管理。

官方 API 模型、ChatGPT Chat 的 Instant 模型和 Work/Codex 模型不能仅凭名称等同。最新官方更新、实现分析和能力边界见 [Chat 协议审计（2026-09-30）](docs/chat-openai-compatibility.md)。

```bash
curl http://localhost:8000/v1/models \
  -H "Authorization: Bearer <auth-key>"
```

<details>
<summary>说明</summary>
<br>

| 字段   | 说明                                                                                                         |
|:-----|:-----------------------------------------------------------------------------------------------------------|
| 返回模型 | 三个普通聊天、三个 Work 型号与账号 Web 目录的交集；例如 Web 提供 `gpt-6-1-sol-wm` 时，对外只列出 `gpt-6.1-sol` |
| 接入场景 | 可接入 Cherry Studio、New API 等上游或客户端                                                                          |

<br>
</details>
</details>

<details>
<summary><code>POST /v1/images/generations</code></summary>
<br>

OpenAI 兼容图片生成接口，用于文生图。

```bash
curl http://localhost:8000/v1/images/generations \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <auth-key>" \
  -d '{
    "model": "gpt-image-2.5",
    "prompt": "一只漂浮在太空里的猫",
    "n": 1,
    "response_format": "b64_json"
  }'
```

<details>
<summary>字段说明</summary>
<br>

| 字段                | 说明                                                 |
|:------------------|:---------------------------------------------------|
| `model`           | 图片模型，当前可用值以 `/v1/models` 返回结果为准，推荐使用 `gpt-image-2.5`；也可使用 `gpt-image-2.5-flare` / `gpt-image-2.5-sunburst` |
| `prompt`          | 图片生成提示词                                            |
| `n`               | 生成数量，当前后端限制为 `1-4`                                 |
| `response_format` | 当前请求模型中包含该字段，默认值为 `b64_json`                       |

<br>
</details>
</details>

<details>
<summary><code>POST /v1/images/edits</code></summary>
<br>

OpenAI 兼容图片编辑接口，可上传图片文件，也可按官方 JSON 格式传入图片链接并生成编辑结果。

```bash
curl http://localhost:8000/v1/images/edits \
  -H "Authorization: Bearer <auth-key>" \
  -F "model=gpt-image-2.5" \
  -F "prompt=把这张图改成赛博朋克夜景风格" \
  -F "n=1" \
  -F "image=@./input.png"
```

也可以直接传图片 URL：

```bash
curl http://localhost:8000/v1/images/edits \
  -H "Authorization: Bearer <auth-key>" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gpt-image-2.5",
    "prompt": "把这张图改成赛博朋克夜景风格",
    "images": [
      {"image_url": "https://example.com/input.png"}
    ]
  }'
```

<details>
<summary>字段说明</summary>
<br>

| 字段          | 说明                                            |
|:------------|:----------------------------------------------|
| `model`     | 图片模型，默认 `gpt-image-2.5`                           |
| `prompt`    | 图片编辑提示词                                       |
| `n`         | 生成数量，当前后端限制为 `1-4`                            |
| `image`     | 需要编辑的图片文件，使用 multipart/form-data 上传           |
| `images`    | JSON 图片引用数组，支持 `{"image_url": "https://..."}` |
| `image_url` | 表单模式下也可直接传图片链接，支持重复字段传多张图                     |
| `mask` | 单个 mask 仅应用到第一张图片，尺寸必须与对应图片相同；透明区域表示编辑区域。保留灰度 mask、逐图配对 mask 扩展 |

<br>
</details>
</details>

<details>
<summary><code>POST /v1/chat/completions</code></summary>
<br>

面向文本、函数工具、网页搜索与图片场景的 Chat Completions 兼容接口。

流式请求可设置 `"stream_options": {"include_usage": true}`。普通 chunk 的 `usage` 为 `null`，结束 chunk 后、`[DONE]` 前追加 `choices: []` 的 usage chunk；文本、工具、搜索与图片分支均支持。中断或失败时不追加成功 usage。所有 token 用量均为本地估算，`reasoning_tokens` 只估算已返回的 reasoning recap，不代表上游隐藏推理或实际计费；图片分支按图片 token 估算，不把 Base64 当作文本计数。

```bash
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <auth-key>" \
  -d '{
    "model": "gpt-image-2.5",
    "messages": [
      {
        "role": "user",
        "content": "生成一张雨夜东京街头的赛博朋克猫"
      }
    ],
    "n": 1
  }'
```

<details>
<summary>字段说明</summary>
<br>

| 字段                   | 说明                                                                           |
|:---------------------|:-----------------------------------------------------------------------------|
| `model`              | 六个保留文本型号或图片模型；搜索通过 `tools` / `web_search_options` 启用                                                   |
| `messages`           | 消息数组，支持文本、搜索和图片请求内容                                                          |
| `n`                  | 文本仅支持 `1`；图片请求按图片数量解析                                                          |
| `stream`             | 文本、搜索和图片场景均支持，仍在测试                                                           |
| `tools`              | 支持 OpenAI `function` 工具，以及 `web_search` / `web_search_preview` / `web_search_preview_2025_03_11` |
| `tool_choice`        | 函数工具支持 `auto`、`none`、`required` 和指定函数；Web 搜索工具可由该字段关闭或指定                         |
| `parallel_tool_calls`| 控制函数桥接是否允许一次返回多个 `tool_calls`                                                       |
| `web_search_options` | 支持 `search_context_size` 和 approximate `user_location`，并保留多轮上下文                              |
| `reasoning_effort`   | 支持 `none`、`minimal`、`low`、`medium`、`high`、`xhigh`、`max`；映射规则及限制见下文          |

文本请求会把 Codex 客户端模型名桥接到语义相同的 Web slug。例如 Web 模型目录包含 `gpt-6-1-sol-wm` 时，`gpt-6.1-sol` 会转发为该模型；这只是命名示例，是否可用仍由当前账号目录决定。其中三个 Work 型号的上游目标必须带 `-wm`；三个普通聊天型号使用原生 slug：`gpt-6-pro`、`gpt-5-6-instant`、`gpt-5-6-thinking`，不能加 `-wm`。`-wm` 表示 Work Mode，并非 Web 的通用后缀。GPT-6 Pro 与 GPT-6 Astra Work 是独立路由，权限不能互相替代。点号/短横线按账号目录解析，不会凭空拼接未公布的目标；仅有裸名称时不视为可用 Work 模型。目标模型不存在时返回 HTTP 404、`code: "model_not_found"`、`param: "model"`，不会降级到 Sol 或其他模型。Work Mode 返回 `stream_handoff` 时会继续轮询 conversation 结果并转换为普通 Chat Completions 输出。文本 API 响应中的 `model` 返回规范化后的型号，不代表已确认底层权重快照；服务不会通过系统提示强迫模型自称某个型号。

函数工具通过 ChatGPT Web 模型生成调用参数，并按 OpenAI 格式返回 `message.tool_calls` / 流式 `delta.tool_calls` 和 `finish_reason: "tool_calls"`；客户端执行后可把结果作为 `role: "tool"` 消息再次提交，模型会继续生成最终回答。函数由客户端执行，本项目不会代替客户端运行任意函数。Chat/Responses 的 Web Search 则由 ChatGPT Web 的原生 `force_use_search` 链路执行，按请求的 `model` 选择账号并解析 Web slug，返回最终正文与 URL citations。它不再固定转发到 GPT-5.6 Sol；历史 API 搜索模型名已停止支持。当前不允许在同一次请求中混用托管 Web Search 和客户端函数工具，以免产生不明确的执行顺序。

文本及函数工具请求中，Thinking/Work 模型按 `minimal/low` → `min`、`medium` → `standard`、`high` → `extended`、`xhigh/max` → `max` 近似映射，也接受 Web 的原生档位。聊天 GPT-6 Pro 仅接受 `medium/standard`，默认使用 `standard`；Instant 不接受思考档位，两者均不套用全局高强度默认值。不支持的组合返回 400。这些映射不等于官方 API 的计算预算；`none/auto` 不发送强制档位，且不会再套用全局默认值，也不保证上游关闭所有推理。Chat 和 Responses 共用该解析规则，未知值返回 400。搜索链路目前不传递思考档位。

文本 Chat 会拒绝无法兑现的生成控制：`max_tokens/max_completion_tokens`、采样参数、`stop`、JSON/JSON Schema 输出、`strict` 函数 schema、音频输出、非自动 service tier、`store: true` 和未知工具，返回带 `param` 的 OpenAI 400 错误。客户端需要移除这些字段或改用支持它们的后端。`developer` 消息会转成 Web 的 `system` 消息。上述约束不改变图片接口的参数含义。

推理模型会请求 ChatGPT Web 返回其面向用户展示的 `reasoning_recap`，并在非流式响应的 `message.reasoning_content`、流式响应的 `delta.reasoning_content` 中单独返回；普通文本、函数调用和 Web Search 路径均保持该结构。该字段是本项目为常见 Chat Completions 客户端提供的兼容扩展。上游不公开原始 reasoning tokens，因此这里不会返回或伪造隐藏思维链；若 Web 只返回“思考了几秒”等简短 recap，API 也只会如实返回该摘要。

<br>
</details>
</details>

<details>
<summary><code>POST /v1/responses</code></summary>
<br>

面向文本、网页搜索和图片生成工具调用的 Responses API 兼容接口，不是完整通用 Responses API 代理。

```bash
curl http://localhost:8000/v1/responses \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <auth-key>" \
  -d '{
    "model": "gpt-6-pro",
    "input": "生成一张未来感城市天际线图片",
    "tools": [
      {
        "type": "image_generation"
      }
    ]
  }'
```

<details>
<summary>字段说明</summary>
<br>

| 字段       | 说明                                                                                      |
|:---------|:----------------------------------------------------------------------------------------|
| `model`  | 响应中会回显该模型字段，搜索和图片生成会走对应兼容逻辑                                                             |
| `input`  | 输入内容；搜索使用最后一条用户文本，图片生成需能解析出提示词                                                          |
| `tools`  | 支持 `image_generation`、`web_search`、`web_search_preview`、`web_search_preview_2025_03_11` |
| `stream` | 已实现，但仍在测试                                                                               |

<br>
</details>
</details>

### 实时语音 API

**新集成请使用 [GPT-Live 兼容接口](docs/live-api.md)**：WebRTC 和 WebSocket 都使用 `/v1/live/sessions`，模型参数为 `gpt-live-1`，返回标准 Live 事件。调试页已默认使用该路径。底层仍是 ChatGPT Web Voice，声音、上下文和用量存在明确近似，delegation 与自定义音色等能力尚不支持；完整示例、切换官方的步骤和限制见文档。

以下为保留的 **旧 Realtime 接口**。它的信令形状参考 [OpenAI Realtime API](https://developers.openai.com/api/docs/guides/realtime)，但数据通道仍使用 ChatGPT 私有协议；仅更换地址和 Key 不能迁移到官方 GPT-Live。

```http
Authorization: Bearer <auth-key>
```

| 端点 | 对应官方端点 | 用途 |
|:--|:--|:--|
| `POST /v1/realtime/client_secrets` | ✅ 同名 | 签发短时效 ephemeral key，绑定声音与会话配置 |
| `POST /v1/realtime/calls` | ✅ 同名 | 交换 WebRTC SDP（`application/sdp` 或 multipart），媒体随后在客户端和上游之间直连 |
| `WS /v1/realtime` | ✅ 同名 | 服务端 WebSocket 音频桥接，适合无法使用 WebRTC 的客户端 |
| `GET /v1/realtime/capabilities` | 私有扩展 | 获取支持的传输方式、音频格式和相关端点 |
| `GET /v1/realtime/voices` | 私有扩展 | 获取可用声音列表（含官方声音别名与试听地址） |
| `POST /v1/realtime/calls/{call_id}/text` | 私有扩展 | 向语音会话所在对话注入文字（SSE 返回） |
| `POST /v1/realtime/calls/{call_id}/quota-exhausted` | 私有扩展 | 回报账号语音额度耗尽，触发账号冷却 |
| `POST /v1/realtime/sessions`（含 `/text`、`/quota-exhausted` 子路径） | 已废弃 | 旧版 JSON 信令端点，仅为兼容保留，新集成请勿使用 |

浏览器、App 和桌面客户端推荐使用 WebRTC。服务端只处理鉴权和 SDP 信令，
不会把上游账号 Token 暴露给客户端；音频媒体不经过本服务进行 Base64 转
码，因此延迟和抖动更低。

信令端点默认按 API Key 身份限制为每分钟 20 次请求，同时最多处理 8 个并发
上游 SDP 交换。可通过以下环境变量调整：

| 环境变量 | 默认值 | 说明 |
|:--|:--|:--|
| `CHATGPT2API_REALTIME_SIGNALING_RATE_PER_MINUTE` | `20` | 单个身份每分钟最多创建的信令请求 |
| `CHATGPT2API_REALTIME_SIGNALING_CONCURRENCY` | `8` | 全局并发 SDP 交换数 |
| `CHATGPT2API_REALTIME_CLIENT_SECRET_TTL_SECONDS` | `600` | ephemeral key（`ek_...`）默认有效期 |
| `CHATGPT2API_REALTIME_CLIENT_SECRET_MAX_TTL_SECONDS` | `7200` | ephemeral key 可申请的最长有效期 |
| `CHATGPT2API_REALTIME_ATTEMPT_TTL_SECONDS` | `300` | 账号重试链（call id）的保留时间 |
| `CHATGPT2API_REALTIME_SESSION_TTL_SECONDS` | `7200` | 同账号 resume/session handle 的有效期 |
| `CHATGPT2API_REALTIME_QUOTA_COOLDOWN_SECONDS` | `3600` | DataChannel 确认语音额度耗尽后，暂停选择该账号的时间 |

#### 查询能力和声音

```bash
curl http://localhost:8000/v1/realtime/capabilities \
  -H "Authorization: Bearer <auth-key>"

curl http://localhost:8000/v1/realtime/voices \
  -H "Authorization: Bearer <auth-key>"
```

`/voices` 返回 ChatGPT Web Voice 的原生声音，同时列出映射到它的 OpenAI
官方声音名（`aliases`）与试听音频地址（`preview_url`）。两套名字在旧
Realtime 接口中均可使用；新 Live 接口只接受官方声音别名：

| 官方声音名 | 上游声音 | 官方声音名 | 上游声音 |
|:--|:--|:--|:--|
| `marin`（默认） | `ember` | `coral` | `juniper` |
| `cedar` | `fathom` | `echo` | `orbit` |
| `alloy` | `breeze` | `sage` | `vale` |
| `ash` | `cove` | `shimmer` | `glimmer` |
| `ballad` | `maple` | `verse` | `ember` |

#### 浏览器 WebRTC 接入

与官方一致的两步流程：

1. `POST /v1/realtime/client_secrets`——用项目 API Key 换取 ephemeral
   key（`ek_...`，默认 10 分钟有效）。三方集成时这一步应放在你自己的
   服务端，浏览器只拿到 `ek_`，不接触长期 Key（与官方架构相同）。
2. `POST /v1/realtime/calls`——用 `ek_` 提交裸 SDP offer
   （`Content-Type: application/sdp`），响应体是裸 SDP answer，call id
   在 `Location` 响应头。

下面是完整的最小接入示例。生产代码还应处理麦克风拒绝授权、连接超时、
ICE 失败和页面卸载时的资源释放。

```js
const baseUrl = "http://localhost:8000";
const apiKey = "<auth-key>";
let previousAttemptId = "";
let resumeHandle = "";
let conversationId = "";
let parentMessageId = "";

// 第一步：换取 ephemeral key。声音可用官方名（marin/cedar/...）或
// 原生名（ember/fathom/...）。chatgpt2api 是本项目的扩展命名空间，
// 只在额度重试/续接对话时需要，切换官方 API 时删掉即可。
const secretResponse = await fetch(`${baseUrl}/v1/realtime/client_secrets`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${apiKey}`,
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    expires_after: { anchor: "created_at", seconds: 600 },
    session: {
      type: "realtime",
      audio: { output: { voice: "marin" } },
      chatgpt2api: {
        attempt_id: previousAttemptId || undefined,
        conversation_id: conversationId || undefined,
        parent_message_id: parentMessageId || undefined,
        resume_handle: resumeHandle || undefined,
      },
    },
  }),
});
const { value: ephemeralKey } = await secretResponse.json();

const pc = new RTCPeerConnection();
const remoteAudio = new Audio();
remoteAudio.autoplay = true;

pc.ontrack = ({ streams: [stream] }) => {
  remoteAudio.srcObject = stream;
};

const microphone = await navigator.mediaDevices.getUserMedia({
  audio: {
    channelCount: 1,
    echoCancellation: true,
    noiseSuppression: true,
    autoGainControl: true,
  },
});
microphone.getTracks().forEach((track) => pc.addTrack(track, microphone));
pc.addTransceiver("video", { direction: "sendonly" });

// ChatGPT Web Voice 使用协商好的 id=0 DataChannel。
const dc = pc.createDataChannel("", {
  negotiated: true,
  id: 0,
  ordered: true,
});

dc.onmessage = ({ data }) => {
  const outer = JSON.parse(data);
  const event = outer.type === "data_message"
    ? JSON.parse(outer.data)
    : outer;
  console.log("realtime event", event);
};

dc.onopen = () => {
  dc.send(JSON.stringify({
    type: "data_message",
    data: JSON.stringify({
      type: "track_state",
      payload: {
        type: "track_state",
        track_id: "microphone",
        media_type: "audio",
        media_source: "microphone",
        state: "live",
      },
    }),
  }));
};

await pc.setLocalDescription(await pc.createOffer());

// 等待 host ICE candidate 收集完成后再提交 SDP。
if (pc.iceGatheringState !== "complete") {
  await new Promise((resolve) => {
    let timer;
    const finish = () => {
      clearTimeout(timer);
      pc.removeEventListener("icegatheringstatechange", done);
      resolve();
    };
    const done = () => {
      if (pc.iceGatheringState === "complete") {
        finish();
      }
    };
    pc.addEventListener("icegatheringstatechange", done);
    timer = setTimeout(finish, 5000);
  });
}

// 第二步：官方 GA 形状的 SDP 交换——裸 SDP 进、裸 SDP 出。
const response = await fetch(`${baseUrl}/v1/realtime/calls`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${ephemeralKey}`,
    "Content-Type": "application/sdp",
  },
  body: pc.localDescription.sdp,
});

if (!response.ok) {
  // 错误为 JSON：{ error: { code, message, type, retryable, retry_after_ms, request_id } }
  const failure = await response.json().catch(() => ({}));
  throw new Error(failure.error?.message || `signaling failed: ${response.status}`);
}
// Location: /v1/realtime/calls/{call_id}；call_id 同 X-Attempt-Id。
previousAttemptId = response.headers.get("X-Attempt-Id") || "";
resumeHandle = response.headers.get("X-Session-Handle") || "";
const answerSdp = `${(await response.text()).trim().replace(/\r?\n/g, "\r\n")}\r\n`;
await pc.setRemoteDescription({ type: "answer", sdp: answerSdp });
```

`/v1/realtime/calls` 也接受官方 unified interface 的 multipart 形状
（`sdp` + `session` JSON 两个表单字段），此时可直接用项目 API Key 鉴权，
适合把 SDP 中转放在自己服务端的集成方式。

`/v1/realtime/calls` 的成功响应通过响应头返回会话元数据：

| 响应头 | 说明 |
|:--|:--|
| `Location` | call 资源路径 `/v1/realtime/calls/{call_id}`，与官方一致 |
| `X-Attempt-Id` | 即 call id；额度重试时放入下一次 `chatgpt2api.attempt_id` |
| `X-Session-Handle` / `X-Resume-Handle` | 不透明的续接句柄，用于文字注入后在同一账号恢复会话 |
| `X-Request-ID` | 服务端请求标识，用于排障 |

当 DataChannel 收到语音额度耗尽的 `usage_update` 或 `goodbye`
（`cap_reached`）时：先 `POST /v1/realtime/calls/{call_id}/quota-exhausted`
（项目 API Key 鉴权）把耗尽账号送入冷却，再重新走两步信令并在
`chatgpt2api.attempt_id` 里带上上一次的 call id；服务端会在这条重试链中排除
已经尝试过的账号。收到 `429` 或 `503` 时应遵循 `Retry-After` 并加入随机退避。

`X-Session-Handle` 只在签发它的 API Key 身份下有效，服务端仅在内存中保存上游
账号绑定，绝不会把上游 Token 返回给客户端。文字注入完成后，客户端可以把同一个
handle 与 `conversation_id`、最新的 `parent_message_id` 一起放进下一次
`client_secrets` 的 `chatgpt2api` 扩展里，以便在同一账号上恢复语音上下文；
`attempt_id` 仍只用于额度重试时的账号排除。

文字注入端点为 `POST /v1/realtime/calls/{call_id}/text`，请求体包含
`text`、`conversation_id`，以及可选的 `parent_message_id` 和 `resume_handle`
（服务端兼容 `session_handle` 别名）。
省略 parent 时服务端会读取对话的 `current_node`，并在 SSE 事件中返回最新的
`parent_message_id`（包括终止事件 `realtime.text.completed`）。

在已经建立的实时通话中，文字输入应通过现有 WebRTC DataChannel 发送
`relay_message`。它会沿用当前语音会话，返回同一条 `chat_message_delta`、
`state_update` 和远端音频事件；发送后保持现有 PeerConnection，不需要重新执行
SDP 协商。客户端应保存生成的消息 `id` 作为最新的 `parent_message_id`，并继续让
入站事件渲染 assistant 文本和音频：

```js
const messageId = crypto.randomUUID();
dataChannel.send(JSON.stringify({
  type: "data_message",
  data: JSON.stringify({
    type: "relay_message",
    payload: {
      type: "relay_message",
      message: {
        id: messageId,
        author: { role: "user" },
        create_time: Date.now() / 1000,
        content: { content_type: "text", parts: ["你好"] },
        metadata: { serialization_metadata: { custom_symbol_offsets: [] } },
        clientMetadata: { isOptimistic: true },
      },
    },
  }),
}));
parentMessageId = messageId;
```

HTTP SSE 端点 `/v1/realtime/calls/{call_id}/text` 适合没有活动 DataChannel 的
客户端或通话外的文字注入。它会沿用同一个 ChatGPT conversation，并返回
assistant 消息和最新的 `parent_message_id`：

```js
const textResponse = await fetch(
  `${baseUrl}/v1/realtime/calls/${encodeURIComponent(previousAttemptId)}/text`,
  {
    method: "POST",
    headers: {
      Authorization: `Bearer ${apiKey}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      text: "你好",
      conversation_id: conversationId,
      parent_message_id: parentMessageId || undefined,
      resume_handle: resumeHandle || undefined,
    }),
  },
);
```

消费 SSE 时保存事件中的 `parent_message_id`。文字注入完成后通常继续使用现有的
`PeerConnection`，不需要重新执行 SDP 协商；只有网络中断或客户端明确要求重连时，
才应同时带上同一个 `resume_handle`、`conversation_id` 和最新的
`parent_message_id`。这样服务端会复用原来绑定的上游账号和 conversation 上下文；
额度重试则清空这些续接字段，只保留 `attempt_id` 来选择下一个账号。

客户端应关注以下事件类别：

- `state_update`：`listening`、`thinking`、`speaking` 等会话状态。
- `input_audio_buffer.speech_started` / `speech_stopped`：用户开始或停止说话。
- `conversation.item.input_audio_transcription.*`：用户语音转写。
- `response.output_audio_transcript.*`、`response.audio_transcript.*`：AI 语音转写。
- `chat_message_delta`：ChatGPT Web Voice 使用的增量消息流；其中包含 user 和
  assistant 的文字 JSON Patch，接入方需要按 message id 顺序合并。
- `usage_update` / `goodbye`：额度状态和会话结束原因。

#### 与 OpenAI 官方 API 的差异

信令层（`client_secrets` → `calls`）与官方 GA 完全同形，切换官方时改动如下：

1. **换地址和 Key**：base URL 改为 `https://api.openai.com`，项目 API Key 换成
   OpenAI API Key；两步信令代码不变。
2. **删掉扩展字段**：`session.chatgpt2api`（账号重试、对话续接）、
   `/calls/{call_id}/text`、`/calls/{call_id}/quota-exhausted`、
   `/capabilities`、`/voices` 都是本项目的私有扩展，官方没有对应物。官方 API
   无账号池概念，这些机制天然不再需要。
3. **声音直接可用**：本项目接受官方声音名（推荐集成时统一使用官方名，如
   `marin`），切换后无需改动；原生名（`ember` 等）为本项目专有。
4. **会话配置**：官方在 `client_secrets` 的 `session` 里还支持
   `model`、`instructions`、`tools` 等字段；本项目会宽松忽略暂不支持的字段
   （上游模型固定，`model` 仅回显），因此官方 SDK 生成的请求体可以直接使用。
5. **DataChannel 事件（主要差异）**：由于媒体在浏览器与 ChatGPT 网页版之间
   直连，事件是 ChatGPT Web Voice 的私有格式（`data_message` 双层封装、
   `chat_message_delta` JSON Patch 等），而官方是
   `response.output_audio_transcript.delta` 等 GA 事件。集成时请把事件解析
   收敛到一个适配层（可参考
   `web/src/lib/realtime-transcript.ts`，它同时兼容两套事件命名），切换官方时
   只需替换这一层。
6. **文字注入**：官方通过 DataChannel 发送 `conversation.item.create` +
   `response.create`；本项目在 WebRTC 直连模式下用 `relay_message`（见上文），
   WebSocket 桥接模式下已兼容官方客户端事件名。

#### WebSocket 音频桥接

不能使用 WebRTC 时，可以连接：

```text
ws://localhost:8000/v1/realtime?voice=ember
```

非浏览器客户端应通过 `Authorization: Bearer <auth-key>` 请求头鉴权。浏览器原生
WebSocket 无法设置自定义请求头，可使用 `?api_key=<auth-key>`；但 URL 可能进入
代理访问日志，因此浏览器仍推荐使用上面的 WebRTC 方案。

该兼容端点的实际模型标识为 `chatgpt-web-voice`，模型不可通过查询参数切换；声音
必须在建立 WebSocket 时用 `voice` 查询参数选择（官方声音名与原生名均可，如
`voice=marin`）。连接建立后再通过
`session.update` 切换声音会返回 `unsupported_session_update`，避免客户端误以为
设置已经生效。

输入音频为 `48 kHz / PCM16 / 单声道 / little-endian`，按 Base64 分片发送：

```json
{"type":"input_audio_buffer.append","audio":"<base64-pcm16>"}
```

服务端返回的 `response.audio.delta` 同样是 `48 kHz PCM16` 的 Base64 数据：

```json
{"type":"response.audio.delta","delta":"<base64-pcm16>"}
```

输出分片是连续 PCM（约 40ms），按上游帧尽快转发，不按墙钟二次节拍。段与段之
间的停顿仍留在 PCM 里；只有上游回到 listening/idle，或静音超过约 2.8 秒，才
会发 `response.audio.done`。客户端应先预填约 400ms，再按目标水位微调取数速度
消化长时间播报的时钟漂移，不要在正播时插入碎静音。

建议每个输入分片控制在 `20–100 ms`。单条 Base64 字符串最大为 `512000`
字符；客户端应持续消费返回消息，并在结束时主动关闭 WebSocket。

## 社区支持

学 AI , 上 L 站：[LinuxDO](https://linux.do)

## Contributors

感谢所有为本项目做出贡献的开发者：

<a href="https://github.com/basketikun/chatgpt2api/graphs/contributors">
  <img alt="Contributors" src="https://contrib.rocks/image?repo=basketikun/chatgpt2api" />
</a>

## Star History

[![Star History Chart](https://api.star-history.com/chart?repos=basketikun/chatgpt2api&type=date&legend=top-left)](https://www.star-history.com/?repos=basketikun%2Fchatgpt2api&type=date&legend=top-left)
