# 项目状态（交接单）

> 每个新会话开工前先读这个文件；收工前更新它。
> 规则和流程见 `AGENTS.md`；**这里只写会变的现状，不写规则。**

最后更新：2026-11-19

## 当前状态

| 项 | 值 |
| --- | --- |
| 版本 | **1.4**（README 顶部 = 1.4；tag `v1.4` 打在「发版」提交上，即本文件所在提交。上一版 `v1.3` → `23e8b72`） |
| 配置 schema | `data/config.json` 里 `"version": 3`（**不是 App 版本**，别混；本批没动配置） |
| 最后一次提交 | **本文件所在提交**（发版 1.4：版本号、`release-notes.md` 重写、STATUS）；上一笔 `2781e9f`（补记自动追番修复） |
| 分支 / 远端 | `main` 跟踪 `kelstna/main`（https://github.com/kelstna/anime-auto-downloader）；**本次会话已 push**：`main` + tag `v1.4` 都推到远端，并发了 GitHub Release |
| 工作区 | 干净（本批提交后） |
| 服务 | **AlwaysUp 托管**（服务全名 `Anime Auto Downloader (managed by AlwaysUpService)`，`python.exe -m app.main --no-browser`，工作目录 `<部署目录>`）。**本批改完后端代码，需要用户在 AlwaysUp 里重启一次应用**（本会话不是管理员，停不掉服务） |
| 部署副本 | **`<部署目录>`**（本机真实路径见本地笔记，不进仓库）。本批已同步 `app/core/{util,rules,meta,watcher}.py` 与 `app/main.py`（SHA256 逐一比对一致），**新代码要重启才生效** |
| 测试 | `python tests\run_all.py`：**全部通过**（2026-11-19 本批，332 例 = 329 通过 + 3 跳过 + 0 失败 / 0 错误）。跑法见「已知问题 10」 |
| 产物 | 无（本地服务，没有 APK/安装包） |

## 本次会话：发版 v1.4（推送 + GitHub Release）

- **版本**：README 顶部 1.3 → **1.4**，ARCHITECTURE 标题同步改 v1.4；tag `v1.4` 打在本次发版提交上
  （顺序按铁律 5：先改 README，再打 tag）。
- **发版材料**：`release-notes.md` 重写成 **v1.4**（自动追番「无更新」的两条根因与修法、AlwaysUp 托管、
  升级步骤），直接当 GitHub Release 正文。
- **推送**：`main`（`23e8b72` 往后 6 个提交：自动追番修复 + 端到端 dry-run + 部署文档 + 两笔发版）
  + tag `v1.4` → `kelstna`，并建 GitHub Release。
- **脱敏**：`STATUS.md` 里 2026-11-13 与 11-19 两批写进去的部署绝对路径（程序目录、旧部署目录、下载根目录）
  全部换回 `<部署目录>` / `<旧部署目录>`，与铁律「交接文档不写本机绝对路径」对齐。
- **测试**：受限沙箱里 `tempfile.mkdtemp()` 建的目录连清理都 Access denied（已知问题 10），本会话没重跑；
  引用 2026-11-19 的记录（全部通过）。本批**没改运行代码**，只动文档 + 版本号。

## 本次会话：修「自动追番永远 无更新」（2026-11-19）

**用户报的现象**：冰之城墙 第二季（3/26）、转生就是剑 第二季（3/12）、药屋少女的呢喃 第三季（4/60）
全都显示「搜索到 N 条，无更新」，一条都不自动下。

**只读诊断结论（17 部全扫，见下面的表）**：两条独立原因，都在候选筛选，跟 qB / 站点 / 订阅设置无关。

1. **季判定被算了两次（系统性，5/17 部中招）**
   `watcher.search_for()` 已经用 `rules.filter_items()` 把集号换算成本季编号（药屋 54 → 6），
   但 `_new_candidates()` 又按 `base=49` 再判一次季、再减一次偏移 → 全被当成「不属于本季」丢掉。
   实测：药屋、冰之城墙、黑色五叶草(171)、野生的大魔王(13)、凡人修仙传(177) **把水位线归零后候选仍是 0**。
2. **上一季撞号污染水位线（单部）**
   转生就是剑 第二季：Bangumi 起点 = 1（重新编号），第一季的第 12 集标题没有季标识、集号 12
   落在本季 [1,12] 区间 → 2026-11-01 批量订阅时被当成「第二季最新一集」下载，`last_episode` 顶到 12，
   之后第二季真正的 1..8 集全被「不往回下载」挡住。

