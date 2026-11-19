# SPDX-FileCopyrightText: Copyright (C) 2026 kelstna (AI-assisted, see NOTICE.md)
# SPDX-License-Identifier: GPL-3.0-only
"""
Bangumi 元数据本地缓存（`data/bangumi_meta.json`）。

为什么需要：集号偏移、首播日、总话数、更新时刻这些信息每次都要去 Bangumi 拿，
一次「拉取在看番剧」就要发几十个请求，慢且容易被限流；文件不全时还得反复查。
现在统一存一份，各处直接用本地数据，过期了再更新。

数据形状（每个番剧一条）：
    {
      "subject_id": 607915,
      "name": "...", "name_cn": "...",
      "cover": "https://...",
      "date": "2026-06-13",          # 首播（精确到天）
      "total_episodes": 52,
      "airtime": {...},              # 更新时间（周/时:分）
      "season": 5,                   # 从名字里判出来的第几季
      "score": 7.2, "rank": 1995,
      "eps": [{"ep": 1, "airdate": "2026-06-13"}, ...],   # 每集播出日（按需补）
      "updated_at": 1792660000.0
    }
"""
from __future__ import annotations

import json
import os
import threading
import time
from typing import Any, Iterable, Optional

from . import config

META_PATH = os.path.join(config.DATA_DIR, "bangumi_meta.json")
TTL_SECONDS = 7 * 24 * 3600          # 超过 7 天算过期，后台再刷
_lock = threading.RLock()
_cache: Optional[dict] = None
_cache_mtime: float = 0.0


def _load() -> dict:
    global _cache, _cache_mtime
    with _lock:
        try:
            mtime = os.path.getmtime(META_PATH)
        except OSError:
            mtime = 0.0
        if _cache is not None and mtime == _cache_mtime:
            return _cache
        _cache_mtime = mtime
        data: dict[str, Any] = {}
        try:
            with open(META_PATH, "r", encoding="utf-8") as f:
                raw = json.load(f) or {}
            if isinstance(raw, dict):
                data = {str(k): v for k, v in raw.items() if isinstance(v, dict)}
        except (OSError, json.JSONDecodeError):
            data = {}
        _cache = data
        return data


def _save(data: dict) -> None:
    global _cache
    with _lock:
        _cache = data
        try:
            os.makedirs(config.DATA_DIR, exist_ok=True)
            tmp = META_PATH + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False)
            os.replace(tmp, META_PATH)
        except OSError:
            pass


def _normalize(subject: Any) -> dict:
    """把 bangumi.Subject / dict 统一成缓存条目。"""
    def pick(key, default=None):
        if isinstance(subject, dict):
            return subject.get(key, default)
        return getattr(subject, key, default)

    sid = pick("id") or pick("subject_id")
    airtime = pick("airtime") or None
    # Subject.eps 是「话数」（int），而缓存里的 eps 是**章节表**（list，见 fetch_episodes）。
    # 不能把 int 写进去，否则章节表会被话数冲掉。
    eps = pick("eps")
    return {
        "subject_id": int(sid) if sid else 0,
        "name": pick("name") or "",
        "name_cn": pick("name_cn") or "",
        "cover": pick("cover") or "",
        "date": str(pick("date") or ""),
        "total_episodes": int(pick("total_episodes") or 0),
        "airtime": airtime,
        "score": pick("score"),
        "rank": pick("rank"),
        "eps": eps if isinstance(eps, list) else [],
        "aliases": pick("aliases") or [],
        "updated_at": time.time(),
    }


def save_many(subjects: Iterable[Any]) -> int:
    """把一批番剧信息写进本地缓存（拉取在看列表时一次性存好）。"""
    data = dict(_load())
    n = 0
    for s in subjects or []:
        item = _normalize(s)
        if not item.get("subject_id"):
            continue
        old = data.get(str(item["subject_id"])) or {}
        # 新数据里为空的字段，保留旧值，别把已有信息冲掉
        # 章节表相关字段（start_ep/end_ep/eps）也要保住：
        # 拉取在看列表时 save_many 会用「列表项」覆盖整条记录，而这些字段只有章节接口才有
        for key in ("airtime", "eps", "score", "rank", "cover", "aliases",
                    "start_ep", "end_ep", "eps_updated_at", "ranges_updated_at",
                    "prev_subject_id", "prev_name", "prev_start_ep", "prev_end_ep",
                    "prev_total_episodes", "prev_eps"):
            if not item.get(key) and old.get(key):
                item[key] = old[key]
        # 别名只增不减：「在看」列表接口里没有 infobox 的「别名」，用它写缓存会把
        # 「凡人修仙传 慕兰之战篇」这类篇章名冲掉，季判定认不出按篇章名发的资源
        old_aliases = [a for a in (old.get("aliases") or []) if isinstance(a, str) and a]
        if old_aliases:
            merged = [a for a in (item.get("aliases") or []) if isinstance(a, str) and a]
            for a in old_aliases:
                if a not in merged:
                    merged.append(a)
            item["aliases"] = merged
        data[str(item["subject_id"])] = item
        n += 1
    if n:
        _save(data)
    return n


