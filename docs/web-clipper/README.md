# 官方 Web Clipper + YouTube 字幕采集工作流

## 目标

把 Obsidian 官方 Web Clipper 与成熟的 YouTube 字幕插件组合使用。管理器负责发现、兼容性审查、安装说明和模板/工作流文档，不重写官方扩展，也不把浏览器扩展伪装成 Obsidian 社区插件。

## 工具分工

| 工具 | 负责什么 | 不负责什么 |
|---|---|---|
| 官方 Obsidian Web Clipper | 保存网页正文、选中文本、高亮、网页元数据；使用模板和站点规则整理 Markdown | 不保证提取 YouTube 完整字幕 |
| YouTube Transcript fetcher / YTranscript | 从 YouTube 获取字幕/转录文本、时间戳并保存到 Vault | 不替代通用网页剪藏 |
| Whisper | 对没有可用字幕的音频进行语音识别 | 不应默认重复处理已有高质量字幕 |
| 大模型工具 | 翻译、摘要、主题提炼、问答和知识整理 | 不应在未授权时把私人笔记发送到云端 |

## 推荐流程

1. 浏览网页或 YouTube 视频时，先用官方 Web Clipper 保存页面元数据、说明文字、重点段落和个人高亮。
2. 对 YouTube 视频，使用经审查的字幕插件另行提取完整字幕及时间戳。
3. 将网页剪藏笔记与字幕笔记互相链接；统一保存视频 URL、标题、频道、发布日期、语言和采集日期。
4. 只有视频没有可用字幕或字幕质量不足时，再考虑 Whisper 语音识别。
5. 用户明确选择后，才调用云端模型翻译或总结；在模板/安装说明中标明可能发送的文本、音频和服务商。

## 与管理器的集成边界

- Web Clipper 是 Obsidian 官方浏览器扩展，不是 Obsidian Community Plugin；不加入 `.obsidian/plugins/` 社区插件安装清单，也不通过 Obsidian CLI 安装。
- 管理器可以提供官方浏览器商店/帮助文档链接、跨浏览器安装说明、模板导入说明和工作流检查。
- 浏览器扩展的安装与权限由用户在 Chrome、Firefox、Safari 或 Edge 的扩展商店/设置中完成。
- Web Clipper 官方支持 Chrome/Chromium 浏览器、Firefox、Safari 和 Edge；Safari 扩展可用于 macOS、iOS、iPadOS。浏览器和设备的实际行为仍需按设备验证。
- Web Clipper 保存为 Markdown；默认不会把网页图片全部下载到本地，剪藏图片通常仍引用网页 URL。需要离线图片时应另行下载附件并检查版权/来源。
- 不要把“网页剪藏成功”误报为“字幕已提取”，也不要把“插件已收录”误报为“用户设备已安装”。

## 候选字幕插件审查

优先研究 YouTube Transcript fetcher 与 YTranscript。逐项核验官方社区插件 ID、上游仓库、许可证、最近发布、字幕获取方式、隐私/网络请求、时间戳、移动端声明和真实设备测试。功能重叠只提示用户选择主入口，不默认判定为冲突。

TranscriptPicked 属于外部网页服务候选，不作为 Obsidian 社区插件安装。只有在确认其服务条款、隐私政策、自动化/API 可用性和使用限制后，才考虑纳入外部工具目录。

## 官方资源

- Chrome Web Store: https://chromewebstore.google.com/detail/obsidian-web-clipper/cnjifjpddelmedmihgijeibhnjfabmlf
- 官方说明: https://obsidian.md/help/web-clipper
- 官方源码（MIT）: https://github.com/obsidianmd/obsidian-clipper

## 当前状态

本文档定义集成方案，不代表 Web Clipper 或字幕插件已安装到任何用户设备/Vault。浏览器扩展与社区插件分别管理、分别验证。
