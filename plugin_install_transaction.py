"""Backup and restore selected Obsidian plugin configuration before batch changes."""
from __future__ import annotations

import json
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path


def backup_vault_state(vault, plugin_ids):
    """Create a timestamped backup beside the Vault; reject symlinked targets."""
    vault = Path(vault).resolve()
    obsidian = vault / ".obsidian"
    plugin_root = obsidian / "plugins"
    if obsidian.is_symlink() or plugin_root.is_symlink():
        raise ValueError("Vault 的 .obsidian 或 plugins 目录是符号链接，拒绝备份")
    backup_root = vault.parent / ("." + vault.name + "-plugin-manager-backups")
    if backup_root.is_symlink():
        raise ValueError("备份根目录是符号链接，拒绝写入")
    backup_root.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    destination = backup_root / stamp
    destination.mkdir(mode=0o700)
    copied = []
    try:
        enabled = obsidian / "community-plugins.json"
        if enabled.is_symlink():
            raise ValueError("community-plugins.json 是符号链接，拒绝备份")
        if enabled.exists():
            shutil.copy2(enabled, destination / "community-plugins.json")
            copied.append("community-plugins.json")
        for plugin_id in sorted(set(plugin_ids)):
            if (not plugin_id or "/" in plugin_id or chr(92) in plugin_id
                    or plugin_id in {".", ".."}):
                raise ValueError("非法插件 ID：" + repr(plugin_id))
            source = plugin_root / plugin_id
            if source.is_symlink():
                raise ValueError("插件目录是符号链接，拒绝备份：" + plugin_id)
            if source.exists():
                if any(path.is_symlink() for path in source.rglob("*")):
                    raise ValueError("插件目录内部含符号链接，拒绝备份：" + plugin_id)
                (destination / "plugins").mkdir(exist_ok=True)
                shutil.copytree(source, destination / "plugins" / plugin_id, symlinks=False)
                copied.append("plugins/" + plugin_id)
        manifest = {
            "created_at": stamp,
            "vault": str(vault),
            "plugin_ids": sorted(set(plugin_ids)),
            "enabled_file_existed": enabled.exists(),
            "copied": copied,
        }
        (destination / "backup-manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + chr(10), encoding="utf-8"
        )
        return destination
    except Exception:
        shutil.rmtree(destination, ignore_errors=True)
        raise


def restore_vault_state(vault, backup_path):
    """Restore only the plugin folders and enabled-state file captured in a backup."""
    vault = Path(vault).resolve()
    backup_input = Path(backup_path)
    if backup_input.is_symlink():
        raise ValueError("备份目录是符号链接，拒绝恢复")
    backup = backup_input.resolve()
    expected_root = vault.parent / ("." + vault.name + "-plugin-manager-backups")
    if expected_root.is_symlink():
        raise ValueError("备份根目录是符号链接，拒绝恢复")
    if backup.parent != expected_root.resolve():
        raise ValueError("备份路径不在该 Vault 对应的备份目录内")
    manifest_path = backup / "backup-manifest.json"
    if not manifest_path.is_file() or manifest_path.is_symlink():
        raise ValueError("备份清单缺失或不安全")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if Path(manifest.get("vault", "")).resolve() != vault:
        raise ValueError("备份属于另一个 Vault，拒绝恢复")
    obsidian = vault / ".obsidian"
    plugin_root = obsidian / "plugins"
    if obsidian.is_symlink() or plugin_root.is_symlink():
        raise ValueError("Vault 的 .obsidian 或 plugins 目录是符号链接，拒绝恢复")
    plugin_ids = manifest.get("plugin_ids", [])
    if not isinstance(plugin_ids, list) or any(
        not isinstance(plugin_id, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]*", plugin_id)
        for plugin_id in plugin_ids
    ):
        raise ValueError("备份清单中的插件 ID 无效")
    copied = set(manifest.get("copied", []))
    # Remove newly-created state that did not exist before the transaction.
    if not manifest.get("enabled_file_existed", False):
        enabled_target = obsidian / "community-plugins.json"
        if enabled_target.is_symlink():
            raise ValueError("当前 community-plugins.json 是符号链接，拒绝回滚")
        enabled_target.unlink(missing_ok=True)
    copied_plugin_ids = {
        item.split("/", 1)[1] for item in copied if item.startswith("plugins/")
    }
    for plugin_id in plugin_ids:
        if plugin_id not in copied_plugin_ids:
            target = plugin_root / plugin_id
            if target.is_symlink():
                raise ValueError("目标插件目录是符号链接，拒绝回滚：" + plugin_id)
            if target.exists():
                shutil.rmtree(target)
    for relative in manifest.get("copied", []):
        if relative == "community-plugins.json":
            source = backup / relative
            target = obsidian / relative
            temporary = target.with_name(target.name + ".restore-tmp")
            shutil.copy2(source, temporary)
            temporary.replace(target)
        elif relative.startswith("plugins/"):
            plugin_id = relative.split("/", 1)[1]
            if not plugin_id or "/" in plugin_id or chr(92) in plugin_id:
                raise ValueError("备份包含非法插件 ID")
            source = backup / "plugins" / plugin_id
            target = plugin_root / plugin_id
            if target.is_symlink():
                raise ValueError("目标插件目录是符号链接，拒绝恢复：" + plugin_id)
            if target.exists():
                shutil.rmtree(target)
            shutil.copytree(source, target, symlinks=False)
        else:
            raise ValueError("备份中包含不允许的路径：" + relative)
    return True


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Restore an ObsidianPluginManager plugin backup.")
    parser.add_argument("--vault", required=True, help="Vault folder path")
    parser.add_argument("--backup", required=True, help="Exact timestamped backup folder path")
    args = parser.parse_args()
    try:
        restore_vault_state(args.vault, args.backup)
    except Exception as exc:
        print("恢复失败：" + str(exc))
        return 1
    print("已恢复备份中的插件目录与 community-plugins.json。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
