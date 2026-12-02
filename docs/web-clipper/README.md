# 20Y：统一采集入口与成熟工具工作流

## 目标与边界

20Y 提供一个统一的本地采集入口和一致的 Markdown 笔记结构。它不重新实现网页解析、YouTube 字幕抓取或语音识别：这些工作继续交给成熟工具。

- 网页正文、选中文本和高亮：官方 Obsidian Web Clipper 浏览器扩展。
- YouTube 字幕和时间戳：将成熟的 YTranscript（`ytranscript`）作为默认推荐；也可选 YouTube Transcript Fetcher（功能更丰富，含可选 AI 清理/摘要，但会向所选模型服务发送内容）。YTranscript 直接向 YouTube 获取字幕，不需要单独 API Key。
- 无可用字幕或字幕质量差：再使用 Whisper。
- 翻译、摘要、观点提取：用户选择并授权的现有 LLM 插件/服务。
- 管理器内的 `tools/20y_capture.py`：识别链接类型、在 Vault 内安全创建统一 Markdown 采集笔记、检测重复来源链接；不访问网络、不调用模型、不安装插件。

## 使用方法

在项目仓库根目录运行：

```bash
python3 tools/20y_capture.py "https://example.com/article" --vault "/绝对路径/Company-Hub" --title "文章标题"
python3 tools/20y_capture.py "https://youtu.be/VIDEO_ID" --vault "/绝对路径/Company-Hub"
```

默认保存到 Vault 内的 `资料收藏/20Y/`。也可通过 `--folder` 指定 Vault 内其他相对目录。脚本拒绝绝对路径、目录穿越和目标路径中的符号链接；同一目录内发现相同 `source_url` 时拒绝重复创建，不覆盖现有笔记。

## 采集步骤

### 网页

1. 用 20Y 命令创建网页采集笔记。
2. 在浏览器打开来源网址，使用官方 Web Clipper 将正文/高亮剪藏到 Vault。
3. 将剪藏正文放入对应笔记，补充个人摘录与摘要。
4. 如 Web Clipper 生成了独立笔记，在两份笔记之间添加双向链接。

### YouTube

1. 用 20Y 命令创建视频采集笔记。
2. 使用 YTranscript（推荐）或 YouTube Transcript Fetcher 提取字幕及时间戳。YTranscript 在移动端可通过命令读取剪贴板中的 YouTube 链接或手动输入，并把带可点击时间戳的字幕插入当前笔记；桌面端另有侧边栏。
3. 将字幕保存或关联到视频采集笔记。
4. 仅当没有可用字幕或字幕质量不佳时使用 Whisper。
5. 用户明确授权后，再用现有 LLM 生成摘要、翻译和观点整理。

## 平台与隐私

Web Clipper 是浏览器扩展，不是 Obsidian Community Plugin；不能通过本项目的社区插件安装器安装。浏览器商店安装和权限授权由用户完成。YTranscript 需通过管理器的社区插件清单安装/启用；上游声明支持桌面和移动端，但本项目五个平台状态仍为 declared_unverified。YTranscript、YouTube Transcript Fetcher、Whisper 的移动端可用性必须按实际设备验证，目录声明不等于真机验证。

20Y 本地入口只读写用户指定 Vault 内的 Markdown 文件，不发起网络请求、不上传笔记、不读取 API Key、不执行 Shell 命令。云端 AI、字幕服务和 Whisper 模型各自的数据处理边界取决于用户选用的插件和服务商，必须单独授权。

## 完成边界

本地统一入口、笔记模板、链接分类和重复来源检测由本项目提供。真正的网页正文剪藏、YouTube 字幕提取和语音识别由上游工具完成；需要分别安装/配置并在 Mac、iPhone、iPad、Android 实机验证。不可把生成了采集笔记骨架误报为网页/字幕内容已经抓取。
