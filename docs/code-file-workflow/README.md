# 在 Obsidian 中阅读、编辑和理解 Python 项目

本项目将成熟的第三方编辑器与已有的大模型插件组合使用，不重新开发 IDE，也不把第三方插件源码复制进 ObsidianPluginManager。

## 推荐组合

1. **CM Code Editor（`cm-code-editor`）**：在 Obsidian 内查看和编辑 `.py`、`.sql`、`.json`、`.sh` 等纯文本代码文件，提供语法高亮、行号、折叠、搜索替换和代码补全。
   - 上游：https://github.com/gapmiss/cm-code-editor
   - Obsidian 社区页：https://community.obsidian.md/plugins/cm-code-editor
   - 许可证：MIT
   - 上游 manifest：版本 0.1.11，最低 Obsidian 1.13.0，`isDesktopOnly=false`
   - 社区目录声明支持 Desktop 和 Mobile；本管理器尚未完成 Windows、macOS、iOS、iPadOS、Android 真机验证，因此五个平台均标记为 `declared_unverified`。
2. **Large Language Models（`large-language-models`）**：通过用户选择的云端或本地模型，对选定代码和上下文进行解释、问答与总结。
3. **Copilot（`copilot`）**：提供 AI 聊天与 Agent 工作流。Agent 可读写 Vault，启用写入能力前必须审查工具权限并做好 Git 备份。

## 推荐工作方式

- Obsidian：浏览代码目录、阅读/编辑小范围代码、链接代码说明和策略文档。
- GPT / 其他 LLM：对用户明确选定的文件或片段进行解释、架构梳理、风险检查和文档生成。
- VS Code + Python 环境：负责运行、调试、测试、依赖管理和 Git 冲突处理。

## 安全边界

- CM Code Editor 是文本编辑器，不会替你执行 Python，也不是完整 IDE。
- 编辑量化交易主程序前，先通过 Git 提交或备份；不要把 Obsidian 中的 AI 自动修改直接部署到实盘。
- 云端模型只会在用户发起请求并提供上下文时收到相应提示词/代码；避免发送 API 密钥、私钥、账户凭据和不必要的敏感配置。
- 不要把整个 Vault 或整个代码库默认发送给模型；优先选择需要分析的文件和最小必要上下文。
- 移动端声明不等于实机兼容。正式依赖前，分别在 iPhone、iPad、Android 设备上测试打开、编辑、保存、中文输入、键盘、同步冲突和大文件表现。

## 通过管理器安装

CM Code Editor 已加入 ObsidianPluginManager 的推荐插件目录。管理器仍会在运行时核对 Obsidian 官方社区目录、上游 GitHub 仓库、开源许可证和归档状态，并在一次明确授权后执行安装/启用。它不会静默安装或自动启用插件。
