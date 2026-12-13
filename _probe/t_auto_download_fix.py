"""修复后的只读验证：用**工作区新代码** + **部署副本的真实数据**，看候选有没有出来。

用法：python -X utf8 _probe\t_auto_download_fix.py [--warm]
  --warm  先按需向 Bangumi 补「本季 + 上一季」章节范围（会写 data/bangumi_meta.json 缓存）
  数据目录默认取环境变量 ANIME_DATA_DIR，必须指向部署副本的 data（例：
  PowerShell 里 `$env:ANIME_DATA_DIR = '<部署目录>\\data'`）。
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
if not os.environ.get("ANIME_DATA_DIR"):
    sys.exit("请先设置 ANIME_DATA_DIR 指向部署副本的 data 目录（本脚本要读真实订阅/缓存）")

from app.core import config, meta, rules, subs, watcher   # noqa: E402

config.load()
WARM = "--warm" in sys.argv
TARGETS = {412008: "转生就是剑 第二季", 665390: "冰之城墙 第二季", 568244: "药屋少女的呢喃 第三季"}

all_subs = subs.all_subs()
print(f"订阅 {len(all_subs)} 部；数据目录 {meta.META_PATH}\n")
if WARM:
    for sid in TARGETS:
        before = (meta.get(sid) or {})
        print(f"补齐 {TARGETS[sid]}（subject {sid}）…", end="", flush=True)
        item = meta.ensure_ranges(sid, force=True)
        print(f" start_ep={item.get('start_ep')} end_ep={item.get('end_ep')} "
              f"prev_end_ep={item.get('prev_end_ep')} prev={item.get('prev_name')!r}")
    print()

for sid, label in TARGETS.items():
    sub = next((s for s in all_subs if int(s.subject_id) == sid), None)
    if sub is None:
        print(f"=== {label}：不在订阅里 ===")
        continue
    ctx = watcher.season_context(sub)
    outcome = watcher.search_for(sub)
    cands = watcher._new_candidates(sub, outcome, ctx=ctx, normalized=True)
    eps = sorted({r.episode for r in outcome.resources if isinstance(r.episode, int)})
    buckets = watcher._group_by_episode(cands, 0, 0)
    print(f"=== {label}（subject {sid}）===")
    print(f"  ctx: start_ep={ctx.start_ep} end_ep={ctx.end_ep} total={ctx.total} "
          f"sub_season={ctx.sub_season} prev_end={ctx.prev_end}")
    print(f"  订阅: last_episode={sub.last_episode} downloaded={len(sub.downloaded)} history={len(sub.history or [])}")
    print(f"  搜索结果 {len(outcome.resources)} 条；本季集号 {eps[:12]}")
    print(f"  候选 {len(cands)} 条，集号 {sorted(buckets)}")
    for r in cands[:4]:
        print(f"    · 第{r.episode}集 {r.source} {r.group or '-'} {r.title[:70]}")
