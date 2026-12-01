#!/usr/bin/env python3
# GPL-3.0-only
"""Consent-first installer for the official Obsidian Agent Skills."""
from __future__ import annotations

import argparse
import shutil
import subprocess
from dataclasses import dataclass
from typing import Sequence

UPSTREAM_REPO = "obsidianmd/obsidian-skills"
UPSTREAM_URL = f"https://github.com/{UPSTREAM_REPO}"


@dataclass(frozen=True)
class Agent:
    key: str
    label: str
    executable: str
    install_commands: tuple[tuple[str, ...], ...]
    update_commands: tuple[tuple[str, ...], ...] = ()
    note: str = ""


AGENTS: dict[str, Agent] = {
    "claude-code": Agent(
        key="claude-code",
        label="Claude Code CLI",
        executable="claude",
        install_commands=(
            ("claude", "plugin", "marketplace", "add", UPSTREAM_REPO),
            ("claude", "plugin", "install", "obsidian@obsidian-skills"),
        ),
        update_commands=(("claude", "plugin", "update", "obsidian@obsidian-skills"),),
    ),
    "codex-cli": Agent(
        key="codex-cli",
        label="Codex CLI / ChatGPT desktop",
        executable="codex",
        install_commands=(("codex", "plugin", "marketplace", "add", UPSTREAM_REPO),),
        note="添加市场后，还需在 Codex 或 ChatGPT 桌面端的插件目录中选择并安装 Obsidian。",
    ),
    "npx-skills": Agent(
        key="npx-skills",
        label="其他兼容 Skills 的 Agent（npx skills）",
        executable="npx",
        install_commands=(("npx", "skills", "add", UPSTREAM_URL),),
        note="npx 会下载并运行 Skills CLI；随后由它交互式询问要安装到哪些 Agent。",
    ),
    "antigravity": Agent(
        key="antigravity",
        label="Antigravity CLI",
        executable="agy",
        install_commands=(("agy", "plugin", "install", UPSTREAM_URL),),
    ),
    "hermes": Agent(
        key="hermes",
        label="Hermes Agent",
        executable="hermes",
        install_commands=(("hermes", "plugins", "install", "obsidian"),),
    ),
    "kiro": Agent(
        key="kiro",
        label="Kiro CLI",
        executable="kiro-cli",
        install_commands=(("kiro-cli", "powers", "install", "obsidian"),),
    ),
}

MANUAL_GUIDANCE = {
    "chatgpt": "在 ChatGPT 插件目录搜索并添加官方 Obsidian 插件；官方说明该插件可用于 ChatGPT、Codex 和 Dots。",
    "claude-web": "在 Claude 官方插件目录添加 Obsidian 插件。",
    "cursor": "在 Cursor Marketplace 安装 Obsidian 插件。",
    "grok": "在 Grok Bot 的官方插件页面添加 Obsidian。",
}


def detect_agents(which=shutil.which) -> dict[str, str | None]:
    """Return executable paths; presence is not proof that the plugin is installed."""
    return {key: which(agent.executable) for key, agent in AGENTS.items()}


def commands_for(agent_key: str, action: str) -> tuple[tuple[str, ...], ...]:
    if agent_key not in AGENTS:
        raise ValueError(f"不支持的 Agent：{agent_key}")
    agent = AGENTS[agent_key]
    if action == "install":
        return agent.install_commands
    if action == "update":
        if not agent.update_commands:
            raise ValueError(f"{agent.label} 没有经官方文档确认的统一命令行更新命令；请按该 Agent 的插件目录更新。")
        return agent.update_commands
    raise ValueError(f"不支持的操作：{action}")


def run_commands(
    commands: Sequence[Sequence[str]],
    *,
    runner=subprocess.run,
    output=print,
) -> bool:
    """Run fixed argument arrays; never invoke a shell or accept arbitrary commands."""
    for command in commands:
        output("执行：" + " ".join(command))
        try:
            result = runner(list(command), check=False)
        except OSError as exc:
            output(f"无法启动命令：{exc}")
            return False
        if result.returncode != 0:
            output(f"命令失败（退出码 {result.returncode}），已停止后续步骤。")
            return False
    return True


def print_status(output=print, which=shutil.which) -> None:
    output("官方 Obsidian Skills：" + UPSTREAM_URL)
    output("以下只检查命令行工具是否存在，不代表 Skills 已安装：")
    for key, agent in AGENTS.items():
        path = which(agent.executable)
        output(f"- {agent.label}: " + (path or "未检测到"))
    output("\n图形界面入口：")
    for key, text in MANUAL_GUIDANCE.items():
        output(f"- {key}: {text}")


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="管理官方 Obsidian Agent Skills（不会安装 Obsidian 社区插件）"
    )
    parser.add_argument("--agent", choices=tuple(AGENTS), help="目标 AI Agent")
    parser.add_argument("--action", choices=("install", "update", "status"), default="status")
    args = parser.parse_args(argv)

    if args.action == "status":
        print_status()
        return 0
    if not args.agent:
        parser.error("install/update 必须同时指定 --agent")

    agent = AGENTS[args.agent]
    executable = shutil.which(agent.executable)
    if not executable:
        print(f"未检测到 {agent.executable}。请先安装并配置对应的 Agent CLI。")
        return 2

    try:
        commands = commands_for(args.agent, args.action)
    except ValueError as exc:
        print(exc)
        return 2

    print("\n即将执行官方 Obsidian Skills 操作")
    print(f"目标：{agent.label}")
    print(f"来源：{UPSTREAM_URL}")
    print("命令：")
    for command in commands:
        print("  " + " ".join(command))
    if agent.note:
        print("说明：" + agent.note)
    print("\n安全提示：本工具不会读取 Vault、笔记、API Key 或插件配置。安装 Skills 会修改所选 Agent 自己的配置/技能目录。")
    if args.agent == "npx-skills":
        print("额外提示：npx 将从 npm 下载并运行 Skills CLI，请确认你信任该工具链。")
    if input("如确认执行，请完整输入 INSTALL：").strip() != "INSTALL":
        print("已取消；未执行任何命令。")
        return 0

    ok = run_commands(commands)
    if ok and agent.note:
        print("\n后续操作：" + agent.note)
    if ok:
        print("命令已正常结束。请在目标 Agent 中确认 Obsidian Skills 是否出现在插件/技能列表。")
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
