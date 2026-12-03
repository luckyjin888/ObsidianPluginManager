#!/usr/bin/env python3
# GPL-3.0-only
"""Read-only Obsidian and community-plugin version comparison.

Updates are delegated to Obsidian's supported updater UI. This module never
overwrites an application bundle or a running plugin directory.
"""
from __future__ import annotations
import concurrent.futures, html, json, re, urllib.parse, urllib.request
from pathlib import Path

OBSIDIAN_CHANGELOG_URL = "https://obsidian.md/changelog/"
COMMUNITY_REGISTRY_URL = "https://raw.githubusercontent.com/obsidianmd/obsidian-releases/master/community-plugins.json"
USER_AGENT = "ObsidianPluginManager-VersionCheck/1.0"
TIMEOUT = 12
MAX_RESPONSE_BYTES = 8 * 1024 * 1024
VERSION_RE = re.compile(r"^v?(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-([0-9A-Za-z.-]+))?(?:\+[0-9A-Za-z.-]+)?$")
REPOSITORY_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")


def parse_version(value: str):
    if not isinstance(value, str):
        return None
    match = VERSION_RE.fullmatch(value.strip())
    if not match:
        return None
    prerelease = tuple(match.group(4).split(".")) if match.group(4) else None
    return (int(match.group(1)), int(match.group(2)), int(match.group(3)), prerelease)


def compare_versions(installed: str, latest: str) -> int | None:
    """Return -1 if installed is older, 0 if equal, 1 if newer; None if unknown."""
    left, right = parse_version(installed), parse_version(latest)
    if left is None or right is None:
        return None
    if left[:3] != right[:3]:
        return -1 if left[:3] < right[:3] else 1
    a, b = left[3], right[3]
    if a is None or b is None:
        if a is None and b is None:
            return 0
        return 1 if a is None else -1
    for x, y in zip(a, b):
        if x == y:
            continue
        x_num, y_num = x.isdigit(), y.isdigit()
        if x_num and y_num:
            return -1 if int(x) < int(y) else 1
        if x_num != y_num:
            return -1 if x_num else 1
        return -1 if x < y else 1
    if len(a) == len(b):
        return 0
    return -1 if len(a) < len(b) else 1


def _read_url(url: str, *, max_bytes: int = MAX_RESPONSE_BYTES) -> tuple[bytes, str]:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        payload = response.read(max_bytes + 1)
        if len(payload) > max_bytes:
            raise ValueError("远程响应超过安全读取上限。")
        return payload, response.geturl()


def extract_latest_stable_desktop_version(changelog_html: str) -> str:
    """Read the newest public Desktop release, excluding Catalyst previews."""
    plain = html.unescape(re.sub(r"<[^>]*>", " ", changelog_html))
    plain = re.sub(r"\s+", " ", plain)
    matches = re.findall(
        r"(?<![0-9])((?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)(?:-[0-9A-Za-z.-]+)?)\s+Desktop\s+public\b",
        plain, flags=re.IGNORECASE,
    )
    if not matches:
        raise ValueError("官方更新日志中没有找到公开稳定版 Desktop 版本。")
    return matches[0]


def fetch_latest_obsidian_version() -> str:
    payload, _ = _read_url(OBSIDIAN_CHANGELOG_URL)
    return extract_latest_stable_desktop_version(payload.decode("utf-8", errors="replace"))


def fetch_community_registry() -> dict[str, dict]:
    payload, _ = _read_url(COMMUNITY_REGISTRY_URL)
    data = json.loads(payload.decode("utf-8"))
    if not isinstance(data, list):
        raise ValueError("Obsidian 官方社区插件目录格式无效。")
    return {item["id"]: item for item in data if isinstance(item, dict) and isinstance(item.get("id"), str)}


