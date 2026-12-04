# V500 — Vault 500

**V500** is a cross-platform ecosystem manager for the Obsidian plugin community. It helps users discover, understand, evaluate, compare, install, configure, update, and maintain existing community plugins without rewriting them or changing their original behavior.

This repository is the single product source of truth. V500 has two coordinated runtime forms: a Python-based desktop application and an Obsidian TypeScript adapter in the mobile-plugin/ directory. They share product direction and reusable data/models while keeping platform-specific dependencies, builds, and tests separate.

**Current Obsidian adapter scope:** searchable curated plugin catalogue, evidence-based platform/risk labels, release inspection, SHA-256 and manifest verification, user-confirmed single-plugin installation with backups/rollback, and current-Vault desired-plugin policy management.

**Important:** V500 is an independent community project, not an official Obsidian product or endorsement. isDesktopOnly=false is not proof of mobile compatibility. The project owner reported completing V500 app smoke tests on Windows, macOS, iPhone/iOS, iPad/iPadOS, and Android on 2026-12-04. The report does not yet include device models, OS/Obsidian versions, test dates per device, or evidence links. This does not certify every third-party catalogue plugin; plugin-specific compatibility remains unverified until evidence is reviewed. Batch management, third-party plugin enable/disable/uninstall, arbitrary plugin settings backup, and the full ratings/reviews/intelligence feature set are not currently exposed by this adapter.

- Product architecture and scope: docs/PROJECT_OVERVIEW.md
- Obsidian runtime adapter: mobile-plugin/
- Release readiness and acceptance gates: docs/OBSIDIAN_PLUGIN_RELEASE_READINESS.md
- Community plugin manifest: manifest.json

## Using the V500 Obsidian adapter

After the Community Directory submission is approved and V500 is available in Obsidian:

1. Install and enable V500 from Settings → Community plugins.
2. Open the command palette and run "Open plugin compatibility catalogue".
3. Search the bundled catalogue, review each platform's evidence and risk notes, and inspect the selected plugin's latest stable GitHub Release.
4. Verify the downloaded release assets before requesting installation. Installation requires explicit confirmation, creates a backup, and changes only allowlisted runtime files.
5. Use the shared-plugin-policy commands to preview or manage the current Vault's desired-plugin list.

**Current release-candidate limitation:** all catalogue platform entries are still unverified, so the safety gate currently blocks third-party installation. Do not interpret isDesktopOnly=false or CI success as proof of device compatibility. Batch install, enable/disable/uninstall, and arbitrary third-party settings backup are not available in this adapter.

---



一个以安全、透明、用户确认优先为原则的 Obsidian 插件盘点与初步审查工具。

**版本：** 0.6.7  
**核心：** Python 3  
**启动入口：** macOS/Linux 使用 Bash；Windows 使用 PowerShell  
**许可证：** GNU GPL-3.0-only

> 0.4.1 修正启动说明：macOS/Linux 用户无需给脚本添加可执行权限，使用 Bash 显式启动即可。0.4.0 是跨平台首轮实现；macOS、Windows、Linux 的路径识别和 CLI 入口逻辑尚未在所有真实系统组合上完成验证。请把它视为早期测试版，不要将“支持入口”理解为所有发行版/安装方式均已兼容。

## 版本一致性检查（新增）

启动后检查 Obsidian 本体和已安装官方社区插件的当前版本 / 最新公开稳定版本。版本一致标记通过；版本落后会明确提示更新入口。Obsidian 本体使用官方更新日志，插件使用官方社区目录映射及上游 GitHub 稳定 Release；不使用订阅 Token。更新由 Obsidian 官方更新器执行，管理器不直接覆盖正在运行的插件或应用文件。详见 [版本检查说明](docs/VERSION_CONSISTENCY.md)。

## Plugin Intelligence（新增：只读插件智能档案）

新增独立的只读插件情报目录，可扫描指定 Vault 的插件安装/启用状态，并尝试补充 Obsidian 官方目录资料；同时提供分类体系与同类产品关系线索。

