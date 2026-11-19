# -*- coding: utf-8 -*-
# SPDX-FileCopyrightText: Copyright (C) 2026 kelstna (AI-assisted, see NOTICE.md)
# SPDX-License-Identifier: GPL-3.0-only
"""三条路径「同一套规则」的离线测试（核心：`app/core/rules.py` 是唯一入口）。

用户要求：首页卡片的筛选搜索、订阅里的补单集、自动追番的自动下载，
规则只写一处，改一处就全部生效。这里锁住三件事：

  1. 上下文（起点 / 别名 / 番名 / 标识）只装配一次，页面和追番拿到的完全一样
  2. 季判定 + 集号换算只有 `filter_items` 一个实现，dict 和 Resource 走同一条路
  3. 追番命中「篇章名」的资源不会被当成上一季丢掉
"""
import os
import sys
import unittest
from unittest import mock

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from app.core import meta, rules, subs, watcher  # noqa: E402
from app.sources import engine  # noqa: E402

_FANREN_META = {
    "subject_id": 607915,
    "name": "凡人修仙传 第五季",
    "name_cn": "凡人修仙传 第五季",
    "total_episodes": 52,
    "start_ep": 177,
    "end_ep": 228,
    "date": "2026-06-13",
    "aliases": ["凡人修仙传", "凡人慕兰之战", "凡人修仙传 慕兰之战篇", "凡人修仙传 第五季"],
}

_ITEMS = [
    {"source": "dmhy", "title": "[GM-Team][国漫][凡人修仙传 慕兰之战][2026][16][AVC][GB][1080P]",
     "episode": 16},
    {"source": "dmhy", "title": "[GM-Team][国漫][凡人修仙传 星海飞驰][2026][120][AVC][GB][1080P]",
     "episode": 120},
    {"source": "nyaa", "title": "[FSP DN] A Record of a Mortal’s Journey to Immortality - 196 (1080p)",
     "episode": 196},
    {"source": "dmhy", "title": "[LoliHouse] 凡人修仙传 第二季 - 30 [1080p]", "episode": 30},
]


def _sub(**kw) -> subs.Subscription:
    params = dict(subject_id=607915, name="凡人修仙传 第五季", name_original="",
                  total_episodes=52, last_episode=0, enabled=True)
    params.update(kw)
    return subs.Subscription(**params)


def _ctx(sub=None, payload=None):
    with mock.patch.object(meta, "get", return_value=dict(_FANREN_META)):
        return rules.SeasonContext.load(607915, sub=sub, payload=payload)


class SeasonContextTest(unittest.TestCase):
    def test_aliases_and_tokens_come_from_bangumi_cache(self):
        """订阅里只有番名时，缓存里的篇章名要能补上（否则关键词和季判定都缺一块）。"""
        sub = _sub(aliases=["凡人修仙传"])
        ctx = _ctx(sub)
        self.assertIn("凡人修仙传 慕兰之战篇", ctx.aliases)
        self.assertIn("慕兰之战", ctx.tokens)
        self.assertIn("第五季", ctx.tokens)
        self.assertEqual((ctx.start_ep, ctx.total), (177, 52))
        self.assertEqual(ctx.offset, 176)

    def test_page_payload_and_subscription_give_same_context(self):
        """页面（payload）和追番（sub）装配出来的上下文必须一致。"""
        sub = _sub(aliases=["凡人修仙传"])
        with mock.patch.object(meta, "get", return_value=dict(_FANREN_META)):
            page_ctx = rules.SeasonContext.load(607915, payload={
                "display_name": "凡人修仙传 第五季", "name_cn": "凡人修仙传 第五季",
                "total_episodes": 52, "date": "2026-06-13"})
            sub_ctx = rules.SeasonContext.load(607915, sub=sub)
        self.assertEqual(page_ctx.start_ep, sub_ctx.start_ep)
        self.assertEqual(page_ctx.total, sub_ctx.total)
        self.assertEqual(page_ctx.sub_season, sub_ctx.sub_season)
        self.assertEqual(page_ctx.tokens, sub_ctx.tokens)


class FilterItemsTest(unittest.TestCase):
    def test_same_result_for_dicts_and_resources(self):
        """dict（页面）和 Resource（追番）走同一个实现，结果必须一致。"""
        ctx = _ctx(_sub())
        as_dicts, off1, hid1 = rules.filter_items([dict(it) for it in _ITEMS], ctx)
        as_res = [engine.Resource(source=it["source"], source_name=it["source"],
                                  title=it["title"], episode=it["episode"]) for it in _ITEMS]
        kept, off2, hid2 = rules.filter_items(as_res, ctx)
        self.assertEqual((off1, hid1), (off2, hid2))
        self.assertEqual([it["episode"] for it in as_dicts], [r.episode for r in kept])
        self.assertEqual(hid1, 2, "星海飞驰 120 和 第二季 30 要隐藏")
        self.assertEqual([it["episode"] for it in as_dicts], [16, 20],
                         "篇章资源保留原本的 16；196 换算成第 20 集")

    def test_all_seasons_keeps_everything(self):
        ctx = _ctx(_sub())
        kept, offset, hidden = rules.filter_items([dict(it) for it in _ITEMS], ctx,
                                                  all_seasons=True)
        self.assertEqual((len(kept), hidden, offset), (4, 0, 176))
        self.assertEqual(kept[2]["episode"], 20, "关掉只看本季后集号照样换算")


