# Plugin Intelligence（插件智能档案）

该模块复用项目已有的 `shared/plugin-catalog.json`，不另建一套重复的插件清单。它提供当前 Vault 安装/启用状态、官方目录匹配、分类、功能重叠关系，以及 GitHub 仓库公开指标。

## 使用

```bash
python3 plugin_intelligence.py "/path/to/YourVault" --output plugin-intelligence.json
python3 plugin_intelligence.py "/path/to/YourVault" --offline
```

## 字段和来源

- 本地状态：只读取 `.obsidian/plugins/*/manifest.json` 与 `.obsidian/community-plugins.json`。启用文件缺失或格式异常时，启用状态为 `null/unknown`，不猜测为禁用。
- 插件描述、能力、平台声明、风险、推荐角色：复用 `shared/plugin-catalog.json`。
- 官方目录：Obsidian 官方 `community-plugins.json`，只用于核对目录元数据，不等于官方安全认证。
- GitHub：使用已有管理器的只读 GitHub 仓库查询能力，采集 Stars、Forks、最近推送时间、归档状态、许可证；GitHub 的 `open_issues_count` 同时包含 Issue 与 PR，字段明确命名为合计，不冒充单独 Issue/PR 数。
- 下载统计和官方评分：暂不采集。官方下载统计 schema 尚未验证；Obsidian 官方也没有可在此模块中确认的统一评分字段。缺失值保持 unknown，不填 0。

## 分类和关系

分类由已审查目录中的 capabilities 映射得出。关系复用 `overlap_with`，展示为“功能部分重叠 / 待核验”，并明确 `conflict=not-established`。不能将同类、重叠或替代关系直接当成运行时冲突。真实运行时冲突和配置冲突必须有复现步骤、版本范围和证据后才能标记。

## 安全与限额

- 全流程只读，不安装、启用、更新、禁用或卸载插件。
- 不读取笔记正文，不读取或保存 API Key/Cookie。
- GitHub 查询是公开仓库元数据请求；默认复用现有只读查询层，不要求 Token，不把订阅 Token 自动挪作其他用途。
- 未安装不等于不兼容；manifest 声明不等于真实设备测试。
- 每个缺失值和请求错误都保留为 unknown/error。