```bash
python3 plugin_intelligence.py "/path/to/YourVault" --output plugin-intelligence.json
python3 plugin_intelligence.py "/path/to/YourVault" --offline
```

此模块复用现有 `shared/plugin-catalog.json`，可在管理器主流程中选择生成只读档案：显示分类、当前 Vault 安装/启用状态、平台声明、风险与推荐分工，并按需查询 GitHub Stars/Forks/最近推送/许可证及开放 Issue+PR 合计。开放 Issue+PR 不会冒充独立 Issue 或 PR 数；下载统计与官方评分在数据源未验证前保持未知。功能重叠不是技术冲突，关系会标注证据状态。详细字段、来源和安全约束见 [Plugin Intelligence 说明](docs/PLUGIN_INTELLIGENCE.md)。

## 功能

- 运行时识别 macOS、Windows、Linux。
- 默认启动 Obsidian 并使用应用当前打开的 Vault；新启动时由 Obsidian 恢复上次使用的 Vault。
- 输入 `switch` 可打开 Obsidian 官方仓库选择器；无法确认当前 Vault 时要求用户明确选择，不随机猜测。
- Vault 缺少 `.obsidian` 或 `.obsidian/plugins` 时只创建缺失的空目录；拒绝符号链接，不覆盖已有内容，初始化中途失败时尽力回滚本次创建且仍为空的目录。
- 读取插件 manifest，统计插件目录总数。
- 读取 `.obsidian/community-plugins.json`，统计启用、禁用、未知数量。
- 可选联网核对 Obsidian 官方社区插件目录。
- 可选读取插件 manifest 声明的 GitHub 仓库状态（最近推送时间、是否归档）。
- 对插件 JavaScript 做关键词静态初筛：网络通信、本地文件访问、系统命令/进程、动态代码执行、凭据/环境访问。
- 输出发现的线索与无法确认项；不把“没有命中规则”说成“安全”。
- CLI 未注册时，可尝试创建当前用户级命令入口；执行前展示双版本说明并要求输入完整的 `YES`。
- 程序先启动或聚焦 Obsidian，等待应用就绪后再执行无修改的 `obsidian help` 检查；如果 CLI 未启用，立即显示中文设置示意图并安全停止。
- 将 Obsidian Git 与 17 个推荐社区插件纳入同一张 18 项管理清单。
- 新增优质开源插件推荐库：QuickAdd、Tasks、Excalidraw、Linter、Advanced Tables、Templater、Codeblock Customizer、CM Code Editor、PDF++、Advanced Audio Recorder、Large Language Models、Copilot、Claudian、Terminal、LanguageTool Integration、Whisper、YTranscript；可按 ID 多选或选择全部。
- 安装前实时核对 Obsidian 官方社区目录、GitHub 源码仓库、SPDX 开源许可证和仓库归档状态；未通过核验的插件跳过。
- 安装与启用合并为一次批次授权：未安装的插件安装后启用，已安装但未启用的只启用，已启用的自动跳过。
- 新增 CM Code Editor：在 Obsidian 内直接查看和编辑 Python、SQL、JSON、Shell 等代码文件；与现有 Large Language Models / Copilot 组合使用，可进一步分析代码。代码编辑器不负责运行或调试程序。
- 新增独立的 GitHub Releases REST API 更新检查器：可选使用本机环境变量中的只读 Token，使用 ETag / Last-Modified 条件请求和用户级本地缓存；只通知版本变化，不自动安装或更新插件。

## 插件更新订阅检查

在仓库根目录运行：

```bash
python3 plugin_update_subscription.py
```

首次运行会为十五个插件建立本地版本基线，不把当前版本误报为新更新。之后再次运行时，只报告新发布的 Release；服务器返回 HTTP 304 时复用缓存。缓存保存在当前用户的系统缓存目录，不写入 Vault 或仓库。