**改了什么**（季判定仍只动 `rules.py` + `util.py` 这一处）：

- `util.apply_season_rules(prev_end=…)`：**重新编号的季**（第 2 季起、起点 ≤ 1、知道上一季上界）新增规则 ——
  没本季标识且集号 ≤ 上一季上界 → 判上一季丢弃；集号 > 上界 → 顺延编号，`offset = prev_end` 换算。
  上界拿不到就退回旧规则（不筛）。
- `rules.SeasonContext.prev_end` 从缓存读 `prev_end_ep`，并传给 `apply_season_rules`。
- `meta.fetch_prev_season()`：从 Bangumi 关联 `/v0/subjects/{id}/subjects` 找「前传 / 前作 / 前篇（type=2）」，
  取它章节表的 sort 上界写进本季缓存（`prev_subject_id/prev_start_ep/prev_end_ep/...`）；
  `meta.ensure_ranges()` 把「本季章节 + 上一季范围」一起维护（7 天一刷）；
  `meta.ensure_ranges_async()` 在 `main.py` 启动时后台补齐所有订阅（也顺带补新订阅缺失的 `start_ep`）。
- `watcher._new_candidates(normalized=True)`：`search_for()` 已经归一化过，**不再重复判季/换算**；
  `check_subscription` 同时改用 `ctx.start_ep` 定起点（不再从已换算的候选集号反推）。
- `watcher._fix_poisoned_watermark()`：撞号误下的记录把水位线顶高时，**有证据才修** ——
  水位线那一集的 history 记录必须属于上一季，降到其余本季记录的最大集号；没证据不动（防重复下载）。
  `check_subscription` 每轮先跑它。
- `_probe/fix_watermark.py`（新增）：离线预演/应用同一套修复（`--apply` 才写盘，先备份）。
- 测试：`tests/test_watcher_season.py` 新增 `AutoDownloadRegressionTest`（完整链路
  `filter_items → _new_candidates(normalized=True)`、撞号丢上一季、顺延编号换算、无上界退回旧行为）
  与 `PoisonedWatermarkTest`（自愈 / 合法进度不动 / 没证据不动）。

**实测（工作区新代码 + 部署副本真实数据，只读脚本 `_probe/t_auto_download_fix.py`）**：

| 订阅 | 上一季上界 | 水位线 | 搜索结果 | 候选（修前→修后） |
|---|---|---|---|---|
| 冰之城墙 第二季 | 14 | 5 | 7 条（本季 1..7） | 0 → **2**（第 6、7 集） |
| 转生就是剑 第二季 | 12 | 12→0（自愈） | 8 条（本季 1..8） | 0 → **8**（第一季同号集全部丢弃） |
| 药屋少女的呢喃 第三季 | 48 | 6 | 6 条（本季 1..6） | 0 → 0（**正确**：1..6 都已下过） |

**端到端 dry-run（`_probe/t_auto_download_dryrun.py`，复制数据 + 只记录不下载）**：转生就是剑 水位线自愈 12 → 0 并会下第 1/2/3 集（只挑第二季标题）；冰之城墙会下第 6/7 集；药屋 0 集（正确）。每轮最多 `max_episodes_per_round`（默认 3）集，所以转生就是剑的 1..8 会分 3 轮下完。

**还没做的一步**：服务由 AlwaysUp 托管，本会话不是管理员、停不掉它；旧的实例（旧代码）仍在
`127.0.0.1:7788` 上跑，并会用内存里的旧订阅数据反复覆盖 `subscriptions.json`。
**用户需要在 AlwaysUp 里重启一次「Anime Auto Downloader」**，新代码才生效：
重启后首轮追番会自动修「转生就是剑」的水位线（日志里会有「已下载集号被上一季的集数顶高：12 → 0」），
随后按每轮最多 3 集往下补。

## 上一次会话：部署副本搬到独立程序目录 + 托管交给 AlwaysUp（2026-11-13）

**为什么搬**：原来运行副本放在下载根目录（`download.root`）下面，资源目录和程序目录混在一层；
搬到独立的程序目录（与其它服务同处）后，和下载目录彻底分开。

**机器侧做了什么**（都是配置层，没有改代码）：