def fetch_latest_plugin_release_version(repository: str) -> str:
    """Resolve GitHub's latest stable-release redirect without API or token."""
    if not isinstance(repository, str) or not REPOSITORY_RE.fullmatch(repository):
        raise ValueError("插件仓库地址格式无效。")
    request = urllib.request.Request(f"https://github.com/{repository}/releases/latest", headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        final_url = response.geturl()
    parsed = urllib.parse.urlparse(final_url)
    expected = f"/{repository}/releases/tag/"
    if parsed.scheme != "https" or parsed.netloc.lower() != "github.com" or not parsed.path.startswith(expected):
        raise ValueError("仓库没有可识别的公开稳定 Release。")
    tag = urllib.parse.unquote(parsed.path[len(expected):]).strip("/")
    if not tag or parse_version(tag) is None:
        raise ValueError("最新 Release 标签不是受支持的语义化版本。")
    return tag.removeprefix("v")


def inspect_installed_plugins(vault: str | Path, *, registry_loader=fetch_community_registry,
                              release_lookup=fetch_latest_plugin_release_version) -> list[dict]:
    """Compare local manifests with public stable GitHub Releases for official plugins."""
    root = Path(vault).expanduser() / ".obsidian" / "plugins"
    if root.is_symlink():
        raise ValueError("Vault 的 .obsidian/plugins 是符号链接，拒绝扫描。")
    if not root.is_dir():
        return []
    registry = registry_loader()
    candidates = []
    for directory in sorted(root.iterdir(), key=lambda path: path.name.casefold()):
        if directory.is_symlink() or not directory.is_dir():
            continue
        manifest_path = directory / "manifest.json"
        if manifest_path.is_symlink() or not manifest_path.is_file():
            continue
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError):
            continue
        if not isinstance(manifest, dict) or manifest.get("id") != directory.name:
            continue
        installed = manifest.get("version")
        entry = registry.get(directory.name)
        repository = entry.get("repo") if isinstance(entry, dict) else None
        candidates.append({
            "id": directory.name,
            "name": entry.get("name", directory.name) if isinstance(entry, dict) else directory.name,
            "installed_version": installed if isinstance(installed, str) else None,
            "repository": repository if isinstance(repository, str) else None,
        })

    def check(item: dict) -> dict:
        result = dict(item)
        repository, installed = result.get("repository"), result.get("installed_version")
        if not repository:
            result.update({"latest_version": None, "status": "unknown", "reason": "不在官方社区插件目录中"})
            return result
        try:
            latest = release_lookup(repository)
        except Exception as exc:
            result.update({"latest_version": None, "status": "unknown", "reason": str(exc)})
            return result
        result["latest_version"] = latest
        comparison = compare_versions(installed or "", latest)
        if comparison is None:
            result.update({"status": "unknown", "reason": "安装版本或最新版本不是受支持的语义化版本"})
        elif comparison < 0:
            result.update({"status": "update_available", "reason": "发现较新的稳定版"})
        elif comparison > 0:
            result.update({"status": "newer_than_release", "reason": "本地版本高于最新公开稳定 Release（可能是测试版或自编译版）"})
        else:
            result.update({"status": "current", "reason": "版本一致"})
        return result

    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        return list(pool.map(check, candidates))


def build_version_report(installed_app_version: str, latest_app_version: str, plugins: list[dict]) -> dict:
    comparison = compare_versions(installed_app_version, latest_app_version)
    status = "unknown" if comparison is None else "update_available" if comparison < 0 else "newer_than_release" if comparison > 0 else "current"
    return {"app": {"installed_version": installed_app_version, "latest_version": latest_app_version, "status": status}, "plugins": plugins}


def print_version_report(report: dict, output=print) -> None:
    labels = {"current": "通过（版本一致）", "update_available": "需要更新",
              "newer_than_release": "本地版本较新", "unknown": "无法确认"}
    app = report["app"]
    output("\n【Obsidian 本体版本】")
    output(f"当前安装：{app['installed_version']}；官方最新稳定版：{app['latest_version']}；结果：{labels.get(app['status'], '无法确认')}")
    output("\n【已安装社区插件版本】")
    if not report["plugins"]:
        output("未发现可读取版本信息的已安装社区插件。")
    for item in report["plugins"]:
        output(f"- {item['name']}（{item['id']}）：安装 {item.get('installed_version') or '未知'}；最新稳定版 {item.get('latest_version') or '未知'}；{labels.get(item['status'], '无法确认')}；{item.get('reason', '')}")
    if app["status"] == "update_available":
        output("Obsidian 更新方式：设置 → 常规 → 检查更新 → 按官方提示重新启动。")
    if any(item["status"] == "update_available" for item in report["plugins"]):
        output("插件更新方式：设置 → 第三方插件 → 检查更新 → 检查完成后选择“全部更新”或逐个更新。")
    output("安全边界：版本检查只读；更新交给 Obsidian 官方更新器，不直接覆盖应用包或正在运行的插件文件。")