可选认证：如果公开 API 配额不足，可在启动订阅检查器的本机终端会话中设置 `GITHUB_TOKEN`、`GH_TOKEN` 或 `GITHUB_PAT`。建议使用仅对所需仓库授予 **Contents: Read-only** 的 Fine-grained token。Token 只用于本订阅模块访问 GitHub Releases API，不用于安装器、来源/许可证核验或写入接口；不会写入 Vault、仓库、缓存、日志或插件配置。不要把 Token 粘贴到项目配置文件或提交到 Git。

这是**按需检查的 GitHub Releases API 订阅客户端**，不是常驻后台服务，也不保证实时或不限流。可以按自己的需要手动运行，或由用户自行配置系统计划任务；本工具不会自动创建计划任务。GitHub API 仍可能限流，遇到 403/429 会停止后续请求。更新通知不代表插件已通过安全审查；安装前仍须执行原有来源、仓库和许可证核验，并由用户明确授权。

## QuickAdd 代码块快捷模板

项目附带可选的 QuickAdd Capture 模板，可将普通代码块、JSON 代码块和 Python 代码块绑定到 Obsidian 快捷键。模板与安装说明位于 [docs/quickadd-code-block-shortcuts](docs/quickadd-code-block-shortcuts/README.md)，可复用的 Markdown 模板位于 `examples/quickadd-templates/`。

建议 macOS 快捷键为 `⌘ + ⇧ + C`（普通代码块）、`⌘ + ⇧ + J`（JSON）和 `⌘ + ⇧ + P`（Python）。运行管理器完成插件安装/启用流程后，如果 QuickAdd 已安装并启用，程序会额外提供一次明确授权的快捷键配置。它通过 QuickAdd 官方 package-import 命令新增三个无脚本 Capture choices，再合并写入 Vault 的 `.obsidian/hotkeys.json`。快捷键为 `Mod+Shift+C/J/P`（macOS 对应 `⌘+⇧+C/J/P`）。安装器要求 QuickAdd 2.30.0 或更高版本；若快捷键冲突、配置部分存在、JSON 异常或目标为符号链接，会停止而不覆盖。修改前备份现有 QuickAdd `data.json` 和 `hotkeys.json`；已有 QuickAdd 选项不会被覆盖。写入快捷键前会要求完全退出 Obsidian，避免退出时旧配置覆盖新文件；写入后自动重新启动 Obsidian。旧版手动模板仍保留在 `examples/quickadd-templates/`。

## 多设备共享插件意愿清单与移动端管理

移动端 Obsidian 插件位于 `mobile-plugin/`。共享清单只保存用户希望哪些插件出现在清单中的意愿；每台设备独立判断兼容性和本机安装状态。设备之间不会同步插件二进制文件、插件设置、启用状态、凭据或本地安装结果。

当检测到有效的冲突候选清单时，界面允许用户逐个插件明确选择保留当前版本、保留候选版本或移除该条目，并生成内存中的 JSON 预览。**Manage shared plugin policy (save / restore)** 命令支持校验、明确确认后保存，以及从经过摘要校验的备份中恢复；保存现有清单前会先创建并回读验证备份，写入时检查本地基线，恢复前会再次备份当前内容。

插件目录支持检查 GitHub Release、下载并校验文件 SHA-256 与 manifest，并在当前设备具有明确的 `verified` 兼容性证据时，执行备份优先的安装/更新事务。事务只修改 `manifest.json`、`main.js` 和可选的 `styles.css`，保留 `data.json`、设置和未知文件；失败时尝试条件回滚。插件不会自动启用，用户可能需要手动重新加载并启用。

