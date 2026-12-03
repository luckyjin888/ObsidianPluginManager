#!/usr/bin/env python3
"""Read-only Obsidian plugin intelligence, reusing the reviewed shared catalogue."""
from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable
from urllib.request import Request, urlopen

REGISTRY_URL = "https://raw.githubusercontent.com/obsidianmd/obsidian-releases/master/community-plugins.json"
USER_AGENT = "ObsidianPluginManager-PluginIntelligence/1.1"

TAXONOMY = {
    "ai-assistant": {"label": "AI 助手与 Agent", "keywords": {"llm-chat", "ai-agent", "ai-summarization", "vault-editing"}},
    "knowledge-management": {"label": "知识管理", "keywords": {"knowledge-qa", "knowledge-graph", "linking", "tagging"}},
    "capture": {"label": "内容采集", "keywords": {"capture", "quick-capture", "youtube-caption-fetch", "timestamped-transcript", "web-clipping", "transcript-search"}},
    "automation": {"label": "自动化与模板", "keywords": {"automation", "templates", "commands", "workflow"}},
    "file-reading": {"label": "文件与文档", "keywords": {"pdf-reading", "pdf-annotation", "office", "attachments"}},
    "code": {"label": "代码编辑与展示", "keywords": {"code-editing", "codeblock-rendering", "code-execution", "markdown-formatting"}},
    "sync-backup": {"label": "同步与备份", "keywords": {"version-control", "sync", "backup"}},
    "productivity": {"label": "任务与效率", "keywords": {"task-management", "calendar", "table-editing"}},
    "media": {"label": "音频、视频与图像", "keywords": {"audio-recording", "speech-to-text", "drawing", "whiteboard"}},
    "language": {"label": "语言与写作", "keywords": {"spellcheck", "grammar-check", "translation", "writing"}},
    "developer-tools": {"label": "终端与开发工具", "keywords": {"terminal", "shell-execution"}},
}


def request_json(url: str, timeout: int = 15) -> Any:
    request = Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urlopen(request, timeout=timeout) as response:
        payload = response.read(8 * 1024 * 1024 + 1)
    if len(payload) > 8 * 1024 * 1024:
        raise ValueError("上游 JSON 超过 8 MiB 安全读取上限")
    return json.loads(payload.decode("utf-8"))


def scan_installed_plugins(vault: Path) -> list[dict[str, Any]]:
    root = vault / ".obsidian" / "plugins"
    enabled_path = vault / ".obsidian" / "community-plugins.json"
    try:
        raw = json.loads(enabled_path.read_text(encoding="utf-8")) if enabled_path.is_file() and not enabled_path.is_symlink() else None
        enabled = set(raw) if isinstance(raw, list) and all(isinstance(x, str) for x in raw) else None
    except (OSError, ValueError):
        enabled = None
    found = []
    if not root.is_dir() or root.is_symlink():
        return found
    for folder in sorted(root.iterdir()):
        if folder.is_symlink() or not folder.is_dir():
            continue
        manifest_path = folder / "manifest.json"
        if manifest_path.is_symlink() or not manifest_path.is_file():
            continue
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not isinstance(manifest, dict) or not isinstance(manifest.get("id"), str):
            continue
        plugin_id = manifest["id"]
        found.append({
            "id": plugin_id, "name": manifest.get("name", plugin_id),
            "version": manifest.get("version"), "author": manifest.get("author"),
            "description": manifest.get("description"), "installed": True,
            "enabled": (plugin_id in enabled) if enabled is not None else None,
            "status_known": enabled is not None, "local_path": str(folder),
            "status_source": "local manifest + community-plugins.json",
        })
    return found


def load_reviewed_catalog(catalog_path: Path) -> list[dict[str, Any]]:
    if catalog_path.is_symlink() or not catalog_path.is_file():
        return []
    data = json.loads(catalog_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("plugins"), list):
        raise ValueError("shared/plugin-catalog.json 格式无效")
    return [item for item in data["plugins"] if isinstance(item, dict) and isinstance(item.get("id"), str)]


