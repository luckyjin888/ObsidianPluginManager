#!/usr/bin/env python3
"""Read-only Obsidian plugin inventory and public metadata enrichment."""
from __future__ import annotations
import argparse, json, re, urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REGISTRY_URL = "https://raw.githubusercontent.com/obsidianmd/obsidian-releases/master/community-plugins.json"
STATS_URL = "https://raw.githubusercontent.com/obsidianmd/obsidian-releases/master/community-plugin-stats.json"
TAXONOMY = {
 "ai-assistant":{"label":"AI 助手与 Agent","subcategories":["chat","agent","knowledge-qa","model-provider"]},
 "knowledge-management":{"label":"知识管理","subcategories":["tagging","classification","knowledge-graph","linking"]},
 "capture":{"label":"内容采集","subcategories":["web-clipping","transcription","quick-capture"]},
 "automation":{"label":"自动化与模板","subcategories":["templates","commands","workflow"]},
 "file-reading":{"label":"文件与文档","subcategories":["pdf","office","attachments"]},
 "code":{"label":"代码编辑与展示","subcategories":["code-display","code-editing","execution"]},
 "sync-backup":{"label":"同步与备份","subcategories":["git","cloud-sync","backup"]},
 "productivity":{"label":"任务与效率","subcategories":["tasks","calendar","tables"]},
 "media":{"label":"音频、视频与图像","subcategories":["recording","speech-to-text","drawing"]},
 "language":{"label":"语言与写作","subcategories":["grammar","translation","writing"]}}
SEED = [
 {"id":"copilot","category":"ai-assistant","subcategory":"agent","tags":["chat","knowledge-qa","skills","projects"],"alternatives":["llm-hub","khoj","smart-connections"],"relationship":"partial-overlap"},
 {"id":"large-language-models","category":"ai-assistant","subcategory":"model-provider","tags":["chat","model-provider"],"alternatives":["copilot","text-generator"],"relationship":"partial-overlap"},
 {"id":"obsidian-git","category":"sync-backup","subcategory":"git","tags":["version-control","backup"],"alternatives":["remotely-save","self-hosted-livesync"],"relationship":"alternative-or-complement"},
 {"id":"quickadd","category":"automation","subcategory":"quick-capture","tags":["commands","workflow","capture"],"alternatives":["templater","commander"],"relationship":"partial-overlap"},
 {"id":"templater-obsidian","category":"automation","subcategory":"templates","tags":["templates","scripting"],"alternatives":["quickadd"],"relationship":"complement-or-partial-overlap"},
 {"id":"codeblock-customizer","category":"code","subcategory":"code-display","tags":["syntax-display","code-blocks"],"alternatives":["cm-editor"],"relationship":"complement-not-direct-replacement"},
 {"id":"pdf-plus","category":"file-reading","subcategory":"pdf","tags":["pdf-annotations","pdf-links"],"alternatives":["pdf-viewer"],"relationship":"same-category-verify-scope"},
 {"id":"ytranscript","category":"capture","subcategory":"transcription","tags":["youtube","transcript"],"alternatives":["whisper"],"relationship":"partial-overlap"},
 {"id":"advanced-audio-recorder","category":"media","subcategory":"recording","tags":["recording","transcription"],"alternatives":["whisper","ytranscript"],"relationship":"complement-or-partial-overlap"},
 {"id":"language-tool","category":"language","subcategory":"grammar","tags":["proofreading","grammar"],"alternatives":["write-good"],"relationship":"same-purpose-compare-language-support"}]

def request_json(url: str) -> Any:
 req=urllib.request.Request(url,headers={"User-Agent":"ObsidianPluginManager-PluginIntelligence/1.0","Accept":"application/json"})
 with urllib.request.urlopen(req,timeout=15) as response: return json.loads(response.read().decode("utf-8"))