class WatcherParityTest(unittest.TestCase):
    def test_new_candidates_uses_same_context(self):
        """追番的候选筛选直接吃 SeasonContext，命中篇章名的资源算本季。"""
        sub = _sub()
        with mock.patch.object(meta, "get", return_value=dict(_FANREN_META)):
            ctx = watcher.season_context(sub)
            out = engine.SearchOutcome()
            out.resources = [engine.Resource(source=it["source"], source_name=it["source"],
                                             title=it["title"], episode=it["episode"],
                                             magnet="magnet:?xt=urn:btih:" + str(i) * 8,
                                             seeders=10)
                             for i, it in enumerate(_ITEMS)]
            kept = [r.title for r in watcher._new_candidates(sub, out, ctx=ctx)]
        self.assertTrue(any("慕兰之战" in t for t in kept))
        self.assertFalse(any("星海飞驰" in t for t in kept))
        self.assertFalse(any("第二季" in t for t in kept))

    def test_make_subject_uses_cached_aliases(self):
        sub = _sub(aliases=["凡人修仙传"])
        with mock.patch.object(meta, "get", return_value=dict(_FANREN_META)):
            subject = watcher.make_subject(sub)
        self.assertIn("凡人修仙传 慕兰之战篇", subject.aliases)


# --------------------------------------------------------------------------- #
# 回归：自动追番一条都下不了（用户报的「搜索到 N 条，无更新」）
#
# 两个独立的坑，都在候选筛选这一段：
#   A. search_for() 已经走过 filter_items()（集号换成本季编号），_new_candidates() 又减一次偏移
#      → 系列连续编号的季（药屋起点 49、冰之城墙 15）候选永远是 0；
#   B. 第二季又从第 1 集重新编号时，上一季的同号集数（第一季第 12 集）会被当成第二季最新一集。
# --------------------------------------------------------------------------- #
_YAOWU_META = {
    "subject_id": 568244,
    "name": "薬屋のひとりごと 第3期",
    "name_cn": "药屋少女的呢喃 第三季",
    "total_episodes": 12,
    "start_ep": 49,
    "end_ep": 60,
    "date": "2026-10-02",
    "aliases": ["药屋少女的呢喃 第三季"],
}

_TENSEI_META = {
    "subject_id": 412008,
    "name": "転生したら剣でしたII",
    "name_cn": "转生就是剑 第二季",
    "total_episodes": 12,
    "start_ep": 1,
    "end_ep": 12,
    "prev_end_ep": 12,          # 上一季（前传）章节表上界 = 12
    "date": "2026-10-07",
    "aliases": ["转生就是剑 第二季"],
}


def _res(episode, title, magnet_seed=0):
    return engine.Resource(source="dmhy", source_name="dmhy", title=title, episode=episode,
                           magnet="magnet:?xt=urn:btih:" + f"{magnet_seed:040d}", seeders=10)