1. 停掉 `pythonw -m app.main --no-browser` 的旧实例（PID 24848）→ 7788 释放。
2. `robocopy /E /COPY:DAT` 把 `<旧部署目录>` → `<部署目录>`；
   校验：两边 **549 个文件 / 94.1 MB** 一致，`app\main.py`、`app\web\app.js`、`data\subscriptions.json`、
   `data\config.json`、`data\app.log` 的 SHA256 逐一相同；新实例启动后日志写
   `配置目录：<部署目录>\data`（`data/app.log` 里的一行），确认跑的是新副本。
3. 从新目录启动验证：`GET /` → 200，监听 `0.0.0.0:7788`（`allow_lan=true` 未变）。
4. 验证完删掉旧目录（下载根目录只留番剧）。
5. **旧计划任务 `AnimeAutoDownloader` 还指向旧路径**：当前 shell 不是管理员，
   `schtasks /Change`、`Register-ScheduledTask` 都被拒（`Access is denied`）。它现在指向已删目录，
   登录时只会失败退出（不会起第二份实例）。**等 AlwaysUp 跑通后在「任务计划程序」里删掉它**（需管理员）。

**文档侧改了什么**：

- `README.md`：§一 功能表「自启动」行；§五 整节重写成「AlwaysUp 托管」（General 页配置表 + 三条启停命令 +
  升级流程 + 任务计划备选「二选一」）；§六 快速配置第 3 步补「用 AlwaysUp 的答 N」。
- `ARCHITECTURE.md`：新增 §九「进程托管与部署」（三种托管方式对照、AlwaysUp 关键参数、
  为什么只允许一份实例、升级与排查入口）。
- `AGENTS.md`：§1 部署形态那行改为「AlwaysUp 托管 / start.bat 手工与调试」。
- 文档里一律写 `<部署目录>`，不写本机绝对路径（铁律：交接文档可换机器）。



## 本次会话：发版 v1.3（推送 + GitHub Release）

- **版本**：README 顶部 1.2 → **1.3**，ARCHITECTURE 标题同步改 v1.3；tag `v1.3` 打在本次发版提交上
  （顺序按铁律 5：先改 README，再打 tag）。
- **发版材料**：新增 `release-notes.md`（v1.3 说明，可直接当 GitHub Release 正文）。
- **样例配置入库**：`data/config.example.json` 去掉本机用户名与下载根目录、`version` 改成 3；
  `.gitignore` 从 `data/` 改为 `data/*` + `!data/config.example.json`
  —— 铁律 2 说的「唯一例外」以前其实没生效，README 引用了这个文件但仓库里没有。
- **脱敏**：`STATUS.md`、`_probe/refresh_meta.py` 里的本机绝对路径换成 `<部署目录>` / `<安装目录>`。
  **注意：旧提交的历史里仍能看到原路径**（本次没有改写 git 历史，按铁律 11）；从本提交起 HEAD 是干净的。
- **推送**：`main`（13 个提交）+ tag `v1.3` → `kelstna`，并建 GitHub Release。
- **没跑测试**：受限沙箱里 `tempfile.mkdtemp()` 建的目录连清理都 Access denied（已知问题 10），
  用户没批准切完全权限。本批只动了文档 + 样例配置，**没改运行代码**；上一批的测试记录是全绿。

## 本次会话（续）：修「修改订阅点了保存没生效」

**用户反馈（原话）**：修改订阅点保存后没有修改成功（截图里他在**资源列表**把字幕组改成「桜都字幕组」，
点保存，toast 却是「订阅已更新（字幕组 动漫花园 · LoliHouse）」）。

**根因**：`addSubscriptionFromResList()` 在 edit 模式下直接 `addSubscription(null)`，
读的是 `#s-*`（订阅设置里预填的旧值），**完全没用资源列表那一页 `#f-*` 上的改动**。
当初是怕「浏览用的筛选」污染订阅设置，结果变成用户改了也白改。

**修法**（`app/web/app.js`）：

1. 新增 `syncSubFormFromResFilters()`：把 `#f-source / #f-group / #f-res / #f-lang` 里
   **用户真的改过**的项写回 `#s-*`，再走原来的 `addSubscription()`。判「改过」的基准是
   `modal.resFilterBaseline`（`applySubscriptionFilterToFilters()` 每次预选后记下的快照）——
   没动过的项保持订阅原值，避免「订阅限定的项这一轮没搜到 → 筛选条是空白 → 把设置洗掉」。
