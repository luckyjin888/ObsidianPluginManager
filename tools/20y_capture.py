#!/usr/bin/env python3
"""20Y capture intake: create a safe, linked Markdown capture note in an Obsidian Vault.

This helper deliberately does not scrape websites, fetch YouTube captions, call AI
providers, or install browser extensions/plugins. Those jobs remain with the mature
official Web Clipper, reviewed transcript plugins, Whisper, and the user's chosen LLM.
"""
from __future__ import annotations

import argparse
import re
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

YOUTUBE_HOSTS = {"youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be", "www.youtu.be"}
DEFAULT_FOLDER = "资料收藏/20Y"


def classify_url(url: str, requested: str = "auto") -> str:
    if any(ord(char) < 32 or ord(char) == 127 for char in url):
        raise ValueError("链接不能包含换行符或控制字符。")
    parsed = urlparse(url.strip())
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("请输入完整的 http:// 或 https:// 链接。")
    detected = "youtube" if parsed.hostname and parsed.hostname.lower() in YOUTUBE_HOSTS else "web"
    if requested != "auto" and requested != detected:
        raise ValueError(f"链接识别为 {detected}，与指定类型 {requested} 不一致。")
    return detected if requested == "auto" else requested


def safe_slug(value: str, max_length: int = 72) -> str:
    value = re.sub(r"[\\/:*?\"<>|\x00-\x1f]", "-", value.strip())
    value = re.sub(r"\s+", "-", value)
    value = re.sub(r"-{2,}", "-", value).strip("-. ")
    return (value[:max_length].rstrip("-. ") or "未命名采集")


def clean_single_line(value: str) -> str:
    return re.sub(r"\\s+", " ", value).strip()


def quote_yaml(value: str) -> str:
    value = clean_single_line(value)
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'


def render_note(url: str, kind: str, title: str, captured_at: str) -> str:
    tool = "YTranscript / YouTube Transcript Fetcher" if kind == "youtube" else "Obsidian Web Clipper"
    if kind == "youtube":
        body = """## 视频信息
- 视频链接：
- 频道：
- 发布日期：
- 视频语言：

## 字幕 / 转录
> 使用已安装并审核过的 YouTube 字幕插件提取；保留时间戳。

## AI 整理（可选）
- 核心摘要：
- 关键观点：
- 重要论据：
- 可引用原文与时间戳：

## 关联网页剪藏
- 网页笔记：
"""
    else:
        body = """## 网页内容
> 使用官方 Obsidian Web Clipper 保存正文、选中文本和高亮；在此补充剪藏内容。

## 个人摘录
-

## AI 整理（可选）
- 核心摘要：
- 关键观点：
- 可行动信息：

## 关联视频 / 字幕
-
"""
    return (
        "---\n"
        f"title: {quote_yaml(title)}\n"
        f"source_url: {quote_yaml(url)}\n"
        f"capture_type: {kind}\n"
        f"capture_tool: {quote_yaml(tool)}\n"
        f"captured_at: {quote_yaml(captured_at)}\n"
        "capture_status: pending_content\n"
        "tags:\n  - 20Y\n"
        "---\n\n"
        f"# {title}\n\n"
        f"> 来源：{url}\n> 采集时间：{captured_at}\n> 推荐工具：{tool}\n\n"
        f"{body}\n"
    )


def find_duplicate(folder: Path, url: str) -> Path | None:
    needle = f"source_url: {quote_yaml(url)}"
    if not folder.exists():
        return None
    for path in folder.glob("*.md"):
        try:
            if needle in path.read_text(encoding="utf-8"):
                return path
        except OSError:
            continue
    return None


def create_capture(vault: Path, url: str, title: str = "", kind: str = "auto",
                   folder_name: str = DEFAULT_FOLDER, now: datetime | None = None) -> Path:
    resolved_vault = vault.expanduser().resolve()
    if not resolved_vault.is_dir():
        raise ValueError(f"Vault 目录不存在：{resolved_vault}")
    folder_rel = Path(folder_name)
    if folder_rel.is_absolute() or ".." in folder_rel.parts:
        raise ValueError("保存目录必须位于 Vault 内，不能使用绝对路径或 ..。")
    capture_type = classify_url(url, kind)
    folder = resolved_vault / folder_rel
    # Refuse symlinks in the destination path to avoid writing outside the Vault.
    current = resolved_vault
    for part in folder_rel.parts:
        current = current / part
        if current.is_symlink():
            raise ValueError(f"保存路径包含符号链接，已停止：{current}")
    folder.mkdir(parents=True, exist_ok=True)
    normalized_url = url.strip()
    duplicate = find_duplicate(folder, normalized_url)
    if duplicate:
        raise FileExistsError(f"该链接已经采集过：{duplicate}")
    timestamp = now or datetime.now().astimezone()
    captured_at = timestamp.isoformat(timespec="seconds")
    label = clean_single_line(title) or (urlparse(normalized_url).hostname or "网页资料")
    filename = f"{timestamp.strftime('%Y%m%d-%H%M%S')}-{safe_slug(label)}.md"
    destination = folder / filename
    if destination.exists():
        raise FileExistsError(f"目标笔记已存在，不覆盖：{destination}")
    content = render_note(normalized_url, capture_type, label, captured_at)
    # Exclusive create prevents accidental overwrite if another process races us.
    with destination.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(content)
    return destination


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="20Y：创建网页 / YouTube 采集笔记入口")
    parser.add_argument("url", help="网页或 YouTube 视频 URL")
    parser.add_argument("--vault", required=True, help="Obsidian Vault 的本地目录")
    parser.add_argument("--title", default="", help="笔记标题（可选）")
    parser.add_argument("--type", choices=("auto", "web", "youtube"), default="auto")
    parser.add_argument("--folder", default=DEFAULT_FOLDER, help=f"Vault 内保存目录（默认：{DEFAULT_FOLDER}）")
    args = parser.parse_args(argv)
    try:
        path = create_capture(Path(args.vault), args.url, args.title, args.type, args.folder)
    except (ValueError, FileExistsError, OSError) as exc:
        print(f"20Y 未创建笔记：{exc}", file=sys.stderr)
        return 2
    print(f"20Y 笔记已创建：{path}")
    print("下一步：网页使用官方 Web Clipper；YouTube 使用已审核的字幕插件。")
    print("本工具不会抓取网页/字幕、调用云端 AI 或安装插件。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