**当前兼容性状态：** 现有目录中的 13 个插件尚无任何平台被标记为 `verified`，因此移动端管理器会阻止这些目录条目的自动安装，直到补齐对应平台的真实设备验证记录。原有 9 个插件的五平台状态为 `unknown`；Advanced Audio Recorder、Large Language Models、Copilot 和 CM Code Editor 的上游声明支持桌面和移动端，因此记录为 `declared_unverified`，但这仍不是本项目的真机验证。Copilot 的 Agent 后端仅支持桌面端，部分聊天/快捷功能可用于移动端。`isDesktopOnly: false` 不等于移动端已验证；没有对应设备实测证据时，安装流程会主动阻止安装。移动端构建与测试已纳入 Ubuntu、macOS、Windows CI，但 CI 和模拟适配器测试不等于 iPhone、iPad、Android 或桌面真机验证。原有 Windows/macOS Python 桌面程序仍保留。安装、更新和恢复步骤见 [多端安装与恢复指南](docs/multi-platform/P7_INSTALL_UPDATE_RECOVERY.md)。

## 环境要求

- Python 3.10 或更高版本。
- 网络核验需要联网；离线时仍可进行本地目录和静态初筛。
- Obsidian CLI 功能仍需先在 Obsidian 设置 → 常规 → 命令行界面中启用。脚本不能代替 GUI 开关。

## 运行

### macOS / Linux（推荐）

Git 克隆仓库后，启动脚本的可执行属性由 Git 保存，可以尝试直接运行：

```bash
./obsidian_manager.sh
```

如果你通过 GitHub 网页 ZIP、浏览器下载或其他不保留 Unix 权限的渠道获取文件，直接运行可能出现 `Permission denied`。此时使用下面的备用方式即可，无需修改权限：

```bash
bash ./obsidian_manager.sh
```

也可以直接运行 Python 核心：

```bash
python3 ./obsidian_manager.py
```

### Windows 10 / 11（PowerShell）

在仓库文件夹中打开 PowerShell：

```powershell
.\\obsidian_manager.ps1
```

如果系统执行策略阻止启动器，不要为了运行本工具而关闭或绕过系统策略；可直接运行 Python 核心：

```powershell
py -3 .\\obsidian_manager.py
```

也可以使用已安装的 Python：

```powershell
python .\\obsidian_manager.py
```

要求 Python 3.10 或更高版本。程序会尝试通过正在运行的 Obsidian 进程路径、Windows 软件注册表（只读）、常见安装目录，以及所有已挂载磁盘上的有限常见目录定位应用。自定义安装目录若已登记或 Obsidian 正在运行，通常也可自动识别；不会递归扫描整个硬盘。自动识别失败时，可在启动时输入安装目录或 `Obsidian.exe` 完整路径。

## 跨平台 HTTPS 证书处理

联网核验统一使用 Python HTTPS 请求层，适用于 macOS、Windows、Linux，以及常见 Conda/Python 环境：

1. 如果安装了可选的 `truststore`，优先使用操作系统可信证书库。
2. 使用 Python 默认可信证书库作为通用路径。
3. 如果前面的证书来源无法验证服务器证书，再尝试可选的 `certifi` CA 证书包。
4. 只有证书验证错误才会切换到下一个可信证书来源；普通网络错误不会被掩盖，也不会无限重试。

所有路径都强制要求证书链验证（`CERT_REQUIRED`）和主机名验证（`check_hostname=True`）。**本项目不会关闭 TLS 验证，不会接受未知证书，也不会使用不安全的 SSL 上下文。** 所有可信来源都验证失败时，联网核验立即停止，并显示证书来源、Python/OpenSSL CA 路径及修复建议；插件安装不会继续。

基础运行不强制安装额外依赖。希望增强跨平台证书兼容性的用户，可在当前 Python 环境安装可选组件：

macOS / Linux：
```bash
python3 -m pip install -r requirements-ssl.txt
```

Windows PowerShell：
```powershell
py -3 -m pip install -r requirements-ssl.txt
```

Conda 用户也可以优先通过当前环境的 Conda 更新证书组件：
```bash
conda install ca-certificates certifi openssl
```

安装可选组件不会关闭或绕过系统证书验证。若设备使用企业代理或自定义根证书，应由用户/系统管理员将合法根证书正确安装到操作系统可信证书库；不要下载来历不明的证书，也不要关闭验证。

## Vault 目录初始化