2. 组名要配回站点：`#s-group` 的 value 是 `站点::组名`，新增 `setSubGroupValue()`，
   选项里没有就补占位项（不让刚选的组被静默丢掉）。
3. 切到「订阅设置」页签时也同步一次（`switchTab('sub')`），两个页签显示同一套值。
4. 保存成功后用新订阅对象再预选一次 `#f-*`，资源列表立刻反映新设置。
5. `source_ids`：edit 模式选「不限」现在会真的清空（以前会保留旧值）。

> 已入库：**`f72123e`**。验证：`_probe/t_edit_sub_ui.py` 扩到 **40 项**（含截图断言），新增两段回归：
【7】把 `#f-group` 改成「爱恋字幕社」→ 点资源列表的「保存修改」→ 提交的 body 必须是
`group=爱恋字幕社 / sub_group=kisssub::爱恋字幕社`（**修前提交的是老组，就是这个 bug**）；
【8】什么都不改直接保存 → 字幕组/分辨率保持订阅原值（防洗掉）；另断言 toast 文案里写的是**刚改的组**。

## 本次会话：修改订阅 = 整套弹窗（+ 一次被否决的第一版）

> 已入库：**`c74308c`**（撤掉被否决的第一版之后重做的那一笔）；被否决的第一版是 `3f118cf`。

最终交付（**纯前端，后端零改动**，不触发铁律 6 的缓存失效）：

1. **修改订阅打开的就是点卡片那一整套弹窗**：`tabs.hidden = backfill`（edit 不再隐藏页签栏），
   默认 `switchTab('res')`（停在**资源列表**）。
2. **弹出的资源列表按订阅自动筛选**：`applySubscriptionFilterToFilters()` 在 `edit` 模式下也跑
   （与「补下载单集」共用同一个函数；订阅限定的项本轮没有就不锁，并写在提示条里）。
3. **主按钮改「保存修改」**：`#btn-sub-add-res` 与 `#btn-sub-add` 都改文案，且不再因「当前筛选没资源」置灰；
   `addSubscriptionFromResList()` 在 edit 模式下直接保存设置（不带 resource、不带 filters，不重新下载）。
4. 资源列表顶部的提示条按模式分两套文案（`renderBackfillHint()`）：补下载 vs 修改订阅。
5. **订阅设置那一页保持原样**：`index.html` / `styles.css` 与改动前**逐字节相同**（`git diff` 无输出），
   只改 `app/web/app.js`（+53 / −22）。

**被否决的第一版（已撤）**：先在订阅设置页加了「筛选结果」只读表（`#sub-results` + 含合集开关 +
整页滚动 + 落点吸底），用户明确说「订阅设置底下的筛选结果不需要，你不要改动原来的」——
按原话把 `index.html` / `styles.css` 整个退回，相关 JS 全部删除，只看资源列表就够了。
教训写进 README「注意 12」：**修改订阅就是整套弹窗，别再往订阅设置页里塞预览区块。**

涉及文件：

```
app/web/app.js（唯一有代码改动的文件）
_probe/t_edit_sub_ui.py（新增：Chrome headless + CDP 探针，29 项；含「订阅设置页结构 = 原版」的守卫）
_probe/ui_fixture.html（make_fixture.py 重生成）
README.md（§一.3 新增第 5 条「改一条已有订阅的设置」、第九节新增「注意 12」）
ARCHITECTURE.md（§③ 补「修改订阅」流程、§六 弹窗两个页签的职责）
AGENTS.md（「注意 1~11」→「1~12」两处）  STATUS.md
```

验证记录：

- `python tests\run_all.py` → **全部通过**（0 失败 / 0 错误）
- `python -X utf8 _probe\t_edit_sub_ui.py`（**只用 Google Chrome**）→ **29 项全过**：
  订阅设置页结构 = 原版（无 `#sub-results`、无 `#tab-sub` 样式规则）；修改订阅两页签都在、默认资源列表；
  `#f-group=桜都字幕组`、`#f-res=1080p`、表里只剩 2 条、提示条写「已按订阅筛选」；
  两个按钮都是「保存修改」；点它提交的 body 不带 `resource`
