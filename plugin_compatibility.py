"""Advisory overlap analysis for reviewed plugin catalogue metadata."""
from __future__ import annotations


def analyze_plugin_compatibility(plugins, selected_ids=None):
    """Find reviewed functional overlaps; overlap is never a hard installation conflict."""
    selected = set(selected_ids or ())
    by_id = {item["id"]: item for item in plugins if item.get("id")}
    scope = [item for item in plugins if not selected or item["id"] in selected]
    notices = []
    seen = set()
    for item in scope:
        for other_id in item.get("overlap_with", []):
            other = by_id.get(other_id)
            if other is None or (selected and other_id not in selected):
                continue
            pair = tuple(sorted((item["id"], other_id)))
            if pair in seen:
                continue
            seen.add(pair)
            notices.append({
                "plugin_ids": list(pair),
                "names": [by_id[key].get("name", key) for key in pair],
                "shared_capabilities": sorted(
                    set(item.get("capabilities", [])) & set(other.get("capabilities", []))
                ),
                "recommended_roles": {
                    item["id"]: item.get("recommended_role"),
                    other_id: other.get("recommended_role"),
                },
                "severity": "functional_overlap",
                "blocking": False,
            })
    return notices


def format_overlap_notices(notices):
    lines = []
    for notice in notices:
        lines.append("功能重叠提示：" + " / ".join(notice["names"]))
        lines.append("  这是分工建议，不是安装冲突；你仍可同时安装和启用。")
        for plugin_id, role in notice["recommended_roles"].items():
            if role:
                lines.append(f"  - {plugin_id}：建议分工为「{role}」")
    return lines