输入有效的 Vault 根目录后，程序会自动检查 `.obsidian` 和 `.obsidian/plugins`。缺失时自动创建空目录，不再逐项询问；已有目录和文件保持原样。若目标路径已存在但不是文件夹，或是符号链接（包括指向其他位置的目录链接），程序会停止并报告，不会通过链接写入 Vault 以外的位置。初始化只创建目录，不创建或覆盖配置文件、不安装或启用插件、不读取或修改笔记正文。结果同时提供「标准专业版」与「10岁儿童比喻版」说明。

## Obsidian 自动启动与 Vault 选择

程序先启动或聚焦 Obsidian。首次启动时由 Obsidian 自己恢复上次使用的 Vault；脚本不从多个 Vault 中随机挑选。默认回车使用当前活动 Vault；输入 `switch` 会打开 Obsidian 官方 `obsidian://choose-vault` 仓库选择器，用户选好后再继续。若 CLI 无法确认当前 Vault，程序要求手动输入路径并停止猜测。

**标准专业版：** GUI 启动后等待 CLI 就绪，再读取 `obsidian vault info=path`；切换通过 Obsidian 官方 URI 交给用户确认。

**10岁儿童比喻版：** 软件先打开上次的教室；想换教室就自己从教室列表里选。程序不知道是哪间教室时，会问你，不会闭着眼睛乱选。

## CLI 注册行为

程序先检查 `obsidian` 是否已在 PATH 中。若找到，会先启动或聚焦 Obsidian，等待应用就绪后再运行只读的 `obsidian help`，确认 Obsidian 应用内的 CLI 开关真正可用；如果检测到“Command line interface is not enabled”，就直接在终端显示中文设置示意图，并在询问 Vault 路径之前停止。若系统已安装可选的 `chafa`，程序会尝试把仓库内 SVG 转换为终端字符图；没有 `chafa` 或转换失败时，自动使用内置 ASCII 示意图和完整文字路径。程序会同时显示终端示意图并打开原始 SVG 图片查看器；不会自动安装任何工具。其他 CLI 检查错误也会显示原因并安全停止，不会误判为“CLI 未启用”。若 PATH 中未找到命令，程序会尝试定位可能的 Obsidian CLI 文件，并询问是否进行用户级注册。

- macOS：在 `~/.local/bin/obsidian` 创建指向应用内置 CLI 的符号链接。
- Linux：将检测到的 CLI 文件复制到 `~/.local/bin/obsidian`。
- Windows：只将 Obsidian CLI 启动器 `Obsidian.com` 复制为用户目录下的 `~/.local/bin/obsidian.com`；不会把图形界面程序 `Obsidian.exe` 冒充成 CLI。

不会自动使用 sudo、不会申请管理员权限、不会覆盖已有同名目标，也不会自动修改 PATH。若目录不在 PATH 中，程序只给出人工配置指引。Windows 用户需在“环境变量 → 用户变量 → Path”中自行添加该目录。Windows CLI 仅识别 `Obsidian.com`；如果安装目录中没有该文件，程序会停止，不会复制 `Obsidian.exe` 代替。

**重要：** 仅创建命令入口不代表 CLI 已成功启用。必须先在 Obsidian 设置中打开官方 CLI 开关。不同安装渠道、版本和系统发行版可能有不同布局；无法识别时程序会停止，不会下载或替换二进制文件。

### CLI 注册说明（强制双版本）

**标准专业版：** 注册会在当前用户目录创建一个命令入口；macOS 使用符号链接，Linux/Windows 复制检测到的 CLI 文件。只需当前用户目录写入权限，不调用管理员权限。若目标已存在则停止，不覆盖。此动作不修改 Vault、笔记或插件。若 PATH 未包含目标目录，需用户自行配置；恢复时删除本次创建的入口即可。

**10岁儿童比喻版：** 就像在自己的书桌抽屉里放一个 Obsidian 快捷按钮。只整理自己的抽屉，不进管理员办公室，也不碰你的笔记。如果抽屉里已经有同名按钮，就停下来不覆盖。抽屉不在电脑寻找按钮的路线里时，还要由你自己把它加入路线。