def scan_installed_plugins(vault: Path) -> list[dict[str,Any]]:
 root=vault/".obsidian"/"plugins"; enabled_path=vault/".obsidian"/"community-plugins.json"
 try:
  raw=json.loads(enabled_path.read_text(encoding="utf-8")) if enabled_path.is_file() and not enabled_path.is_symlink() else []
  enabled=set(raw) if isinstance(raw,list) else set()
 except (OSError,ValueError): enabled=set()
 found=[]
 if not root.is_dir() or root.is_symlink(): return found
 for folder in sorted(root.iterdir()):
  if folder.is_symlink() or not folder.is_dir(): continue
  mf=folder/"manifest.json"
  if mf.is_symlink() or not mf.is_file(): continue
  try: data=json.loads(mf.read_text(encoding="utf-8"))
  except (OSError,ValueError): continue
  if not isinstance(data,dict) or not isinstance(data.get("id"),str): continue
  pid=data["id"]
  found.append({"id":pid,"name":data.get("name",pid),"version":data.get("version"),"author":data.get("author"),"description":data.get("description"),"installed":True,"enabled":pid in enabled,"local_path":str(folder),"status_source":"local-manifest-and-community-plugins.json"})
 return found

def repo_from_url(value: Any) -> str|None:
 if not isinstance(value,str): return None
 m=re.search(r"github\.com/([^/]+/[^/#?]+)",value)
 return m.group(1).removesuffix(".git") if m else None

def build_catalog(vault: Path, enrich: bool=True) -> dict[str,Any]:
 local=scan_installed_plugins(vault); local_by_id={x["id"]:x for x in local}
 records={x["id"]:dict(x) for x in SEED}
 for pid,item in local_by_id.items():
  records.setdefault(pid,{"id":pid,"category":"uncategorized","tags":[],"alternatives":[],"relationship":"unknown"})
  records[pid].update(installed=True,enabled=item["enabled"],local=item)
 for pid,item in records.items():
  if pid not in local_by_id: item.update(installed=False,enabled=False)
 errors=[]; registry_count=None
 if enrich:
  try:
   registry=request_json(REGISTRY_URL)
   if isinstance(registry,list):
    registry_count=len(registry); upstream={x.get("id"):x for x in registry if isinstance(x,dict) and x.get("id")}
    for pid,item in records.items():
     u=upstream.get(pid)
     if u:
      item["official"]={k:u.get(k) for k in ("name","author","description","repo","version","minAppVersion","isDesktopOnly")}
      item["github_repo"]=repo_from_url(u.get("repo"))
  except Exception as e: errors.append("official_registry: "+str(e))
  try:
   stats=request_json(STATS_URL)
   if isinstance(stats,dict):
    for pid,item in records.items():
     if pid in stats: item["download_stats"]=stats[pid]
   elif isinstance(stats,list):
    byid={x.get("id"):x for x in stats if isinstance(x,dict) and x.get("id")}
    for pid,item in records.items():
     if pid in byid: item["download_stats"]=byid[pid]
  except Exception as e: errors.append("download_stats: "+str(e))
 return {"schema_version":1,"generated_at":datetime.now(timezone.utc).isoformat(),"vault":str(vault),"sources":{"local":"Vault plugin manifests and community-plugins.json","registry":REGISTRY_URL,"download_stats":STATS_URL},"registry_plugin_count":registry_count,"taxonomy":TAXONOMY,"plugins":list(records.values()),"data_quality":{"errors":errors,"unknown_is_not_zero":True,"github_stars":"not_collected_until_GitHub_API_enrichment_is_implemented","review_score":"not_inferred"}}

def main()->int:
 p=argparse.ArgumentParser(description="Read-only Obsidian plugin intelligence catalog")
 p.add_argument("vault",type=Path); p.add_argument("--offline",action="store_true"); p.add_argument("--output",type=Path)
 a=p.parse_args(); report=build_catalog(a.vault.expanduser(),not a.offline); output=json.dumps(report,ensure_ascii=False,indent=2)
 if a.output: a.output.write_text(output+"\n",encoding="utf-8"); print("已生成只读插件档案："+str(a.output))
 else: print(output)
 return 0
if __name__=="__main__": raise SystemExit(main())
