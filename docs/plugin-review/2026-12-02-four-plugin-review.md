# 四个候选插件兼容性审查（2026-12-02）

本记录仅描述插件目录集成和初步兼容性，不代表已安装到任何 Vault，也不代表完成了真机验证。

## 上游核验

| 插件 | Obsidian 插件 ID | 上游仓库 | 最低 Obsidian 版本 | 上游平台声明 | 许可证 |
|---|---|---|---|---|---|
| Claudian | `realclaudian` | https://github.com/YishenTu/claudian | 1.13.0+ | Desktop only | MIT |
| Terminal | `terminal` | https://github.com/polyipseity/obsidian-terminal | 1.4.11+ | Desktop, Mobile | AGPL-3.0 |
| LanguageTool Integration | `obsidian-languagetool-plugin` | https://github.com/Clemens-E/obsidian-languagetool-plugin | 1.8.10+ | Desktop, Mobile | AGPL-3.0 |
| Whisper | `whisper` | https://github.com/nikdanilov/whisper-obsidian-plugin | 1.12.7+ | Desktop, Mobile | MIT |

## 与管理器现有插件的重叠和冲突

| 新增插件 | 可能重叠的现有插件 | 判断 |
|---|---|---|
| Claudian | Copilot、Large Language Models、官方 Obsidian Agent Skills | 与 Copilot 的 Agent 能力有明显功能重叠，但不是已知的直接代码冲突。Claudian 是桌面 Agent 工作台；Large Language Models 是模型聊天插件；官方 Skills 是 Agent 工作指引，不是社区插件。建议先选一个主要 Agent 工作台，避免多个 Agent 同时修改同一笔记。 |
| Terminal | Claudian、Copilot、Templater、CM Code Editor | 能力有交集：Agent/模板可触发命令，Terminal 负责交互式 Shell。没有证据表明必须互斥；应避免并发操作同一文件。Terminal 聚焦时会拦截部分 Obsidian 快捷键，需检查热键冲突。 |
| LanguageTool Integration | Obsidian 内置拼写检查、其他语法校对工具 | 不是与 LLM 聊天插件的直接冲突。可能与其他自动校对工具重复检查；自动检查会将文本发送到所选服务端。 |
| Whisper | Advanced Audio Recorder | 录音/转写/LLM 后处理功能明显重叠，属于功能重复而非已确认技术冲突。建议默认只选一个作为主要录音转写入口，避免重复录音按钮、重复转写流程和重复 API 费用。 |

## 安全与隐私

- Claudian：高风险 Agent。可读取、创建、编辑 Vault 文件并运行命令；提示词、附件、图像和工具输出会发送到所选模型/Agent 服务。要求用户先安装兼容 Agent harness。仅桌面端。
- Terminal：高风险命令执行入口。终端进程以当前用户权限运行；检查 profile 中的可执行文件和参数。移动端用途明显有限，不能视为完整桌面终端。
- LanguageTool Integration：只发送被检查的全文、选区或变更行，不等于上传整个 Vault。公共/付费端点属于云服务；可配置自托管服务器。Premium API Key 优先使用 Obsidian SecretStorage。
- Whisper：录音或上传音频会发送给所配置的 Whisper 兼容服务；启用 LLM 后处理时，转写文本也会发送给模型服务。检查 API 服务商、费用和敏感录音策略。

## 平台兼容性政策

上游声明不等于本项目的设备实测。Claudian 在 iOS/iPadOS/Android 标记为 incompatible（上游明确 Desktop only）；Windows/macOS 仍为 declared_unverified。Terminal、LanguageTool Integration 和 Whisper 的五个平台均为 declared_unverified。移动端安装器继续遵守现有策略：没有设备证据，不得标记 verified，也不得放行要求 verified 的自动安装流程。

## 集成范围

本 PR 在独立分支中完成插件目录/Release 订阅集成，并扩展管理器通用安全机制：功能重叠提醒、推荐分工、高风险插件知情确认、安装前备份、失败回滚和人工恢复命令。不会下载插件二进制、安装到 Company-Hub 或其他 Vault、写入 API Key，也不会修改 main。


## 管理器统一兼容性与安全安装规则

- 插件目录使用人工审核的 `capabilities`、`overlap_with`、`recommended_role`、`risk_level` 与 `default_enabled` 元数据。
- 管理器只对已明确标注的功能重叠发出提醒；提醒属于分工建议，不是技术冲突，不会禁止同时安装或启用。
- Whisper 与 Advanced Audio Recorder 建议分别作为备选/主要录音转写入口；Claudian 与 Copilot 建议只指定一个主要 Agent 工作台；Terminal 是交互式 Shell 入口，不取代 Agent 或代码编辑器。
- 高风险插件仍可由用户单独选择。Terminal 在安装/启用前说明它可以启动 Shell/系统进程、通常继承当前用户权限并可能访问 Vault 以外文件；管理器不自动执行命令，也不授予管理员权限。
- 用户授权后、执行写入前，管理器备份本批次涉及的插件目录和 `community-plugins.json`；失败时尝试恢复原状态，成功时保留备份。该回滚不覆盖笔记正文，也不恢复未选中的插件目录。
- 备份位于 Vault 同级的隐藏目录 `.<Vault名称>-plugin-manager-backups/`。回滚失败时会报告备份位置，供人工检查。