## 社区插件统一安装与启用

程序将 Obsidian Git 与 16 个推荐插件放在同一张清单中，共 18 个插件。每次运行先检查所选 Vault 中的安装状态（插件目录内的 `manifest.json`）和启用状态（`.obsidian/community-plugins.json`）。

| 插件 | ID | 用途 | 特别风险 |
|---|---|---|---|
| Obsidian Git | `obsidian-git` | Git 版本管理、提交与同步 | 自动提交/同步前应理解远程仓库和凭据设置 |
| QuickAdd | `quickadd` | 快速捕捉、模板与自动化工作流 | 可配置自动化与脚本 |
| Tasks | `obsidian-tasks-plugin` | 待办、截止日期、重复任务 | 读取并处理 Vault 中的任务标记 |
| Excalidraw | `obsidian-excalidraw-plugin` | 绘图、关系图和白板 | 会在 Vault 中创建和修改绘图文件 |
| Linter | `obsidian-linter` | Markdown 格式整理 | 规则可能批量修改笔记，先备份 |
| Advanced Tables | `table-editor-obsidian` | Markdown 表格编辑 | 仍属实验性，可能有数据丢失缺陷，先备份 |
| Templater | `templater-obsidian` | 动态模板 | 高风险：可执行 JavaScript 和系统命令 |
| Codeblock Customizer | `codeblock-customizer` | 增强代码块显示与自定义样式 | 可修改代码块的显示方式；安装前核对来源与许可证 |
| PDF++ | `pdf-plus` | 增强 PDF 阅读、高亮批注、PDF 链接与 Markdown 笔记联动 | 依赖 Obsidian 私有 API，版本更新可能影响兼容性；PDF 直接编辑属实验功能，可能损坏文件，默认不要启用，先备份 |
| Advanced Audio Recorder | `advanced-audio-recorder` | Obsidian 内录音、暂停/续录、音频转写、可选 AI 总结与说话人标签 | 当前上游要求 Obsidian 1.14.4+；云端转写/AI 后处理会向用户选择的服务商发送音频/文本；上游声明支持桌面和移动端，但管理器五端状态尚未实机验证 |
| Large Language Models | `large-language-models` | 在 Obsidian 内与 GPT、Claude、Gemini、Mistral、Ollama 等云端或本地模型聊天 | MIT；云端请求会发送用户选定的提示词/笔记上下文；本地模型需另行运行；MCP 服务仅桌面端且默认关闭 |
| Copilot | `copilot` | 将 OpenCode、Claude Code、Codex 等 AI Agent 接入 Vault，并提供 Quick Chat/Quick Ask | AGPL-3.0；Agent 可读取/修改 Vault；Agent 后端仅桌面端，部分聊天功能支持移动端；部分托管能力收费 |
| Claudian | `realclaudian` | 在 Vault 中嵌入 Claude Code、Codex、OpenCode 等 AI Agent | MIT；高风险：可读写 Vault、执行 Shell 命令；仅桌面端；需单独安装 Agent CLI |
| Terminal | `terminal` | 在 Obsidian 中集成 Shell、终端配置档和开发者控制台 | AGPL-3.0；高风险：可启动系统进程和执行命令；移动端用途有限 |
| LanguageTool Integration | `obsidian-languagetool-plugin` | 拼写、语法和表达校对，支持全文/选区和自动检查 | AGPL-3.0；中风险：被检查的文字会发送到配置的 LanguageTool 服务；可自建服务 |
| Whisper | `whisper` | 录音/上传音频并转写，可选 LLM 后处理 | MIT；中高风险：音频及可选转写文本会发送到所选服务商；需要麦克风权限 |

### 统一操作规则

