"""修「上一季的集数被当成这一季」留下的水位线（一次性数据修复，可重复跑）。

背景：第二季从第 1 集重新编号时（如「转生就是剑 第二季」，Bangumi 起点 = 1），
第一季的第 12 集标题里没有季标识、集号又落在本季 [1,12] 区间，于是被当成「第二季最新一集」
下载并把 `last_episode` 顶到 12 —— 之后第二季真正的 1..8 集全被「不往回下载」的硬校验挡住。

现在的季判定已经修好（`rules.filter_items` 用 Bangumi 的上一季范围区分撞号的两季，
见 `meta.fetch_prev_season`）。但这个订阅里被污染的 `last_episode` 不会自己降回来，
所以要按「上一季范围」把这条记录修掉：

  · `last_episode` 回落到本季真实已下载的最大集号；
  · 删掉 history 里「标题属于上一季」的记录（它们的 episode 会挡住本季同号集）；
  · `downloaded` 里的 infohash 保留（那条资源确实下载过，留着防重复下载）。

用法：
    python -X utf8 _probe\\fix_watermark.py              # 预演，只打印将改什么
    python -X utf8 _probe\\fix_watermark.py --apply      # 真改（先备份 subscriptions.json）
    python -X utf8 _probe\\fix_watermark.py --apply --data-dir "D:\\Web\\anifetch\\data"
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true", help="真的写回（默认只预演）")
    ap.add_argument("--data-dir", default=os.environ.get("ANIME_DATA_DIR", ""),
                    help="数据目录（默认取 ANIME_DATA_DIR，通常就是部署目录下的 data）")
    args = ap.parse_args()
    if not args.data_dir:
        return print("需要 --data-dir（或环境变量 ANIME_DATA_DIR）") or 2
    os.environ["ANIME_DATA_DIR"] = args.data_dir

    from app.core import config, meta, subs, watcher   # noqa: E402,F401

    config.load()
    path = os.path.join(args.data_dir, "subscriptions.json")
    if not os.path.exists(path):
        print(f"找不到 {path}")
        return 2

    changed = 0
    for sub in subs.all_subs():
        ctx = watcher.season_context(sub)
        fixed = watcher._fix_poisoned_watermark(sub, ctx)
        if fixed is None:
            continue
        new_last, kept = fixed
        print(f"[{sub.display_name}] subject={sub.subject_id} "
              f"上一季上界={ctx.prev_end} 本季总话数={ctx.total}")
        print(f"    last_episode: {sub.last_episode} → {new_last}")
        print(f"    history: {len(sub.history or [])} → {len(kept)} 条（删掉上一季的记录）")
        for h in (sub.history or []):
            if h not in kept:
                print(f"      - ep={h.get('episode')} {str(h.get('title') or '')[:70]}")
        changed += 1
        if args.apply:
            sub.last_episode = new_last
            sub.history = kept

    if not changed:
        print("没有需要修的订阅")
        return 0
    if not args.apply:
        print("\n预演结束；加 --apply 才写回（会先备份 subscriptions.json）")
        return 0

    stamp = time.strftime("%Y%m%d-%H%M%S")
    bak = f"{path}.before-repair-{stamp}.bak"
    shutil.copy2(path, bak)
    subs.save_all(subs.all_subs())
    print(f"\n已写回 {path}\n备份：{os.path.basename(bak)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