class AutoDownloadRegressionTest(unittest.TestCase):
    def test_series_numbering_season_still_has_candidates(self):
        """药屋第三季（起点 49）：filter_items 换算成 1..6 后，候选必须是 4/5/6。"""
        sub = subs.Subscription(subject_id=568244, name="药屋少女的呢喃 第三季",
                                total_episodes=12, last_episode=3, enabled=True)
        with mock.patch.object(meta, "get", return_value=dict(_YAOWU_META)):
            ctx = rules.SeasonContext.load(568244, sub=sub)
            raw = [_res(49 + ep - 1, f"[LoliHouse] 药屋少女的呢喃 - {49 + ep - 1} [1080p]", ep)
                   for ep in range(1, 7)]
            kept, offset, _hidden = rules.filter_items(raw, ctx)
            self.assertEqual(offset, 48)
            self.assertEqual(sorted(r.episode for r in kept), [1, 2, 3, 4, 5, 6],
                             "filter_items 之后集号必须是本季编号")
            out = engine.SearchOutcome()
            out.resources = kept
            cands = watcher._new_candidates(sub, out, ctx=ctx, normalized=True)
        self.assertEqual(sorted(r.episode for r in cands), [4, 5, 6],
                         "normalized=True 不能再减一次偏移（以前这里是 0 条）")

    def test_restart_season_drops_previous_season_episodes(self):
        """第二季从 1 重新编号：第一季的 1..12 集要丢掉，只有带季标识的资源算本季。"""
        sub = subs.Subscription(subject_id=412008, name="转生就是剑 第二季",
                                total_episodes=12, last_episode=0, enabled=True)
        s1 = [dict(source="dmhy", title=f"[ANi] Reincarnated as a Sword - {ep:02d} [1080p]",
                   episode=ep) for ep in range(1, 13)]
        s2 = [dict(source="dmhy", title=f"[ANi] Tensei Shitara Ken Deshita S02 / 转生就是剑 第二季 - {ep:02d} [1080p]",
                   episode=ep) for ep in range(1, 8)]
        with mock.patch.object(meta, "get", return_value=dict(_TENSEI_META)):
            ctx = rules.SeasonContext.load(412008, sub=sub)
            kept, offset, hidden = rules.filter_items([dict(it) for it in s1 + s2], ctx)
        self.assertEqual(ctx.prev_end, 12)
        self.assertEqual(hidden, 12, "第一季 12 集全部属于上一季")
        self.assertEqual([it["episode"] for it in kept], list(range(1, 8)))
        self.assertEqual(offset, 12, "顺延编号从 13 起，offset=上一季上界")

    def test_restart_season_accepts_continuation_numbering(self):
        """有的组即使第二季也从 13、14 往下数：要换算成本季第 1、2 集。"""
        sub = subs.Subscription(subject_id=412008, name="转生就是剑 第二季",
                                total_episodes=12, last_episode=0, enabled=True)
        items = [dict(source="dmhy", title=f"[ANi] Tensei Shitara Ken Deshita - {ep} [1080p]", episode=ep)
                 for ep in (13, 14)]
        with mock.patch.object(meta, "get", return_value=dict(_TENSEI_META)):
            ctx = rules.SeasonContext.load(412008, sub=sub)
            kept, _offset, _hidden = rules.filter_items([dict(it) for it in items], ctx)
        self.assertEqual([it["episode"] for it in kept], [1, 2])

    def test_without_prev_range_falls_back_to_old_behaviour(self):
        """拿不到上一季范围时不乱杀（宁可不筛）：旧行为要保住。"""
        no_prev = {k: v for k, v in _TENSEI_META.items() if k != "prev_end_ep"}
        sub = subs.Subscription(subject_id=412008, name="转生就是剑 第二季",
                                total_episodes=12, last_episode=0, enabled=True)
        items = [dict(source="dmhy", title=f"[ANi] Reincarnated as a Sword - {ep:02d} [1080p]",
                      episode=ep) for ep in range(1, 13)]
        with mock.patch.object(meta, "get", return_value=dict(no_prev)):
            ctx = rules.SeasonContext.load(412008, sub=sub)
            kept, offset, hidden = rules.filter_items([dict(it) for it in items], ctx)
        self.assertEqual(ctx.prev_end, 0)
        self.assertEqual((len(kept), hidden, offset), (12, 0, 0))


class PoisonedWatermarkTest(unittest.TestCase):
    """上一季撞号把水位线顶高之后，要能自愈（否则永久「无更新」）。"""

    def _ctx(self, sub):
        with mock.patch.object(meta, "get", return_value=dict(_TENSEI_META)):
            return rules.SeasonContext.load(412008, sub=sub)

    def test_previous_season_record_is_dropped_and_watermark_reset(self):
        sub = subs.Subscription(subject_id=412008, name="转生就是剑 第二季",
                                total_episodes=12, last_episode=12, enabled=True,
                                history=[{"episode": 12, "title": "[ANi] Reincarnated as a Sword - 轉生就是劍 - 12 [1080P]",
                                          "time": 1, "reason": "批量订阅时下载"}])
        ctx = self._ctx(sub)
        fixed = watcher._fix_poisoned_watermark(sub, ctx)
        self.assertIsNotNone(fixed)
        new_last, kept = fixed
        self.assertEqual(new_last, 0)
        self.assertEqual(kept, [])

    def test_legit_progress_is_not_lowered(self):
        """本季自己的记录（标题带「第二季」）不能被当成上一季的。"""
        sub = subs.Subscription(subject_id=412008, name="转生就是剑 第二季",
                                total_episodes=12, last_episode=3, enabled=True,
                                history=[{"episode": 3, "title": "[ANi] Tensei Shitara Ken Deshita S02 / 转生就是剑 第二季 - 03",
                                          "time": 1, "reason": "自动追番"}])
        ctx = self._ctx(sub)
        self.assertIsNone(watcher._fix_poisoned_watermark(sub, ctx))

    def test_no_history_evidence_leaves_watermark_alone(self):
        """history 里找不到水位线那一集的证据 → 不动（宁可不修，避免重复下载）。"""
        sub = subs.Subscription(subject_id=412008, name="转生就是剑 第二季",
                                total_episodes=12, last_episode=12, enabled=True, history=[])
        ctx = self._ctx(sub)
        self.assertIsNone(watcher._fix_poisoned_watermark(sub, ctx))


if __name__ == "__main__":
    unittest.main()