1. 未安装、未启用：一次授权后先安装，再启用。
2. 功能重叠不等于技术冲突：管理器会提示重叠并建议分工，但允许同时安装、启用，不强制互斥。
3. 已安装、未启用：一次授权后只启用，不重复安装。
4. 已安装、已启用：自动跳过，不重复操作。
5. 启用状态文件格式异常，或启用列表与插件文件不一致：停止操作，不猜测状态。
6. 安装或启用失败、状态无法验证：停止后续批量操作，并如实报告；不把 CLI 返回成功直接当作最终成功。
7. 每次批次只展示一次完整的双版本说明并询问一次授权。拒绝或回车取消时，不执行该批次任何安装/启用操作。

**备份与恢复：** 用户确认后、首次写入前，管理器会把本批次涉及的插件目录（若原本存在）和 `community-plugins.json` 备份到 Vault 同级目录 `.<Vault名称>-plugin-manager-backups/`。每次批次使用独立时间戳目录；失败时自动尝试回滚，成功时保留备份。回滚只恢复本批次选中的插件目录与启用清单，不恢复笔记正文或其他插件配置。请勿手动删除备份目录。需要人工恢复时，先完全退出 Obsidian，再运行：

```bash
python3 plugin_install_transaction.py --vault "/path/to/YourVault" --backup "/path/to/.YourVault-plugin-manager-backups/TIMESTAMP"
```

恢复前请确认备份路径和 Vault 路径匹配。

**标准专业版：** 用户确认前，程序会列出每个插件本次将执行的具体动作、Vault 路径、权限、写入位置和风险。授权后以当前用户权限执行 Obsidian CLI，不使用 sudo 或管理员权限。安装后验证 manifest，启用后验证 `community-plugins.json`。本流程不卸载、不更新插件，也不修改笔记正文。

**10岁儿童比喻版：** 先看看工具箱：没有的工具先放进去，再打开开关；已经放进去但没打开的，只打开开关；已经打开的就不碰。程序先把这次要做的事全部告诉你，你同意一次才开始。中途出错就停下来告诉你，不会假装已经完成。

### 选择插件与风险提示

- 输入序号或逗号分隔的序号，可以选择部分插件。
- 输入 `all` 会选择普通插件，并自动排除 Templater、Claudian、Terminal 等高风险插件；用户仍可单独选择它们，管理器不会禁止安装或启用。
- Terminal 会启动 Shell/系统进程，通常继承当前用户权限，可能访问或修改 Vault 以外文件；管理器会在安装/启用前明确提示，且不会自动执行命令或授予管理员权限。
- 如需 Templater、Claudian 或 Terminal，单独输入对应序号即可；程序会突出显示风险。高风险不等于禁止使用。
- 选择全部时，已安装且已启用的插件仍会显示为“跳过”，不会重复安装或启用。
- 安装前仍会核验 Obsidian 官方社区目录中的插件 ID、仓库来源、GitHub SPDX 开源许可证和仓库归档状态；核验失败的插件会跳过。
- CLI 需要 Obsidian 正在运行，并且已在设置中启用、注册。安装社区插件还需 Obsidian 允许社区插件（Restricted Mode 可能需要由用户在设置中关闭）。程序不会自动更改这些安全设置。
- CLI 在所选 Vault 目录作为工作目录运行，避免误操作其他 Vault。

## 全面审查的边界

- 官方社区目录匹配只说明找到相同插件 ID，不代表官方安全认证。
- GitHub 最近推送时间不是维护质量或安全性的保证。
- 静态关键词检查按稳定路径顺序处理 JavaScript 文件，默认最多扫描 500 个文件、单文件 2 MB、总读取 50 MB；达到上限或读取失败会报告跳过数量。部分扫描不能证明没有风险。
- 静态关键词检查可能误报，也可能漏掉混淆代码、动态加载、依赖包和运行时行为。
- 本工具不执行插件代码、不上传 Vault/笔记正文、不读取笔记内容。
- 网络核验会向 Obsidian 官方 GitHub 社区目录及 manifest 声明的 GitHub API 发起只读请求。
- 插件状态无法从配置文件可靠读取时，会标记为“未知”，不会猜测。

## 测试

```bash
python3 -m unittest discover -s tests -v
python3 -m py_compile obsidian_manager.py
bash -n obsidian_manager.sh
```

