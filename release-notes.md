# v1.4（2026-12-13）

自托管番剧自动下载器 · **非官方项目** · 全部代码由 AI 按需求生成（见 [NOTICE.md](NOTICE.md)）· 许可证 **GPL-3.0-only**

这一版的主题：**修好「自动追番永远无更新」**，并把常驻方式换成 Windows 服务（AlwaysUp）。

---

## 修复：自动追番「搜索到 N 条，无更新」

现象：冰之城墙 第二季、转生就是剑 第二季、药屋少女的呢喃 第三季 等订阅明明搜到了资源，
却一条都不自动下载。排查 17 部订阅后确认是**两条独立原因，都在候选筛选**，与 qBittorrent、资源站、订阅设置无关。

### 1. 季判定被算了两次（系统性）

`watcher.search_for()` 已经用 `rules.filter_items()` 把集号换算成本季编号（例如药屋 54 → 6），
但 `_new_candidates()` 又按上一季起点再判一次季、再减一次偏移，结果全被当成「不属于本季」丢掉。

修法：`_new_candidates(normalized=True)` 不再重复判季/换算（`search_for()` 已归一化）；
`check_subscription` 改用 `ctx.start_ep` 定起点。

### 2. 上一季撞号污染水位线（单部）

重新编号的季（第 2 季起点 = 1）里，第一季的「第 12 集」标题没有季标识、集号又落在本季 [1,12] 区间，
被当成「第二季最新一集」下载后，`last_episode` 顶到 12，之后第二季真正的 1..8 集全被「不往回下载」挡住。

修法：

- `util.apply_season_rules(prev_end=…)`：起点 ≤ 1 的季，没本季标识且集号 ≤ 上一季上界 → 判上一季丢弃；
  集号 > 上界 → 顺延编号并按 `offset = prev_end` 换算。拿不到上界就退回旧规则（不筛）。
- `meta.fetch_prev_season()`：从 Bangumi 关联条目（前传 / 前作 / 前篇）取章节表上界，写进本季缓存；
  `ensure_ranges()` 同时维护「本季章节 + 上一季范围」，启动时后台补齐所有订阅。
- `watcher._fix_poisoned_watermark()`：**有证据才修**——水位线那一集的 history 记录必须属于上一季，
  才降到其余本季记录的最大集号；没证据不动（防止重复下载）。
- `_probe/fix_watermark.py`（新增）：离线预演 / 应用同一套修复，`--apply` 才写盘，先备份。

### 3. 回归测试

- `tests/test_watcher_season.py`：新增 `AutoDownloadRegressionTest`（完整链路
  `filter_items → _new_candidates(normalized=True)`、撞号丢上一季、顺延编号换算、无上界退回旧行为）
  与 `PoisonedWatermarkTest`（自愈 / 合法进度不动 / 没证据不动）。
- `_probe/t_auto_download_dryrun.py`（新增）：复制一份数据、只记录不下载的端到端 dry-run，
  验证「水位线自愈 → 按每轮上限逐轮补」。

---

## 部署：常驻改由 AlwaysUp 托管

- 部署目录与下载根目录彻底分开（部署副本搬到独立的程序目录），文档里统一写 `<部署目录>`。
- README §五 整节重写为 AlwaysUp 托管（General 页配置表、启停命令、升级流程、任务计划备选）；
  ARCHITECTURE 新增 §九「进程托管与部署」。
- **只允许跑一份实例**：AlwaysUp 之外的 `start.bat` 只用于手工调试；两份实例会抢写 `data/`。

## 文档

- README 第九节「注意」扩到 13 条（新增：季判定只算一次 + 上一季撞号）。
- AGENTS.md 部署形态一栏同步为 AlwaysUp 托管。

---

## 升级方式

1. 覆盖 `app/` 目录（没有构建步骤、没有新增第三方依赖、没有安装包）。
2. **必须重启进程**（本版改的是后端）：AlwaysUp 里 Restart，或先停服务再启动。
   前端也一定要重启：`?v=` 资源版本号是进程启动时算的，不重启浏览器会继续用旧 JS/CSS。
3. 配置 schema 仍是 **3**，不需要手动迁移；季判定规则变了，旧的搜索缓存会按 `warmup.SEARCH_SCHEMA`
   自动作废重搜。
4. 已有订阅不用手动改：重启后首轮追番会自动检查被上一季顶高的水位线
   （日志里会写「已下载集号被上一季的集数顶高：12 → 0」），随后按每轮最多 3 集往下补。

## 验证

- 离线单测：`python tests\run_all.py`（不联网，不碰真实 `data/`）。
- 只读诊断 / 预演（可对着部署副本的 `data/` 跑，不下载）：
  `_probe/t_auto_download_fix.py`、`_probe/t_auto_download_dryrun.py`、`_probe/fix_watermark.py`。

## 已知限制

- 三个资源站都是外部站点，改版 / 限流 / 证书问题随时可能让某个站静默返回空。
- `ARCHITECTURE.md` 第八节仍有 6 条 TODO（不影响使用）。
- 运行期数据全在 `data/`，**不进版本库**；换机器要自己带走 `config.json`。