- 已把 `app/web/{index.html,app.js,styles.css}` 复制到部署副本 `<部署目录>\app\web\`
  （SHA256 逐个一致），**并按顺序跑了那边的 `stop.bat` → `start.bat`**（新 PID 58548）；
  线上 `/` 已确认不含「筛选结果」，服务端 `app.js` 含「保存修改」且不含 `renderSubResources`

> **改了前端一定要重启服务，不能只刷新页面**：`server._ASSET_VERSION` 是进程启动时按
> `styles.css+ui.js+app.js` 内容算的哈希，而带 `?v=` 的资源按 `max-age=3600` 缓存 ——
> 不重启，版本号不变，浏览器会继续用旧 JS/CSS（本会话就踩了：14:33 复制了新文件，
> 用户 14:40 刷新看到的还是旧界面）。重启后页面里的 `?v=` 变成新哈希，浏览器自动重新拉取。

## 上一批（已入库，待你验收）：`861aaf7` + `da09195`

四件事在同一个提交里（1~3 是上一批在途改动，4 是本次修的）：

1. **手动搜索升级为「联网关键词的唯一来源」**
   填了词就只按这个词联网搜、留空就按番剧名/别名搜；点「手动搜索」**强制联网**（吸收原来的
   「重新搜索」按钮）。关键词进订阅的 `custom_keyword`，之后自动追新只用它；
   缓存键带 `kw=` 且**只认自己的缓存**，绝不回退别名口径（`server._pick_search_cache`）。
2. **合集 / 剧场版判定**
   `END` / `FIN` 是最终话、**不是**合集（修「自动追番永远下不到最后一集」）；`[Movie]` / `剧场版`
   标 `is_movie`、不算合集也不隐藏；`(Part N)` 是分段标记不是集号。
3. **集号解析修复** + 配套测试（`parse_episode_range` 重写、`_NON_EPISODE_NUMBERS`）。
4. **批量订阅的字幕组候选改挂预热缓存**（2026-11-01 本次）
   根因：`/api/groups/cached` 只遍历 `subs.all_subs()`，13:16 订阅被清空后候选池归零，
   批量订阅弹窗的字幕组下拉只剩「不限字幕组」。现在：
   - 后端 `GET /api/groups/cached?subject_ids=1,2,…`：候选从预热缓存 `search_<id>.json`
     的 `items[].source/group` 汇总，订阅只作**附加来源**（并集）；不传参 = 旧口径
   - 前端 `loadBatchGroups()` 传当前勾选；候选为空时弹窗里给一句原因提示（`#batch-group-hint`）
   - 只读缓存不联网；不碰解析/筛选 → **不触发铁律 6 的缓存失效**
   - **性能坑（当次就修了）**：候选第一版照搬了 `normalize_items()`，对 34 部 × 约 5800 条
     重算派生字段，接口实测 **25.9 秒**。改成只读缓存里的原始 `source`/`group`
     （`group` 缺失才用 `extract_group(title)` 兜底）后：34 部 **119 ms**、6 部 **19 ms**。

涉及文件：

```
# 1~3（上一批在途改动，本次一并入库）
app/core/util.py  app/core/warmup.py  app/sources/base.py  app/sources/engine.py
app/web/app.js    app/web/index.html  app/web/server.py    app/web/styles.css
README.md         ARCHITECTURE.md
_probe/ui_fixture.html  _probe/ui_fixture_template.html  _probe/t_manual_keyword_ui.py（新增）
tests/test_util.py  tests/test_engine.py  tests/test_manual_keyword.py
# 4（本次修复）
app/web/server.py  app/web/app.js  app/web/index.html  app/web/styles.css
tests/test_groups_cached.py（新增）  README.md  ARCHITECTURE.md  STATUS.md
```

> 测试已全绿；4 还额外做过接口实测：6 部勾选 → 61 个组 / 19 ms，34 部勾选 → 299 个组 / 119 ms。
> 剩下的是**页面上点一遍**（见下面「待验收」第 8 条）。

## 待验收

### 本批（部署副本搬到独立程序目录 + 交给 AlwaysUp）

1. **AlwaysUp 里加应用**（步骤见 README §五）：Name `Anime Auto Downloader`、Application
   `C:\Program Files\Python312\python.exe`、Arguments `-m app.main --no-browser`、
   **Start in directory = `<部署目录>`**、Start the application = Automatically 开机；
   Logon 保持 Local System；Restart 勾「退出后立即重启」；Extras 勾捕获输出到
   `<部署目录>\data\alwaysup.out`。
2. **服务状态**：`sc.exe qc "Anime Auto Downloader (managed by AlwaysUpService)"` 里 `START_TYPE : 2 AUTO_START`；
   `Get-Service "Anime Auto Downloader*"` 是 `Running`。