Windows、macOS、Linux 的真实安装路径测试仍需在对应系统上完成。

## 安全原则

默认只读；所有有副作用操作先说明再征求明确同意；拒绝或取消后停止。所有操作说明必须同时提供标准专业版与10岁儿童比喻版。详见 [SECURITY.md](SECURITY.md)。

## 许可证

GNU General Public License v3.0 only，见 [LICENSE](LICENSE)。


## 参与社区建设

欢迎所有人参与本项目：报告问题、测试不同平台、改善文档、翻译或提交代码都很有价值。普通贡献者无需仓库写入权限，可通过 Fork 和 Pull Request 提交修改。项目采用模块分工、核心审核、贡献者名单与积分认可制度。详情请阅读 [贡献指南](CONTRIBUTING.md)、[项目治理](GOVERNANCE.md) 和 [贡献者名单](CONTRIBUTORS.md)。

## Markdown 模板库

本项目提供可选的纯 Markdown 模板示例，覆盖日常记录、会议、研究文献、交易复盘与 AI Agent 任务/知识来源。模板不会自动安装插件、执行脚本或修改 Vault；请按需复制到自己的模板目录。

- [模板目录与使用说明](docs/template-catalog/README.md)
- [上游项目与许可来源记录](docs/template-catalog/SOURCES.md)
- [依赖与安全边界](docs/template-catalog/DEPENDENCIES.md)


## 官方 Obsidian Agent Skills

本项目新增独立的官方 Skills 管理器，用于识别并安装 Obsidian 官方团队维护的 [obsidianmd/obsidian-skills](https://github.com/obsidianmd/obsidian-skills)。**Skills 不是 Obsidian 社区插件**：它们为 Codex、Claude Code 等兼容 AI Agent 提供 Obsidian 专用操作能力，不提供模型或 API 额度。

查看本机 Agent CLI：

```bash
python3 obsidian_skills_manager.py --action status
```

安装示例（执行前必须输入完整的 `INSTALL` 确认）：

```bash
python3 obsidian_skills_manager.py --agent claude-code --action install
python3 obsidian_skills_manager.py --agent codex-cli --action install
```

Codex 添加 marketplace 后，还需在 Codex / ChatGPT 桌面端插件目录中选择并安装 Obsidian；管理器不会把添加 marketplace 误报为安装完成。Claude Code 支持官方 CLI 安装与更新命令。其他兼容 Agent 可通过官方说明使用 `npx skills add`。完整支持列表、隐私边界、移动端限制和验收清单见 [官方 Obsidian Agent Skills 集成说明](docs/ai-skills/README.md)。

管理器自身不会读取 Vault、笔记或 API Key，也不修改 `.obsidian/plugins`。但它启动的 Claude/Codex/npx 等外部子进程默认继承当前终端环境变量（可能包含 API Key/Token）、工作目录和当前用户权限，并可能访问该用户有权访问的文件及网络；固定参数和不使用 shell 不等于沙箱。执行前应使用不含敏感凭据的独立终端，并限制 Agent 的工作目录和工具权限。


## 20Y 网页与 YouTube 统一采集入口

20Y 提供本地 Markdown 采集笔记入口：

```bash
python3 tools/20y_capture.py "https://example.com/article" --vault "/path/to/Company-Hub" --title "文章标题"
python3 tools/20y_capture.py "https://youtu.be/VIDEO_ID" --vault "/path/to/Company-Hub"
```

默认保存到 Vault 的 `资料收藏/20Y/`，自动识别网页/YouTube，拒绝重复来源和不安全路径。网页正文由官方 [Obsidian Web Clipper](https://obsidian.md/help/web-clipper) 剪藏；YouTube 字幕由 YTranscript / YouTube Transcript Fetcher 提取；无可用字幕时再使用 Whisper。管理器不重写这些引擎，不抓取网络内容、不上传笔记、不调用云端 AI。完整流程、模板结构和隐私边界见 [20Y 工作流说明](docs/web-clipper/README.md)。
