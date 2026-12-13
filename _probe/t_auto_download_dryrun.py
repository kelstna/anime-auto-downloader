"""端到端 dry-run：用部署副本的数据副本跑 check_subscription，把「下载」换成记录，验证会下哪几集。

不碰真实订阅、不碰 qBittorrent、不写下载目录：
  · 把 <部署目录>/data 复制到临时目录，ANIME_DATA_DIR 指过去；
  · monkeypatch `watcher.download_resource` 成「只记录、不下载」；
  · 跑 `check_subscription(manual=True)`，打印它本来要下的集号（含 pick_best 选中的那条）。

用法：
    $env:ANIME_DATA_DIR = '<部署目录>\\data'      # 或下面用 --data 指定
    python -X utf8 _probe\\t_auto_download_dryrun.py
    python -X utf8 _probe\\t_auto_download_dryrun.py --data "<部署目录>\\data"
    python -X utf8 _probe\\t_auto_download_dryrun.py --subject 412008
"""
from __future__ import annotations

import argparse
import os
import shutil
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

DEFAULT_DATA = os.environ.get("ANIME_DATA_DIR", "")
TARGETS = {412008: "转生就是剑 第二季", 665390: "冰之城墙 第二季", 568244: "药屋少女的呢喃 第三季"}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=DEFAULT_DATA, help="部署副本的 data 目录（会被复制后再用）")
    ap.add_argument("--subject", type=int, action="append", help="只跑这几部（可重复）")
    args = ap.parse_args()
    if not args.data:
        ap.error("请用 --data 或环境变量 ANIME_DATA_DIR 指定部署副本的 data 目录")

    tmp = tempfile.mkdtemp(prefix="anime-dryrun-")
    src, dst = os.path.abspath(args.data), os.path.join(tmp, "data")
    shutil.copytree(src, dst)
    os.environ["ANIME_DATA_DIR"] = dst

    from app.core import config, subs, watcher   # noqa: E402

    config.load()

    planned = []

    def fake_download(sub, res, *, reason="自动追番", episode=None):
        planned.append({"subject": sub.display_name, "episode": res.episode,
                        "title": (res.title or "")[:80], "reason": reason})
        return True

    watcher.download_resource = fake_download          # 只记录，不推 qB

    want = set(args.subject or TARGETS)
    for sub in subs.all_subs():
        if int(sub.subject_id) not in want:
            continue
        before_last = int(sub.last_episode or 0)
        result = watcher.check_subscription(sub, manual=True)
        print(f"=== {sub.display_name}（{sub.subject_id}）===")
        print(f"  水位线 {before_last} → {int(sub.last_episode or 0)}；"
              f"搜索 {result.get('found')} 条；会下载 {result.get('downloaded')} 集；"
              f"排队 {result.get('queued', 0)}")
        print(f"  last_result: {sub.last_result}")
        for p in planned:
            if p["subject"] == sub.display_name:
                print(f"    → 第{p['episode']}集 {p['title']}")
        planned.clear()

    shutil.rmtree(tmp, ignore_errors=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