3. **端口与页面**：`netstat -ano | findstr :7788` 有 LISTENING（PID 应是新的 python.exe）；
   `curl.exe -s -o NUL -w "%{http_code}" http://127.0.0.1:7788/` → `200`。
4. **停止/启动往返**：AlwaysUp 里点 Stop → 7788 消失；点 Start → 7788 回来且页面正常。
5. **自愈**：`Stop-Process -Id <PID> -Force` → 10 秒内出现新 PID、7788 重新监听。
6. **删旧计划任务**：`schtasks /Query /TN "AnimeAutoDownloader"` 报找不到（现在这条还指向已删的
   `旧部署目录`，**要删掉**，否则登录时白报一次错；需管理员）。
7. **重启电脑**：不登录 Windows 也能打开 `http://127.0.0.1:7788/`（这是换成服务后最大的变化）。
8. 页面实测：我的订阅条数、追番一轮正常；`data/alwaysup.out` 里有启动输出。

### 上一批（修改订阅 = 整套弹窗）

0. **保存链路**（16:2x 刚修的）：修改订阅 → 在**资源列表**把字幕组 / 语言 / 分辨率改一改 →
   点这页的「保存修改」→ toast 里的组必须是你**刚改的那个**（旧版这里是旧的，等于保存失败）；
   再点一次不改 → 订阅设置保持原值不被洗掉。
1. 「我的订阅」→ 任意订阅 → **修改订阅**：弹窗**两个页签都在**（资源列表 / 订阅设置），
   **默认停在资源列表**，且**已按这条订阅的字幕组 / 语言 / 分辨率筛好**（顶部提示条写
   「已按订阅筛选：…（可自行放宽）」）；订阅限定的项这轮没搜到就不锁它，提示条会写明哪一项没过滤。
2. 两个页签上的主按钮都是**保存修改**；点它 → 提示「订阅已更新」，订阅里的设置被改掉，
   **不会重新下载**；资源列表行内「下载」是「只给这条订阅补这一集」，不动设置。
3. **订阅设置那一页必须还是老样子**（上半部分四项限定条件 + 预览行 + 按钮，没有多出任何表/区块）。
4. 已订阅的番剧点卡片进「订阅设置」，字幕组下拉仍会默认选中订阅里的组（老行为，没动）。
5. 点卡片（即「加入订阅」入口）不该受影响：两页签、默认资源列表、筛选条不预选（除了已有订阅的组）。

### 上一批（手动搜索 / 合集判定 / 批量订阅字幕组）

1. 弹窗搜索框填词 → 日志/网络里确认**只按这个词**联网搜；留空 → 按番剧名/别名搜。
2. 点「手动搜索」**必走联网**（不吃缓存），页面上不再有「重新搜索」按钮。
3. 加订阅后订阅里存了 `custom_keyword`；之后自动追新只用它；点「恢复自动搜索」能清空。
4. `Show - 12 END` 这类标题**不再被当合集**，自动追番能下到最后一集。
5. 剧场版那几条显示「剧场版」，不被「含合集」开关藏掉。
6. 同一部番换关键词 → **不串用**别名口径的缓存（换词会重新联网一次）。
7. 改了 `index.html` 后要重跑 `_probe/make_fixture.py`，再跑 UI 探针 —— 否则测的是旧 mock 页面（跟重启服务无关）。
8. **字幕组候选走预热缓存**：勾选几部 → 点「批量订阅」→ 下拉里要有组（**订阅为 0 条时也要有**）；
   把资源站选成「动漫花园」后只出现该站的组；候选为空时弹窗里有一句原因提示。
   接口自查（命令行）：`curl "http://127.0.0.1:7788/api/groups/cached?subject_ids=502499,554779"`。

## 已知问题 / 限制

1. `ARCHITECTURE.md` 第八节列的 6 条 TODO 都还在（「按当前筛选订阅」没传 `all_seasons`、批量订阅优先级提示、
   `shoot_ui_batch.py`/`cdp_ui.py` 各一条断言基于旧交互、篇章集号字面不一致、`aniparse` 可选、罕见编号重叠）。
2. **文档里的用例数过期**（2026-11-01 观察：README 写 274、ARCHITECTURE 写 296、实测 325 例）。
   改文档时别再写死数字，统一写「跑 `tests\run_all.py` 看摘要」。
