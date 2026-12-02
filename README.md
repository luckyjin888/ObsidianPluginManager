# ObsidianPluginManager

一个以安全、透明、用户确认优先为原则的 Obsidian 插件盘点与初步审查工具。

**版本：** 0.6.7  
**核心：** Python 3  
**启动入口：** macOS/Linux 使用 Bash；Windows 使用 PowerShell  
**许可证：** GNU GPL-3.0-only

## Plugin Intelligence（新增：只读插件智能档案）

新增独立的只读插件情报目录，可扫描指定 Vault 的插件安装/启用状态，并尝试补充 Obsidian 官方目录资料和官方下载统计；同时提供分类体系与同类产品关系线索。

```bash
python3 plugin_intelligence.py "/path/to/YourVault" --output plugin-intelligence.json
python3 plugin_intelligence.py "/path/to/YourVault" --offline
```

此模块不会安装、启用、更新、禁用或卸载插件。缺失的下载统计、GitHub Stars、官方评分等保持未知，不会伪造为 0；本版本尚未实现 GitHub Stars/Forks/Issues/PR 的 API enrichment，也尚未接入现有主菜单 UI。分类与替代关系是待核验线索，不代表已经验证冲突。详细字段、来源、关系类型和安全约束见 [Plugin Intelligence 说明](docs/PLUGIN_INTELLIGENCE.md)。

## 功能

- 运行时识别 macOS、Windows、Linux。
- 默认启动 Obsidian 并使用应用当前打开的 Vault。
- 读取插件 manifest 与启用状态。
- 可选联网核对 Obsidian 官方社区插件目录。
- 对插件 JavaScript 做关键词静态初筛；不把“没有命中规则”说成“安全”。
- 安装前核对官方社区目录、GitHub 源码仓库、许可证和归档状态。
- 安装与启用需要用户授权。
- 支持插件更新检查、QuickAdd 模板、多设备意愿清单和 20Y 采集工作流。

## 环境要求

- Python 3.10 或更高版本。
- 网络核验需要联网；离线时仍可进行本地目录和静态初筛。
- Obsidian CLI 功能需先在 Obsidian 设置中启用。