def fetch_episodes(subject_id: int, *, token: str = "") -> list:
    """
    拉一季的章节表，存下**起点集号**。

    Bangumi 的章节接口里有两个编号：
        sort = 系列累计编号（凡人第五季 = 177…228）  ← 发布组标题里用的就是这个
        ep   = 本季序号（1…52）
    所以偏移 = sort(第一集) - 1 = 176，可以完全由 Bangumi 数据推出来，不用猜资源标题。
    """
    from . import config, http

    url = f"https://api.bgm.tv/v0/episodes?subject_id={int(subject_id)}&type=0&limit=100&offset=0"
    headers = {"User-Agent": "anifetch/1.2"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = http.get_json(url, headers=headers, proxy=config.proxy_for("bangumi")) or {}
    eps = []
    for ep in (data.get("data") or []):
        sort = ep.get("sort")
        if not isinstance(sort, int):
            continue
        eps.append({"sort": sort, "ep": ep.get("ep"), "airdate": ep.get("airdate") or ""})
    eps.sort(key=lambda x: x["sort"])
    if not eps:
        return []
    item = _load().get(str(int(subject_id))) or {"subject_id": int(subject_id)}
    item["eps"] = eps[:400]
    item["start_ep"] = eps[0]["sort"]
    item["end_ep"] = eps[-1]["sort"]
    item["eps_updated_at"] = time.time()
    data_all = dict(_load())
    data_all[str(int(subject_id))] = item
    _save(data_all)
    return eps


# --------------------------------------------------------------------------- #
# 上一季的集数范围（「第二季又从第 1 集重新编号」时用来区分撞号的两季）
# --------------------------------------------------------------------------- #
RELATIONS_URL = "https://api.bgm.tv/v0/subjects/{sid}/subjects"
PREV_RELATIONS = ("前传", "前作", "前篇")


def _prev_candidates(subject_id: int, token: str = "") -> list[dict]:
    """Bangumi 关联里「上一季」的候选（前传 / 前作 / 前篇，只认动画）。"""
    from . import config, http

    headers = {"User-Agent": "anifetch/1.4"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    rels = http.get_json(RELATIONS_URL.format(sid=int(subject_id)), headers=headers,
                         proxy=config.proxy_for("bangumi"), timeout=20) or []
    out = []
    for rel in rels:
        if int(rel.get("type") or 0) != 2:            # 2 = 动画
            continue
        if str(rel.get("relation") or "").strip() not in PREV_RELATIONS:
            continue
        try:
            rid = int(rel.get("id") or 0)
        except (TypeError, ValueError):
            continue
        if rid:
            out.append({"subject_id": rid,
                        "name": str(rel.get("name_cn") or rel.get("name") or ""),
                        "relation": str(rel.get("relation") or "")})
    return out


def fetch_prev_season(subject_id: int, *, token: str = "") -> dict:
    """
    从 Bangumi 关联找到**上一季**，把它章节表的集号范围记进本季的缓存条目。

    为什么需要：第二季如果又从第 1 集重新编号（Bangumi 起点 = 1），上一季的第 12 集和
    本季的第 12 集是同一个数字，光看集号分不开（用户报的：第一季的第 12 集被当成第二季最新一集下载）。
    这里取上一季章节表的 sort 上界（`prev_end_ep`），季判定就能把「≤ 上界」的当上一季丢掉。

    返回写入的字段（拿不到时返回 {}，调用方按「未知」处理，退回旧规则）。
    """
    from . import bangumi

    cands = _prev_candidates(subject_id, token=token)
    if not cands:
        return {}
    best = None
    for cand in cands:
        try:
            eps = bangumi.get_episodes(cand["subject_id"], token=(token or None))
        except Exception:                             # noqa: BLE001 - 关联查不到就换下一个
            continue
        sorts = [e.get("sort") for e in eps if isinstance(e.get("sort"), int)]
        if not sorts:
            continue
        cand.update({"start_ep": min(sorts), "end_ep": max(sorts),
                     "total_episodes": len(sorts), "eps": eps[:400]})
        if best is None or cand["end_ep"] > best["end_ep"]:
            best = cand                              # 多个前传时取最接近本季的那个
    if not best:
        return {}

    item = _load().get(str(int(subject_id))) or {"subject_id": int(subject_id)}
    item.update({
        "prev_subject_id": best["subject_id"],
        "prev_name": best.get("name") or "",
        "prev_start_ep": best["start_ep"],
        "prev_end_ep": best["end_ep"],
        "prev_total_episodes": best["total_episodes"],
        "prev_eps": best["eps"],
    })
    data_all = dict(_load())
    data_all[str(int(subject_id))] = item
    _save(data_all)
    return {k: item[k] for k in ("prev_subject_id", "prev_name", "prev_start_ep",
                                 "prev_end_ep", "prev_total_episodes")}


def ensure_ranges(subject_id: int, *, token: str = "", force: bool = False) -> Optional[dict]:
    """
    保证「本季章节范围 + 上一季章节范围」在缓存里（7 天一刷）。

    两件事都对季判定有用：本季起点决定集号换算，上一季范围决定「重新编号的季」怎么区分撞号。
    """
    sid = str(int(subject_id))
    item = _load().get(sid)
    if not force and item and time.time() - float(item.get("ranges_updated_at") or 0) <= TTL_SECONDS:
        return item
    token = token or ""
    try:
        fetch_episodes(int(subject_id), token=token)
    except Exception as e:                            # noqa: BLE001 - 拉不到就先用旧数据
        _log_warn(f"章节表拉取失败（{subject_id}）：{e}")
    try:
        fetch_prev_season(int(subject_id), token=token)
    except Exception as e:                            # noqa: BLE001 - 上一季拿不到就退回旧规则
        _log_warn(f"上一季集数范围拉取失败（{subject_id}）：{e}")
    item = _load().get(sid) or {}
    if item:
        item["ranges_updated_at"] = time.time()
        data_all = dict(_load())
        data_all[sid] = item
        _save(data_all)
    return item


def _log_warn(text: str) -> None:
    try:
        from . import logger
        logger.warn(text)
    except Exception:                                 # noqa: BLE001 - 日志失败不影响主流程
        pass


_thread_running = False


def ensure_ranges_async(subject_ids: Iterable[int]) -> bool:
    """后台把一批番剧的「本季 + 上一季」章节范围补齐（只补过期/缺的，串行、限速）。"""
    global _thread_running
    ids = [int(x) for x in (subject_ids or []) if str(x).strip()]
    if not ids or _thread_running:
        return False
    _thread_running = True

    def work() -> None:
        global _thread_running
        try:
            for sid in ids:
                item = _load().get(str(sid)) or {}
                if time.time() - float(item.get("ranges_updated_at") or 0) <= TTL_SECONDS:
                    continue
                ensure_ranges(sid)
                time.sleep(0.6)                       # 别把 Bangumi 打急了
        finally:
            _thread_running = False

    threading.Thread(target=work, name="meta-ranges", daemon=True).start()
    return True


def get(subject_id: int, *, allow_stale: bool = True) -> Optional[dict]:
    item = _load().get(str(subject_id))
    if not item:
        return None
    if not allow_stale and time.time() - float(item.get("updated_at") or 0) > TTL_SECONDS:
        return None
    return item


def is_fresh(subject_id: int) -> bool:
    item = _load().get(str(subject_id))
    if not item:
        return False
    return time.time() - float(item.get("updated_at") or 0) <= TTL_SECONDS


def stale_ids(limit: int = 200) -> list[int]:
    """过期（或没有）的番剧 id，用于后台补刷。"""
    out = []
    now = time.time()
    for sid, item in _load().items():
        if now - float(item.get("updated_at") or 0) > TTL_SECONDS:
            try:
                out.append(int(sid))
            except (TypeError, ValueError):
                continue
        if len(out) >= limit:
            break
    return out


def stats() -> dict:
    data = _load()
    return {"count": len(data), "path": META_PATH, "ttl_days": TTL_SECONDS // 86400}