3. `data/config.example.json` 的**脱敏已完成**（2026-11-01 发版）：去掉用户名与下载根目录、`"version"` 升到 3，
   并随仓库入库。注意 `app/data/t2s.tsv` 是**本地产物**（缺省会回退到手写表），
   收工的 `git add -A` 会把它带进去，提交前看一眼。
4. 运行期数据全在 `data/`、**不进库**：换机器/重装要自己带走 `config.json`，否则等于重新配置。
5. 订阅/关键词学习记录没有 git 兜底；只有 `subs.py` 删除订阅时自动留 `.before-delete-*.bak`（最多 20 份）。
6. 三站都是外部站点：改版/限流/证书问题随时可能让某个站静默返回空（历史上 Nyaa 因 `search(lang=…)`
   签名不匹配整站静默空结果过）。
7. 交接三件套**刻意不写本机绝对路径**（DSH 以项目根为 cwd，命令全用相对路径）：换机器、搬目录都不用改文档。
   （唯一的例外是下面第 8 条要说明运行位置，不得不写死一个路径。）
8. **运行中的服务跑的是「部署副本」**（`<部署目录>`；2026-11-13 从旧部署目录搬来）：`app/` 与本工作区同步，数据目录也在那边的 `data/`。改完源码的生效步骤是：
   改 `app/` → 复制改动文件到那边的 `app/` → `AlwaysUp.exe -restart "Anime Auto Downloader"`。
   **别在部署目录里双击 `start.bat`**（会在 AlwaysUp 之外再起一份，端口顺延到 7789、两份进程抢写 `data/`），
   也**别在工作区里 double-click 任何 .bat**（`%~dp0` 会让它拿工作区那份旧 `data/` 起服务）。
   本工作区的 `data/app.log` 停在 2026-10-22，别拿它看现状。
9. **订阅已恢复**：部署副本的 `data/subscriptions.json` 现有 **17 条**（2026-11-01 14:37 复核，
   40913 字节；13:16 清空时的快照 `.before-delete-20261101-131621.bak` / `-131623.bak` 还在，可回退）。
10. **跑测试的两个环境坑**（2026-11-13 实测定稿）：
    - 受限沙箱下 `tempfile.mkdtemp()` 会被拒绝访问 → 测试报 `PermissionError: …\.json.tmp`。
      **切「完全权限」(danger-full-access) 再跑**。
    - **本机直连外网是黑洞**（走 127.0.0.1:7890 代理，直连 SYN 无响应）：`tests\run_all.py` 会卡在
      `bangumi.get_subject` 上（单次 10~75 秒，全套跑不完）。用「快速失败」的离线写法跑，结果与联网无关：
      ```powershell
      $d = "$env:TEMP\anime-test-offline"; New-Item -ItemType Directory -Force $d | Out-Null
      [IO.File]::WriteAllText("$d\config.json", '{"proxy":{"enabled":true,"url":"http://127.0.0.1:9","for_bangumi":true,"for_sources":true}}')
      $env:ANIME_DATA_DIR = $d
      python tests\run_all.py      # 165 秒 / 325 例全绿
      ```
      端口 9 是关的 → 连接立刻被拒 → 走离线回退分支，和历史上「直连失败」的跑法等价。
    - 浏览器探针只认 **Google Chrome**（用户明确要求，别换 Edge）。

## 下次可以做的（候选，等用户挑）

- **把 AlwaysUp 这步走完**：用户手点添加（README §五），我这边按「待验收 · 本批」1~8 条逐项验；
  验完删掉指向旧路径的计划任务 `AnimeAutoDownloader`（需管理员）。
- 上一批（修改订阅 / 手动搜索 / 合集判定 / 批量订阅字幕组）的待验收条目也还没真机走过，可一并走。
- 修 ARCHITECTURE 那 6 条 TODO，先挑「按当前筛选订阅没传 `all_seasons`」这条（用户能直接感知）。
- 文档统一：「测试多少例」改成「跑 `tests\run_all.py` 看摘要」，消灭几处过期数字。
- 跑一次全量 UI 探针回归（`_probe/shoot_*.py`），把过期断言更新掉。
- 若以后换机器：任务是「装 Python → 复制部署副本 → AlwaysUp 加应用」三步，`README §五` 与
  `§六` 已按这个顺序写好。

## 回滚

