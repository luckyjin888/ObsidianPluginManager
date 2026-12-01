# 官方 Obsidian Agent Skills 集成

**状态：** 第一阶段实现（独立管理脚本 + 文档）；不修改 Obsidian Vault，不把 Skills 当成社区插件安装。

## 1. 这是什么

[obsidianmd/obsidian-skills](https://github.com/obsidianmd/obsidian-skills) 是 Obsidian 官方 GitHub 组织维护的 Agent Skills 项目，遵循 Agent Skills specification。它为兼容的 AI Agent 提供 Obsidian 专用操作知识，不是 Obsidian 社区插件，也不提供 GPT/Claude 模型或 API 额度。

上游 README 当前列出七项技能：

| Skill | 用途 |
|---|---|
| `obsidian-markdown` | 按 Obsidian Flavored Markdown 规则创建/编辑笔记、wikilinks、embeds、callouts 和 properties |
| `obsidian-bases` | 创建和编辑 Bases（`.base`）文件、视图、筛选、公式和汇总 |
| `json-canvas` | 创建和编辑 JSON Canvas（`.canvas`）节点、连线和分组 |
| `obsidian-cli` | 通过 Obsidian CLI 操作 Vault，包括插件/主题开发 |
| `obsidian-headless` | 通过 Obsidian Headless 从命令行同步和发布 Vault |
| `defuddle` | 清理网页正文并提取 Markdown |
| `knap` | 根据 JSON/CSV 数据批量渲染 Markdown 模板 |

技能清单和安装命令以上游 README 为准；不要在本仓库复制上游 Skills 正文或第三方插件源码。

## 2. 官方支持的安装入口（按上游当前说明）

### Claude Code CLI

```sh
claude plugin marketplace add obsidianmd/obsidian-skills
claude plugin install obsidian@obsidian-skills
```

更新：

```sh
claude plugin update obsidian@obsidian-skills
```

### Codex / ChatGPT 桌面端

```sh
codex plugin marketplace add obsidianmd/obsidian-skills
```

添加 marketplace 后，还需要在 Codex 或 ChatGPT 桌面端的插件目录中选择并安装 Obsidian。不要把“添加 marketplace”误报为“Skills 已安装”。

ChatGPT 也可以通过官方插件目录添加 Obsidian 插件：[ChatGPT Obsidian plugin](https://chatgpt.com/plugins/plugins_6aee4fde227881919d61b034b1c31096)。官方 README 说明该插件可用于 ChatGPT、Codex 和 Dots。

### 其他兼容 Agent

```sh
npx skills add https://github.com/obsidianmd/obsidian-skills
```

该命令会交互式询问要安装到哪些 Agent。npx 会下载并运行 Skills CLI；执行前应确认信任 npm 工具链。

上游还列出以下 CLI 安装方式：

```sh
agy plugin install https://github.com/obsidianmd/obsidian-skills
hermes plugins install obsidian
kiro-cli powers install obsidian
```

Claude、Cursor、Grok Bot 等图形界面入口见上游 README。图形界面添加需要用户在对应产品内完成。

## 3. 本仓库新增的管理器

从项目根目录运行：

```sh
python3 obsidian_skills_manager.py
```

Windows：

```powershell
py -3 .\\obsidian_skills_manager.py
```

检查本机 Agent CLI 是否存在（只检查可执行文件，不代表 Skills 已安装）：

```sh
python3 obsidian_skills_manager.py --action status
```

安装示例：

```sh
python3 obsidian_skills_manager.py --agent claude-code --action install
python3 obsidian_skills_manager.py --agent codex-cli --action install
python3 obsidian_skills_manager.py --agent npx-skills --action install
```

Claude Code 更新示例：

```sh
python3 obsidian_skills_manager.py --agent claude-code --action update
```

所有写入操作均会先展示目标、命令和风险，并要求完整输入 `INSTALL`。拒绝确认时不执行。命令通过固定参数数组调用，不使用 shell、不接受用户任意命令；任一步失败即停止后续步骤。

## 4. 安全边界

- 管理器自身不读取 Vault 笔记、不扫描整个知识库、不收集 API Key/Token，也不把笔记上传到任何服务。
- **重要：这不代表被启动的外部 CLI 也受同样限制。** Claude Code、Codex、npx Skills CLI 等子进程默认以当前登录用户权限运行，并继承当前终端的环境变量（其中可能含 API Key/Token）、工作目录、标准输入输出；它们可访问该用户有权访问的文件及网络。固定参数和 `shell=False` 只能降低命令注入风险，不能构成沙箱或阻止子进程读取凭据。
- 运行安装前，应关闭含敏感 Token 的终端会话或使用不含这些变量的独立终端；确认 CLI/npm 包和上游仓库可信；将 Agent 的工作目录、文件访问和命令执行权限限制在必要范围。不要在包含 Company-Hub 交易策略、源代码或凭据的完整 Vault 上默认开放 Agent 权限。
- 安装只修改所选 AI Agent 自己的插件/技能配置目录，不修改 Obsidian 的 `.obsidian/plugins`、插件启用状态或笔记文件；但外部 Agent 本身仍可能拥有超出本管理器的权限。
- Skills 会指导 Agent 如何使用 Obsidian 文件格式和 CLI；实际可读写范围由 Agent 的工作目录、权限和工具授权决定。不要默认允许 Agent 访问整个 Company-Hub。
- `obsidian-cli` 与 `obsidian-headless` 的能力依赖本机是否安装/登录相应工具；安装 Skills 不会替你安装 Obsidian CLI、Headless 或模型。
- 官方 README 没有承诺 iPhone、iPad 和 Android 本地 CLI 安装流程。本管理脚本只管理当前电脑上的 Agent CLI；移动端应通过相应官方应用/插件目录提供的功能另行验证，不能把桌面 CLI 支持等同于移动端支持。
- 官方技能不保证 AI 答案正确，也不提供模型订阅、API 额度或本地模型。

## 5. 验收清单

- [x] 上游仓库与安装命令按官方 README 核对。
- [x] Claude Code CLI 安装/更新命令纳入脚本。
- [x] Codex 只添加 marketplace，并明确后续 GUI 安装步骤。
- [x] npx Skills CLI、Antigravity、Hermes、Kiro 命令纳入白名单。
- [x] 检测 CLI 与 Skills 已安装状态明确区分。
- [x] 安装前要求明确确认；命令不经过 shell；失败即停止。
- [x] 明确披露子进程继承环境变量、当前用户权限和文件/网络访问能力；不宣称沙箱隔离。
- [ ] 在 macOS 上分别验证 Claude Code 和 Codex 的真实安装。
- [ ] 在 Windows 上验证 CLI 路径和交互式 npx 安装。
- [ ] 对 Claude Code/Codex 的实际 Vault 访问权限做独立安全测试。
- [ ] 验证 ChatGPT / iOS / iPadOS / Android 对官方插件入口的可用性。

## 上游来源

- [Obsidian 官方 Skills 仓库](https://github.com/obsidianmd/obsidian-skills)
- [Agent Skills specification](https://agentskills.io/specification)
- [Obsidian CLI 文档](https://help.obsidian.md/cli)