def matching_categories(capabilities: list[str]) -> list[str]:
    tags = set(capabilities)
    return [category for category, item in TAXONOMY.items() if tags & item["keywords"]]


def classify(capabilities: list[str]) -> tuple[str, str]:
    tags = set(capabilities)
    categories = matching_categories(capabilities)
    if not categories:
        return "uncategorized", "unclassified"
    category = categories[0]
    matched = tags & TAXONOMY[category]["keywords"]
    return category, sorted(matched)[0]


def relation_records(plugins: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_id = {item["id"]: item for item in plugins}
    pairs: dict[tuple[str, str], dict[str, Any]] = {}
    for item in plugins:
        for other_id in item.get("overlap_with", []):
            if other_id not in by_id or other_id == item["id"]:
                continue
            pair = tuple(sorted((item["id"], other_id)))
            left, right = by_id[pair[0]], by_id[pair[1]]
            pairs[pair] = {
                "plugin_ids": list(pair),
                "names": [left.get("name", pair[0]), right.get("name", pair[1])],
                "relation": "partial-overlap",
                "evidence_status": "curated-unverified",
                "shared_capabilities": sorted(set(left.get("capabilities", [])) & set(right.get("capabilities", []))),
                "recommended_roles": {pair[0]: left.get("recommended_role"), pair[1]: right.get("recommended_role")},
                "conflict": "not-established",
                "source": "shared/plugin-catalog.json:overlap_with",
            }
    return list(pairs.values())



def compare_same_category(plugins: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Create evidence-labelled pairwise comparisons for plugins in the same category."""
    from itertools import combinations

    groups: dict[str, list[dict[str, Any]]] = {}
    for item in plugins:
        categories = item.get("categories") or [item.get("category", "uncategorized")]
        for category in categories:
            if category != "uncategorized":
                groups.setdefault(category, []).append(item)

    comparisons = []
    for category, members in sorted(groups.items()):
        for left, right in combinations(sorted(members, key=lambda row: row["id"]), 2):
            left_caps = set(left.get("capabilities", []))
            right_caps = set(right.get("capabilities", []))
            left_platforms = left.get("platforms", {})
            right_platforms = right.get("platforms", {})
            platform_differences = {}
            for platform in sorted(set(left_platforms) | set(right_platforms)):
                a = (left_platforms.get(platform) or {}).get("status", "unknown")
                b = (right_platforms.get(platform) or {}).get("status", "unknown")
                if a != b:
                    platform_differences[platform] = {left["id"]: a, right["id"]: b}
            comparisons.append({
                "category": category,
                "plugin_ids": [left["id"], right["id"]],
                "names": [left.get("name", left["id"]), right.get("name", right["id"])],
                "shared_capabilities": sorted(left_caps & right_caps),
                "unique_capabilities": {
                    left["id"]: sorted(left_caps - right_caps),
                    right["id"]: sorted(right_caps - left_caps),
                },
                "recommended_roles": {
                    left["id"]: left.get("recommended_role"),
                    right["id"]: right.get("recommended_role"),
                },
                "risk_levels": {
                    left["id"]: left.get("risk_level", "unknown"),
                    right["id"]: right.get("risk_level", "unknown"),
                },
                "platform_differences": platform_differences,
                "relationship": "same-category-different-scope",
                "evidence_status": "derived-from-reviewed-project-catalogue",
                "conflict": "not-established",
            })
    return comparisons


def build_catalog(
    vault: Path,
    enrich: bool = True,
    catalog_path: Path | None = None,
    repo_fetcher: Callable[[str], dict[str, Any] | None] | None = None,
    registry_loader: Callable[[], Any] | None = None,
) -> dict[str, Any]:
    base = catalog_path or Path(__file__).resolve().parent / "shared" / "plugin-catalog.json"
    reviewed = load_reviewed_catalog(base)
    local = scan_installed_plugins(vault)
    local_by_id = {item["id"]: item for item in local}
    records = []
    for source in reviewed:
        item = dict(source)
        category, subcategory = classify(item.get("capabilities", []))
        item["category"] = category
        item["categories"] = matching_categories(item.get("capabilities", []))
        item["subcategory"] = subcategory
        item["installed"] = item["id"] in local_by_id
        item["enabled"] = local_by_id.get(item["id"], {}).get("enabled") if item["id"] in local_by_id else False
        item["local"] = local_by_id.get(item["id"])
        records.append(item)
    known = {item["id"] for item in records}
    for item in local:
        if item["id"] not in known:
            records.append({
                **item, "category": "uncategorized", "subcategory": "unclassified",
                "capabilities": [], "overlap_with": [], "relationship_status": "unknown",
            })

    errors: list[str] = []
    registry_count = None
    if enrich:
        try:
            registry = registry_loader() if registry_loader else request_json(REGISTRY_URL)
            if isinstance(registry, dict):
                upstream = registry
            elif isinstance(registry, list):
                upstream = {x.get("id"): x for x in registry if isinstance(x, dict) and isinstance(x.get("id"), str)}
            else:
                raise ValueError("官方目录根节点既不是数组也不是 ID 映射")
            registry_count = len(upstream)
            for item in records:
                entry = upstream.get(item["id"])
                if entry:
                    item["official"] = {key: entry.get(key) for key in (
                        "name", "author", "description", "repo", "version",
                        "minAppVersion", "isDesktopOnly",
                    )}
                    item["official_registry"] = "found"
                else:
                    item["official_registry"] = "not-found"
        except Exception as exc:
            errors.append(f"official_registry: {type(exc).__name__}: {exc}")

        if repo_fetcher:
            for item in records:
                url = item.get("upstream_url")
                match = re.search(r"github\.com/([^/]+/[^/#?]+)", url or "")
                if not match:
                    continue
                repo = match.group(1).removesuffix(".git")
                try:
                    info = repo_fetcher(repo)
                    if isinstance(info, dict):
                        item["github"] = {
                            "repository": info.get("full_name", repo),
                            "stars": info.get("stargazers_count"),
                            "forks": info.get("forks_count"),
                            "open_issues_and_prs": info.get("open_issues_count"),
                            "pushed_at": info.get("pushed_at"),
                            "archived": info.get("archived"),
                            "license_spdx": (info.get("license") or {}).get("spdx_id"),
                            "source": "GitHub REST GET /repos/{owner}/{repo}",
                        }
                except Exception as exc:
                    errors.append(f"github:{repo}: {type(exc).__name__}: {exc}")

    return {
        "schema_version": 2,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "vault": str(vault),
        "sources": {
            "local": "Vault .obsidian/plugins/*/manifest.json and community-plugins.json",
            "reviewed_catalog": str(base),
            "official_registry": REGISTRY_URL,
            "github": "GitHub public repository REST metadata; unauthenticated unless existing caller supplies auth",
        },
        "registry_plugin_count": registry_count,
        "taxonomy": {key: {"label": value["label"], "keywords": sorted(value["keywords"])} for key, value in TAXONOMY.items()},
        "plugins": records,
        "relationships": relation_records(reviewed),
        "category_comparisons": compare_same_category(records),
        "data_quality": {
            "errors": errors,
            "unknown_is_not_zero": True,
            "github_open_issues_and_prs_is_combined": True,
            "github_issue_and_pr_counts_separate": "not-collected",
            "official_review_score": "not-published-or-not-verified",
            "download_stats": "not-collected-until-official-schema-is-validated",
            "relationship_warning": "curated overlap is not proof of a runtime/configuration conflict",
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Read-only Obsidian plugin intelligence catalogue")
    parser.add_argument("vault", type=Path)
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = build_catalog(args.vault.expanduser(), enrich=not args.offline)
    output = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        args.output.write_text(output + "\n", encoding="utf-8")
        print("已生成只读插件档案：" + str(args.output))
    else:
        print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