```powershell
# 全部在项目根执行（会话 cwd 就是项目根）

# 1) 只还原"已跟踪文件"的改动，未跟踪文件（探针、三份交接文档）不受影响
git checkout -- .

# 2) 要连未跟踪文件一起清：先预演，看清楚会删什么
git clean -nd            # 预演
git clean -fd            # 真删 —— 注意：本次新增的 AGENTS.md / STATUS.md / 新会话开场白.txt 也会被删

# 3) 最稳：把在途改动整包收起来，随时能取回
git stash push -u -m "WIP 手动搜索/合集判定"
git stash list           # 取回：git stash pop

# 4) 真正的"整仓回到某次提交"（丢弃一切未提交改动，含未跟踪）
git reset --hard 24c8f16
#    只退一个文件：git checkout 24c8f16 -- app/core/util.py

# 5) 老底仓：独立分支 backup-9919 → 9919e74（不在 main 的历史里）
git checkout backup-9919
```

**机器侧回滚**（退回到「任务计划 + 双击 start.bat」那套）：AlwaysUp 里 Stop 并把应用删掉 →
把部署副本整体搬回原位 → 双击 `install-autostart.bat` 重新注册任务计划。搬目录会打断前后端版本号，
搬完记得重启进程再刷新页面。

## 一分钟上手

```powershell
# 会话 cwd 就是项目根；路径含空格/中文，需要绝对路径时加引号

# 看状态
git log --oneline -4
git status --short

# 跑测试（约 9 秒，不联网）
python tests\run_all.py

# 重启服务（改了后端 / 前端必做）
& "<AlwaysUp 安装目录>\AlwaysUp.exe" -restart "Anime Auto Downloader"
# 或在 AlwaysUp 界面选中条目点 Restart；浏览器打开 http://127.0.0.1:7788
# 服务状态：Get-Service "Anime Auto Downloader*"
```

## 最近几次会话

| 日期 | 做了什么 | 提交 |
| --- | --- | --- |
| 2026-12-13（发版） | **发版 1.4**：README/ARCHITECTURE 版本号 1.4、`release-notes.md` 重写成 v1.4（自动追番「无更新」修复 + AlwaysUp 托管）；推 `main` + tag `v1.4` 并发 GitHub Release | 本次两笔提交 |
| 2026-11-13 | **部署副本搬到独立的程序目录**（与下载根目录彻底分开）：robocopy + 549 文件/94.1 MB 逐项校验、从新目录起服务验证 7788/200、删旧目录；**托管方式改 AlwaysUp**（README §五 重写、ARCHITECTURE 新增 §九、AGENTS 部署形态一句）；AlwaysUp 里点添加这一步留给用户 | 本提交 |
| 2026-11-01（发版） | **发版 1.3**：README/ARCHITECTURE 版本号 1.3、新增 `release-notes.md`、`data/config.example.json` 脱敏后入库（`.gitignore` 改 `data/*` + 例外）、交接文档里的本机路径脱敏；推 `main` + tag `v1.3` 并发 GitHub Release | `b58cd0a` + 本提交 |
| 2026-11-01（晚） | **修改订阅改成整套弹窗并按订阅自动筛选**：两个页签都保留、默认资源列表、`#f-*` 按订阅预选、主按钮「保存修改」；新增 `_probe/t_edit_sub_ui.py`（29 项）；第一版在订阅设置页加过「筛选结果」表，用户否决后**整个撤掉**（index.html/styles.css 退回原版）；已同步部署副本（刷新即生效） | `c74308c` |
| 2026-11-01（下午） | **修「批量订阅不显示字幕组」**：候选改从预热缓存 `search_<id>` 汇总（`/api/groups/cached` 新增 `subject_ids`），不再依赖订阅；新增 `tests/test_groups_cached.py`；同步 README/ARCHITECTURE；服务已重启并在接口层验证 | `861aaf7` |
| 2026-11-01 | 建立这套交接机制：`AGENTS.md` + `STATUS.md` + `新会话开场白.txt`（从"优化本地番剧播放"移植过来）；顺手实测测试与运行状态 | 未提交（本次只新增文档） |
| 2026-10-26 | 「最近更新」弹窗改成按自动追番的下载记录显示 | `24c8f16`（= tag `v1.2`） |
| 2026-10-23 | README 去掉「更新日志」段 | `39c2660`、`8da6bc6` |
| 2026-10-15 | 项目初始导入 | `160e0a3` |
| 未归档 | 手动搜索关键词 / 合集判定 / 集号解析（**在途，未提交**，见上文） | — |
