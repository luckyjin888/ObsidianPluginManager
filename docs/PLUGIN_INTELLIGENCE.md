# Plugin Intelligence（插件智能档案）

本模块提供只读插件情报目录：本地安装/启用状态、官方目录元数据、可用时的下载统计、分类与同类产品关系。不会安装、启用、更新、禁用或修改插件。

## 使用

```bash
python3 plugin_intelligence.py "/path/to/YourVault" --output plugin-intelligence.json
python3 plugin_intelligence.py "/path/to/YourVault" --offline
```

## 来源与字段

- 本地状态：只读取 `.obsidian/plugins/*/manifest.json` 与 `.obsidian/community-plugins.json`。
- 官方资料：Obsidian 官方 `community-plugins.json`。
- 下载统计：尝试官方 `community-plugin-stats.json`；不可用时保留错误，不把缺失写成 0。
- GitHub Stars/Forks/Issues/PR/提交活跃度：本版本未采集，不估算；后续应复用现有只读 GitHub Token 与缓存机制。
- 官方 Health/Review Scorecard：仅在获得可验证官方数据时展示，不伪造官方评分。

## 分类与产品关系

每个插件有一个主要分类、子分类和多个功能标签。产品关系区分 `direct-alternative`、`partial-overlap`、`complement`、`runtime-conflict`、`config-conflict`、`unknown`。种子关系仅为待核验线索，不代表已验证冲突；界面应展示依据、来源和验证日期。

## UI 建议

1. 基本信息：名称、ID、作者、版本、描述、官方链接。
2. 社区数据：下载量、Stars/Forks/Issues/PR、趋势；每项显示来源与采集时间。
3. 分类与同类产品：主分类、子分类、标签、替代/重叠/互补关系。
4. 差异比较：核心任务、独有功能、批量能力、模型、隐私、平台、维护、成本。
5. 安全与兼容：官方审核与管理器静态审查分开展示；平台状态区分 verified / declared_unverified / unknown / unsupported。
6. 本地状态：当前 Vault 是否安装/启用、版本、目录、扫描时间。

## 安全约束

- 未安装不等于不兼容；未知不等于不支持。
- 下载次数不等于独立用户数；Stars 不等于 Obsidian 用户评分；开放 Issues 不等于 Bug 数。
- 插件免费不代表模型/API 免费。
- 功能相似不等于冲突。
- 网络失败、缺失统计、权限不足均显示 unknown/error，不得填 0。
- 安装、启用、更新、卸载仍走原有用户确认和事务流程。
- 不保存 API Key、浏览器 Cookie 或笔记正文。