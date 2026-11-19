# 自动下载番剧（Anime Auto Downloader）

> ## ⚠️ 使用前必读
>
> - **本项目由 AI 编写**：全部代码由 AI 助手（DeepSeek，2026-10）按需求生成，**不是人工逐行手写**。
>   它是**非官方**项目，与 Bangumi、动漫花园、爱恋动漫（kisssub）、Nyaa、qBittorrent 等
>   任何第三方均**无关联、未获其背书**。
> - **本仓库不含任何受版权保护的内容**：不含番剧视频、种子、字幕、图片，也不含抓取结果快照。
>   资源是程序在你本机运行时，由**你自己**从上述公开站点检索得到的。
> - **不提供任何服务端中转 / 代理 / 缓存服务**，程序只在你本机运行、直连站点；
>   **不绕过任何付费或会员限制**，只访问无需付费即可看到的数据。
> - **仅供个人学习与自用**：请遵守你所在地区的法律与各站点用户协议；再分发或商用需自行取得授权，
>   使用产生的一切后果由使用者自负。
> - 下载的番剧视频版权归各自权利人所有，**请勿传播下载内容**。
>
> 详见 [NOTICE.md](NOTICE.md)。

从 **Bangumi** 拉取你在看的番剧，自动到 **动漫花园 / 爱恋动漫 / Nyaa** 搜索资源，选定字幕组后交给
**qBittorrent** 下载到 `<下载根目录>\<简体名>\`，并在后续剧集更新时自动追番。

- 形态：**本地 Web 服务 + 浏览器 UI**（启动后访问 `http://127.0.0.1:7788`），当前版本 **1.3**（修改订阅整套弹窗 · 手动搜索关键词 · 合集判定修复；界面沿用 1.2 的深/浅双主题）
- 依赖：**仅 Python 3.10+ 标准库**，不需要 pip 安装任何第三方包，重装系统后配置最简单
- 下载器：复用你现有的 qBittorrent（WebUI）

---

## 一、快速开始

### 1. 首次使用

```
双击 start.bat
```

浏览器会自动打开 `http://127.0.0.1:7788`。若没自动打开，手动访问即可。

> 想看到日志窗口就用 `start-debug.bat`；想结束进程用 `stop.bat`。
> 这两条只是**手工/调试**入口：装上 AlwaysUp 之后，日常启停走服务（见第五节），
> 不要再双击 `start.bat`，否则会起第二份实例（端口顺延到 7789、两份进程抢写 `data/`）。

### 2. 填写 Bangumi Token

1. 打开页面左侧「在看番剧」页
2. 点击 **获取 Token ↗**（跳转 <https://next.bgm.tv/demo/access-token>）复制令牌
3. 粘贴到 Token 输入框 → 点「保存并验证」
4. 点「拉取在看番剧」，看到番剧卡片（封面 + 名称）即成功

### 3. 选番剧 → 选字幕组 → 加入订阅

1. 点击任意番剧卡片，弹出资源窗口
2. 切到「订阅设置」标签页，**在这一页就能全部搞定**：
   - **限定字幕组**：下拉选择（选项来自各站真实搜索结果，含「N 条 · 来源站点」），选定后只从这个组下载
  —— **自动追番时也严格按这个组过滤**：站点搜索是模糊匹配（用「[ANi] 番名」去 Nyaa 搜照样会带回
  别的组），所以候选资源还会再用组名核对一次，不是该组的直接丢弃（回归：`tests/test_engine.py`
  的 `test_group_filter_only_keeps_chosen_group`）。组名匹配容忍繁简与「字幕组」后缀差异，
  但**不做 ASCII 短名前缀匹配**（`ANi` 与 `AnoZu` 曾被判成同一个组）
   - **限定分辨率 / 立即下载哪一集**：集数下拉会按所选字幕组与分辨率自动挑出每集最优的一条，
     显示成「第 13 集 · 桜都字幕组 · 1080p · 384.2MB」；默认「不下载」= 只订阅、之后自动追新
   - **下载目录 / 以后新集怎么下 / 总话数**
   - 下方预览行会实时告诉你「将订阅：番剧名 · 字幕组 · 分辨率 · 立即下载第 N 集 · 目录」
3. 点「加入订阅」即完成订阅（选了几集就同时推送下载）
4. 想挑别的版本（简体内嵌 / 简繁内封 / 合集）时，点「去资源列表挑选单集 / 合集」切到资源列表，
   可继续按 **资源站、字幕组、字幕语言、分辨率、排序、合集/噪声开关** 筛选，行内「下载」直接推送该条资源
5. **改一条已有订阅的设置**：在「我的订阅」卡片上点 **修改订阅** —— 打开的就是**和点卡片完全一样的那个弹窗**
   （资源列表 + 订阅设置两个页签都在），默认停在**资源列表**，而且**已按这条订阅的字幕组 / 语言 / 分辨率筛好**
   （订阅限定的项在这一轮结果里没有，就不锁它，页面顶部会写明哪一项没过滤）。改完在**任一页签**点「保存修改」
   都会写回订阅：**只改设置，不重新下载**；资源行的「下载」是「只给这条订阅补这一集」，不动设置
6. **自动搜索搜不到、或想指定某个写法**时，用资源列表顶部的 **手动搜索** 框：
   - 这个框就是**联网搜索用哪个关键词**的唯一来源：填了就按这个词联网重搜，留空就按番剧名/别名联网重搜
   - 输入关键词（可带字幕组名，例如 `ANi 药屋少女的呢喃`）→ 回车或点「手动搜索」，
     **只按这个词搜**（不再展开番剧别名），并按「站点 → 字幕组 → 语言 → 分辨率」继续筛选
   - 加订阅时这个词会**存进订阅**（资源列表「加入订阅」和「订阅设置 → 自定义搜索词」都会带上它），
     之后**自动追新也只用这个词**；点「恢复自动搜索」清空即可回到按番剧名/别名搜索
   - 「手动搜索」是**强制联网**的（不用缓存），所以它同时代替了原来的「重新搜索」按钮：
     想联网刷新就点它（关键词留空＝按番剧名/别名刷新）
   - 手动搜索有独立的缓存口径（不同关键词互不串味），换词会重新联网搜一次
   - 打开弹窗时也用它：**订阅里存了搜索词就按那个词搜**，不会显示成别名口径的结果

之后这部番就会**自动追新**：后台每隔 N 分钟用「字幕组 + 番剧名」搜索
（订阅里填了自定义搜索词就**只用那个词**，不再展开别名），
发现比已下载集数更新的剧集就自动加进 qBittorrent。

### 4. 批量订阅（首页的勾选框 / 全选）

在「在看番剧」页勾选多部番剧后，工具栏会出现批量操作：

| 按钮 | 作用 |
|---|---|
| 批量订阅选中番剧 | 按默认设置给每部建订阅，之后由后台自动追番下载 |
| 只拉取信息，不下载 | 只建订阅（`initial_mode=none`），把当前进度记为基线，只追以后的新集 |
| 清空选择 | 取消全部勾选 |

点「批量订阅」会先弹「批量订阅设置」窗口，里面是**一条条规则**（资源站 / 字幕组 / 字幕语言 / 分辨率），
按从上到下的优先级依次尝试：第一条没匹配到就试下一条，全都不匹配则该番不订阅；命中后只下**最新一集**，
之后交给自动追番。几条要点：

- **字幕组下拉的候选来自「勾选番剧的预热搜索结果」**（`data/cache/search_<id>.json` 里各站点真实出现过的组），
  不依赖「我的订阅」——把订阅清空后照样能选（以前只读订阅缓存，清空订阅就只剩「不限字幕组」）。
- 选了资源站之后，字幕组下拉只列该站的组。
- 候选为空说明这批番还没预热过（先点「拉取在看番剧」跑一遍），弹窗里也会直接给这句提示。
- 时间/带宽：候选只读缓存不联网，打开弹窗是秒开的。

### 5. 事后补下载某一集

在「我的订阅」页，每个订阅都有 **补下载单集** 按钮：点开即搜索该番资源，
选中某条后直接推送到 qBittorrent —— 用来补之前漏掉的某一集或整季合集，不用回首页。


---

## 二、功能说明

| 功能 | 说明 |
|---|---|
| 在看番剧 | 通过 Bangumi API 读取你「在看」收藏，卡片显示简体名 + 视觉图 |
| 多语言别名搜索 | 搜索关键词按 **简体 → 繁体 → 罗马音（英文组的首选，罗马音搜不到才用短英文名）交错**，**三种语言每种都会真搜一次**（不会因为简体已经搜到就跳过另外两种），**不用日文原名**；每个关键词都会清洗（去标点、多段用空格、去掉「第几季」），英文关键词连 ASCII 标点也去掉 —— 详见下面的「搜索关键词规则」 |
| 站点优先级 | 动漫花园 → 爱恋动漫 → Nyaa（可在设置页调整顺序、单独停用） |
| 字幕组筛选 | **在「订阅设置」页用下拉直接选**（选项来自各站点真实搜索结果）；动漫花园用原生 `team_id` 精确过滤，其余站点用关键词 + 结果收敛 |
| 字幕语言筛选 | 资源表带「语言」列（简体 / 繁体 / 简繁 / 日文 / 未标注），下拉里选哪类就**只留哪类**（精确匹配：选「简体」不会再混进「简繁」——用户反馈过）；识别规则见 `app/sources/base.py::detect_language`（繁体标注、`[GB_MP4]`、`[CHN SUB]`、`[中日双字幕]`、`[Ma10p_RAW]` 都能认） |
| 手动搜索 | 资源列表顶部的搜索框就是**联网搜索用哪个关键词**的开关：留空＝按番剧名/别名搜，填了就只按这个词搜；点「手动搜索」强制联网重搜（原「重新搜索」按钮已并入这里）；加订阅会记住这个词，之后自动追新只用它 |
| 一步订阅 | 选好「字幕组 / 分辨率 / 下载哪一集」→ 点「加入订阅」即可；**资源列表筛选完也能直接点「加入订阅」**（优先用表里点选的那一行） |
| 搜索结果表 | 资源列表显示来源站点、字幕组、语言、分辨率、大小、做种、发布时间；**点表头即可按该列排序**（再点切降序，第三下回到站点优先级），也可用筛选条里的「排序」下拉 |
| 长标题 | 标题列自动截断（省略号），**鼠标悬浮显示完整标题**；表格不再横向溢出，「发布 / 操作」列不用拖横向滚动条就能看到 |
| 只显示本季 | 同一系列的其它季资源不会出现在结果里（弹窗里会写「已隐藏 N 条其它季资源」），自动追番也只认本季 —— 否则订阅进度会出现「49 / 12 集」这种数字；判断规则见下面的「集数识别」 |
| 管理已下载 | 「我的订阅」页每张卡片都有 **管理已下载**：列出每次下载（集数 / 字幕组 / 大小 / 时间 / 完整标题），点「删除」＝删 qBittorrent 做种任务 + 本地文件 + 清掉该条记录（磁力里的 base32 infohash 会自动转成 qB 用的十六进制） |
| 跳 Bangumi 详情 | 「在看番剧」和「我的订阅」的**卡片封面右上角**有一个玻璃拟态小按钮（外链图标，与左上角复选框左右对称），点它新标签打开 `https://bgm.tv/subject/<id>`；点它**不会**顺带打开卡片自己的详情弹窗；鼠标悬浮有「在 Bangumi 打开详情页」提示 |
| 下次更新（北京时间） | 卡片上显示 **`下次更新 10-12 00:20`**（只留日期时间：卡片窄，周几与「北京时间」交给悬浮说明，免得被省略号截断）；**已完结的番显示 `已完结`**，不再编造下一次更新时间。鼠标悬浮给出完整说明：精确到年月日的北京时间、**日本时间**、**电视台**、**数据来源**。数据来自 bangumi-data，缓存在 `data/airtimes.json`，**每天后台刷新一次** —— 详见下面的「更新时刻」 |
| 在看全部显示 | 「在看番剧」页默认**不筛选**：Bangumi 在看里的番**全部**显示（含已完结的，卡片略微淡化 + 写「已完结」）。想只看还在播的，勾上「只看在播/未完结」 |
| 侧栏「最近更新」 | 左侧栏一小块，列出订阅里**近 2 天内更新过**的番（`airtime.aired_ts` 48 小时内，按最近一集播出时间从新到旧，最多 3 条）：`第 N 集 · 10-10 23:30 · 13 小时前`，24 小时内更新过的带「新」标；标题旁标着「近 2 天」口径。鼠标悬浮显示「已更新 + 下次更新 + 电视台 + 数据来源」；点一条直接跳到「我的订阅」并高亮那张卡片；近两天没更新时整块隐藏 |
| 「更多」弹窗 | 侧栏那块右上角点**「更多」**→ 弹出窗口列出**最近最多 50 条更新**（每部订阅的最新一集，按播出时间从新到旧；24 小时内的标「新」，已完结的排后面并标「已完结」）。点一行跳到「我的订阅」并高亮，✕ / 点背景 / Esc 都能关（`shots/41`） |
| 批量订阅 | 首页勾选多部番剧后，可批量订阅 / 只建订阅不下载 |
| 补下载单集 | 已订阅的番剧在「我的订阅」页可随时补下某一集或整季合集 |
| 管理已下载 | 每张订阅卡片可展开「管理已下载」：删某一条 = 删 qB 做种任务 + 本地文件 + 清记录 |
| 自动追番 | 后台定时检查，只下载「比已下载集数更新」的单集，合集默认不自动下载（避免重复拉全季） |
| **qBittorrent 掉线自动补下载** | 番剧更新时 qBittorrent 没开也丢不了：**先把这条资源（含磁力链）存进待下载队列** `data/pending.json`，qBittorrent 一恢复连接就在 ~1 分钟内自动补下载（独立巡检线程，不用重启程序、不用等下一轮追番）。侧栏出现 `待下载 N 集`（点一下立刻重试），订阅卡片上写清「待下载 N 集（第 14 / 15 集）：qBittorrent 恢复后自动补下载」，补完自动消失并提示 |
| 缓存 | token 未变即复用上次结果（15 分钟内秒开）；拉取在看后**自动预热全部番剧资源**（点开弹窗 0.01s 出结果）；过期的缓存先展示旧数据、后台悄悄刷新 |
| 下载目录 | `<下载根目录>\<Bangumi 简体名>\`，文件**直接落在番剧目录**（不再多包一层与种子同名的文件夹），qBittorrent 里自动打 `Bangumi` 分类与标签 |
| 局域网访问 | 「设置 → 服务」勾上 **允许局域网访问**（或配置 `server.allow_lan: true`）→ 服务监听 `0.0.0.0`，同一个 Wi-Fi 下的手机/平板打开设置页列出的地址即可（如 `http://192.168.1.100:7788/`）；地址列表会自动跳过回环/链路本地/代理 fake-IP 段。改完**要重启服务**才生效 |
| 代理 | 可设置 HTTP 代理，只作用于 Bangumi 与资源网站，**qBittorrent 永不走代理** |
| 主题 | 深色 / 浅色 / **跟随系统**（三态轮换，默认跟随系统，系统切换时实时响应） |
| 自启动 | 由 **AlwaysUp** 托管成 Windows 服务：开机即启动（不用登录）、退出自动拉起、Stop/Start 都在 AlwaysUp 里点；没装 AlwaysUp 的机器用 `install-autostart.bat` 注册任务计划，两条路二选一 |

### 界面（1.2 重做）

界面按「安静的片库」这条北极星重做：一屏里只有封面是彩色的，强调色只标记「当前在哪、正在做什么」。
改样式前先读 [设计记录](_probe/design/notes.md)，那里写了每条决定的理由；这里只列能直接用的规则：

| 项 | 规则 |
| --- | --- |
| 表面 | 只有两级：画布 / 卡片；输入与悬浮再抬一级。**不要**同时用「边框 + 重阴影 + 嵌套底色」表达层级 |
| 字号 | 五档：`--fs-micro` 11.5 / `--fs-meta` 12.5 / `--fs-body` 14 / `--fs-lead` 15 / `--fs-h1` 26（表格 13）；正文行高 1.6；数字一律等宽 |
| 控件 | 高 40px、圆角 10px；按下 `translateY(1px)+scale(.995)`；聚焦 3px 强调色光环。小按钮 32px |
| 颜色 | 只用 `--text/--text-2/--text-3`、`--surface*`、`--border*` 与 `--accent/--ok/--warn/--bad`；弱信息色必须 ≥4.5:1 对比度 |
| 图标 | 内联 SVG，16px，1.6 描边、圆头端点；不用 emoji 当图标，不引图标字体 |
| 动效 | 只做三处：按下反馈、视图切换（320ms 淡入 + 上移 4px）、首次进入卡片 28ms 错峰；尊重 `prefers-reduced-motion` |

改样式的自查：`python -X utf8 _probe/cdp_forms.py`（控件高度/对齐/圆角/字号一致性）、
`python -X utf8 _probe/cdp_test.py`（行高、溢出、对比度相关布局）、`python -X utf8 _probe/shoot_design.py`（一次截齐各页面）。

### 搜索耗时与缓存（弹窗为什么有时很快、有时要等）

弹窗里的资源列表和「补下载单集」都走 `/api/search`，逻辑是**先看缓存、没有才联网**：

| 情况 | 表现 |
| --- | --- |
| 预热过（后台每半小时会预热在看番剧） | **0.01 秒**返回，筛选在本地做（缓存里存的是全量资源） |
| 缓存键带了字幕组 / 语言 | 先精确查，查不到就回退到该番剧的默认缓存，仍然 0.01 秒 |
| 缓存键带了**手动关键词** | 只认「这个词」自己的缓存；这份没有就联网搜（**绝不拿别名口径的缓存顶替**——那样搜索框里的词就等于摆设） |
| 真的一條缓存都没有（新订阅 / 刚启动 / 点「手动搜索」） | 联网并发搜 3 个站点，正常 3~10 秒 |
| 某个站点抽风（例如动漫花园返回 HTTP 500） | 该站点**一次就停**（不再拿剩下关键词反复打），单站总预算 45 秒；这次结果会少一个站 |

所以「有时候转圈很久」通常只有两种原因：**冷缓存下的首次搜索**，或**某个资源站当时在报错/超时**。
界面上「用时 x.xxs · 来自缓存 · 命中 N 条 · 各站结果」那行就是给这件事看的。

### 搜索关键词规则（改 `bangumi.build_aliases` / `util.clean_keyword` 前先看这里）

站内搜索基本都是「标题 LIKE %关键词%」，关键词写错一个字就少一堆结果。规则是实测出来的：

| 规则 | 例子 | 为什么 |
|---|---|---|
| 中日文标点换成空格 | `野生的大魔王出现了！第二季` → `野生的大魔王出现了` | 标题里常写成「出现了！ 第二季」（带空格），带「！」的关键词一条都匹配不上：**2 条 → 11 条** |
| 去掉「第几季」 | `间谍过家家 第三季` → `间谍过家家`；`Season 3` / `S03` 同理 | 带上季数会漏掉同名的其它季与合集 |
| **英文那组用罗马音**（不是英文名） | `The Apothecary Diaries` → `Kusuriya no Hitorigoto`；`Seitokai ni mo Ana wa Aru`；`Zombie Sagashitemasu` | 用户要求「英文名搜索改成罗马音搜索」：中文字幕组的标题里几乎都带罗马音（`… / Kusuriya no Hitorigoto [49]`），而**英文名只会搜到欧美压制组**（ToonsHub 那种），一长串英文句子（`There is also a hole in the student organization!`）更是一条都搜不到 |
| 罗马音从哪来 | ① Bangumi 别名/罗马字字段里「像罗马音」的（含日语助词 no/ga/ni/wa、或日语特有音节 shi/tsu/kya…）② 日文原名（纯假名，或片假名外来语查表）转写 ③ 假名标题去掉 `#★♪` 这类装饰符再转 | 汉字读音没有词典转不了，所以优先用 Bangumi 已经给好的罗马字；`FX Senshi Kurumi-chan`（真罗马音）会排在 `FX Fighter Kurumi-chan`（英文别名）前面 |
| 英文名留作兜底 | 罗马音之后才是短英文名（≤4 个词、≤42 字符） | 罗马音搜不到时（部分站点只有英文标题）还能兜住；长句子别名直接丢掉 |
| 英文关键词**也去掉标点** | `STEEL BALL RUN JoJo's Bizarre Adventure` → `STEEL BALL RUN JoJo s Bizarre Adventure`（原样写法作为后面的兜底关键词保留） | 用户要求；中文关键词里 ASCII 标点仍保留（`FX Senshi Kurumi-chan` 去掉连字符反而搜不到） |
| 三种语言每种都真搜一次 | 简体 → 繁体 → 罗马音/英文交错排列，`wanted_groups` 里的语言没搜全就不收手 | 用户要求「三种搜索词的结果都显示」，不能因为简体先搜到就跳过繁体/英文 |
| **不用日文原名** | `FX戦士くるみちゃん` 不参与搜索 | 含假名的日文名在三个站点基本搜不到；日文原名只用来生成罗马字 |
| 关键词逐个补搜 | 三种语言都搜过、且条数够了（默认 ≥5）才停 | 以前「第一个关键词有结果就停」，换个写法能搜到的资源全漏了 |
| **每个名字都要轮到一次** | 候选按「清洗级别」分层展开：先各名字的清洗版，再各名字的激进版，最后原样兜底 | 以前一个名字一口气展开 3 个变体，前两个名字就吃掉 6 个槽位，第 3 个名字永远搜不到 |
| 简/繁名相同时不重复搜 | 繁体名跟简体名一字不差（没用到繁体字）时直接去重 | 省下来的预算留给真正不同的名字 |
| 关键词预算 10（`search.max_keyword_variants`） | 结果不够就继续换写法；凑够 5 条立刻收手 | 实测有番剧正确罗马字排在第 5 位，旧预算 4 直接把它截掉了 |
| **记住哪个关键词真管用** | `data/keyword_stats.json` 记录每个关键词在每站的命中数，下次排到候选表最前，并进缓存键 | 规则猜不准哪个写法有用，实测一次就学会了 —— 详见下面「关键词是怎么选出来、又怎么记住的」 |

### 关键词是怎么选出来、又怎么记住的

用户实测：**「黑暗召唤师在地下恋爱中」只搜到 1 条**。Bangumi 给的 6 个名字里，
`Dark Samon atodekiteiru`（机器生拼）和 `Dark Summoner to Dekiteiru`（人工修正的真罗马字）
长得都像罗马字，而管用的那个排在候选表第 5 位，被「每站只试 4 个关键词」的上限截断了。

**光靠规则猜哪个写法对是猜不准的**，所以改成「规则排序 + 多试几个 + 记住实测结果」三层：

| 层 | 做法 |
|---|---|
| ① 排序 | `looks_like_romaji()`：**独立成词的日语助词**（to/no/ga/ni/wa/kara/chan…）或日语特有音节（shi/tsu/kya…）才算罗马字 —— `Dark Summoner to Dekiteiru` 里 `to` 独立成词 ✓，`Dark Samon atodekiteiru` 把 `to` 吞进 `atode…` ✗，于是真罗马字排到英文组第一 |
| ② 预算 | 每站最多试 10 个写法（配置 v3 自动把旧的 4 迁移成 10）；候选**分层展开**保证每个不同名字都轮到一次；凑够 5 条就早停，热门番仍然只打 3~4 次请求 |
| ③ 学习 | `core/keywords.py` 把「站点 + 关键词 + 命中条数」记进 `data/keyword_stats.json`；下次搜同一部番时**搜到过资源的关键词排最前**（按命中数从高到低）。学习结果的变化会写进搜索缓存键（`…\|lk=<指纹>`），旧缓存自动失效，重搜一次后就稳定命中缓存 |

现场实测（subject 630160）：

```
修复前：命中 1 条    只用到 黑暗召唤师在地下恋爱中 / 黑暗召唤师在地下戀愛中 / Dark Samon atodekiteiru / Dark Samonatodekiteiru
修复后：命中 21 条   kisssub → Dark Summoner to Dekiteiru / nyaa → Dark Summoner to Dekiteiru / dmhy → Dark Summoner to Dekiteiru …
学习记录：{"Dark Summoner to Dekiteiru": 20 条（dmhy 2 + nyaa 18），"黑暗召唤师在地下恋爱中": 1 条}
第二次搜索：这条关键词已是各站第一位；第三次搜索直接命中缓存
```

季数不再进关键词之后，**必须自己认季**：搜索关键词不带季数，结果里会混进同一系列其它季的资源
（用户实测：订阅进度出现「49 / 12 集」）。处理分三层：
1. `api_search` 直接**不返回**其它季的资源（`util.in_current_season`），弹窗里写明「已隐藏 N 条其它季资源」；
2. `watcher._new_candidates()` 同样只认本季（明确写着别的季、或集号早于本季起点的一律排除）；
3. 订阅里记的集号统一换算成本季编号（`_probe/fix_episode_numbers.py --apply` 可一次性修正老数据）。

### 可选依赖：aniparse（集数解析更准）

集数默认用自带正则解析；如果装了 [aniparse](https://pypi.org/project/aniparse/)（参考项目
`anime-server-autowidth-2.5` 用的同一个「按概率评分」的解析器），会**优先用它**，正则只做兜底。
它是纯 Python 的可选依赖，没装也不影响运行。

```powershell
python -m pip install aniparse
```

注意：本机 pip 走代理时容易报 `SSL: UNEXPECTED_EOF_WHILE_READING`（包其实在 PyPI 上，
是 TLS 握手被代理打断）。遇到就下载 wheel 再本地装：

```powershell
python -c "import json,urllib.request as u;m=json.load(u.urlopen('https://pypi.org/pypi/aniparse/json'));w=[x for x in m['urls'] if x['packagetype']=='bdist_wheel'][0];print(w['url'])"
# 用浏览器/下载工具把上面的 url 存成 aniparse-2.0.0-py3-none-any.whl，然后：
python -m pip install .\aniparse-2.0.0-py3-none-any.whl
```

### 集数识别与「系列连续编号」换算

| 场景 | 处理 |
|---|---|
| `[ANi] Season 2 - 171 …` | 季数标记里的数字**不是**集号（踩过：被识别成第 2 集），按 `- 171` 取 171 |
| `[SubsPlease] … - 171 (480p) [E6AB6CBC].mkv` | 种子名里的 `E6AB6CBC` 不是集号（踩过：被识别成第 6 集） |
| `S02E05` / `第2季 第5话` / `[02]` / `[01-12]` | 正常解析（季数标记先抹掉再解析，`S02E05` 不受影响） |
| `(Part 2: YOROSHIKU Girl)` | 「Part N / Pt.N」是**分段标记，不是集号**（踩过：ToonsHub 的剧场版 Part 2 显示成「第 2 集」） |
| `Show - 12 END` | `END / FIN` 是**最终话**，不是合集（踩过：按子串判成合集 → 自动追番永远漏掉最后一集） |
| 发布组沿用**系列连续编号** | 药屋第三季（12 话）标题里是 49~60 → 界面按本季显示 **1~12**（`episode_offset`）；黑色五叶草第二季是 171 → 第 1 集；大魔王第二季是 13/14 → 第 1/2 集 |
| **手动下载也换算集号** | 资源列表里的「下载」/「补下载单集」以前记的是**标题原始编号**（药屋第三季记成 50、冰之城墙第二季记成 15），进度会出现「50 / 12 集」；现在统一按订阅的偏移量换算成本季集号，历史里另存 `episode_absolute` |
| 进度自愈 | 每次检查订阅时，若 `last_episode` 大于总话数（老数据 / 偏移量随可见资源漂移），用「当前偏移量或订阅里存过的偏移量」换算回 1..总话数（`watcher._normalize_last_episode`） |
| **第二季又从第 1 集重新编号** | Bangumi 起点仍是 1，上一季的第 12 集和本季的第 12 集**撞号**。现在按 Bangumi 关联的「前传」章节表拿上一季上界（`prev_end_ep`）：标题没写季、集号 ≤ 上界的判定为**上一季**丢掉；集号 > 上界的按顺延编号换算（`rules.filter_items(prev_end=…)`）。拿不到上一季范围时退回旧规则（不筛），不乱杀 |
| **水位线被上一季顶高** | 撞号时误下过一集，`last_episode` 会被顶到上一季上界，之后本季同号集全被「不往回下载」挡住（用户报的「搜索到 N 条，无更新」）。现在有证据才降（`watcher._fix_poisoned_watermark`）：水位线那一集的记录必须来自上一季，降到其余本季记录的最大集号；`history` 里找不到证据则不动，避免重复下载 |

本季起点由 `util.resolve_episode_offset()` 判断，三条规则按可靠程度依次尝试，都判不出来就**不换算**（也就不用季过滤，宁可不筛）：

1. **发布时间**（最可靠）：本季开播（Bangumi `date`）前 7 天之后发布的资源才是本季的。
   药屋第三季开播 2026-10-02，49~ 才是本季；大魔王第二季电视开播 10-03，但先行配信的 13（=本季第 1 集）09-27 就发了，所以放宽一周。
2. **标题里的季数标记**：黑色五叶草第二季的结果混着第 1 季（20/40/72…）和本季（171…），只有带「Season 2 / 2nd Season」的那批属于本季。
3. **超过本季话数的集号是否连续**：只有一批连续编号时的兜底判断（跨度超过本季长度就放弃）。

换算只在**显示与订阅记账**层：`/api/search` 返回 `episode`（本季编号）+ `episode_absolute`（标题里的编号，鼠标停在「集数」上能看到）；
`watcher` 记账时同样换算成本季编号，所以订阅卡片显示的是「第 2 / 12 集」而不是「14 / 12 集」。

### 「合集 / 剧场版」是怎么判的（改 `util._BATCH_RE` 前先看这里）

资源列表的「含合集」开关只影响**显示**；自动追番则一律跳过合集（避免重复拉全季）。判定顺序：

| 顺序 | 依据 | 例 |
|---|---|---|
| ① | **动漫花园的分类列**（最权威） | `季度全集` → 合集。Nyaa / 爱恋**没有这个概念**：Nyaa 只有 `Anime - English-translated` 这类语言/来源分类，爱恋只有 `动画` / `Raw` |
| ② | 标题里的集号范围 | `[01-12]`、`第01-12话`、`S01 \| 01-12`（不带方括号也认）→ 合集 |
| ③ | 标题里明确写了打包 | `合集` / `全集` / `Batch` / `Complete` → 合集 |
| ④ | **剧场版** | `[Movie]` / `剧场版` → 标成 `is_movie`（集数列显示「剧场版」），**不算合集、不隐藏、不影响下载** |
| ⑤ | **`END` / `FIN`** | `Show - 12 END` 是**最终话**，按第 12 集处理，不算合集 |

踩过的坑（都已修）：`[Movie]` 曾被当成合集，弹窗里 4 条剧场版被「含合集」藏掉；
`end` 子串会命中 `Weekend`、`fin` 命中 `Final`，把正常单集判成合集；
`Show - 12 END` 判成合集后自动追番**永远下不到最后一集**；
`(Part 2: …)` 曾被当成第 2 集。

### 局域网访问（手机 / 平板 / 另一台电脑）

1. 「设置 → 服务」把 **允许局域网访问** 打开（等价于 `data/config.json` 里 `"server": {"host": "0.0.0.0", "allow_lan": true}`），保存。
2. **重启服务**（AlwaysUp：`-restart "Anime Auto Downloader"` 或界面点 Restart；手工场景才是关掉后重新双击 `start.bat`。`allow_lan` 这类监听项只有重启才重新绑定）。
3. 重启后「设置 → 服务」里会直接列出可用地址，例如：

   ```
   局域网地址（同一 Wi-Fi 下用手机/平板打开）： http://192.168.1.100:7788/
   （如果打不开，检查 Windows 防火墙是否放行、或这台电脑的 IP 是否变了）
   ```

   启动日志里也会打印同样的列表。地址来源是 `util.lan_ipv4_addresses()`：拿本机所有 IPv4，
   过滤掉别人访问不到的回环（`127.*`）、链路本地（`169.254.*`）和代理软件的 fake-IP 段（`198.18/15`），
   再按 `192.168.*` → `10.*` → `172.16~31.*` → 其它排序，家用网最常见的排最前。
4. 连不上时按顺序查：
   - 手机和电脑是不是**同一个** Wi-Fi / 网段（公司网、访客网常常互相隔离）；
   - Windows 防火墙：本机 `netsh advfirewall show allprofiles state`，公网配置文件关着就不会挡；
     开着的话需要放行 TCP 7788（`netsh advfirewall firewall add rule name="自动下载番剧 7788" dir=in action=allow protocol=TCP localport=7788`，要管理员）；
   - 电脑的 IP 变了（DHCP）——换成设置页刷新出来的新地址。

> ⚠️ 这个页面**没有密码**：同一局域网里的任何设备打开它都能加订阅、删任务、删本地文件，也能在设置页看到 Bangumi Token。
> 只在信任的家庭网络里开；如果想更保险，说一声，我可以加一个访问密码（打开页面先输一次，之后记住）。

### 更新时刻（北京时间，精确到分钟）

**Bangumi 官方接口给不了"几点几分"**：`/v0/subjects/{id}` 只有 `date`（首播日期）与 infobox 里的
「放送星期 / 播放电视台」，`/v0/episodes` 的 `airdate` 也只有 `YYYY-MM-DD`（实测见 `_probe/t_airtime.py`）。

所以用社区维护的 **bangumi-data**（npm 包 `dist/data.json`，约 8900 条 / 7.5 MB）：

| 字段 | 用途 |
|---|---|
| `begin` | 放送时刻（UTC ISO，精确到分钟）→ **+8 小时 = 北京时间** |
| `broadcast` | RFC5545 重复区间（`R/2026-10-04T16:20:00.000Z/P7D` = 每周一集）→ 往后推算出「下一次」 |
| `sites` | 各站 ID 映射（bangumi / aniList / mal …），AniList 的 `airingAt` 时间戳可作独立交叉验证 |

落地方式（`app/core/airtimes.py`）：

1. 下载整份数据 → 压成精简索引（只留 begin/end/周期/站点映射）→ 存 `data/airtimes.json`（约 1.9 MB / 8840 部番）
2. **每天刷新一次**（`airtime.refresh_hours`，默认 24）：服务启动时后台刷、之后任何一次查询发现过期也后台刷；
   **永远不阻塞请求**，下载失败就继续用旧数据（新番收录本来就滞后，宁可用旧数据也别报错）
3. 接口把 `airtime` 挂在 `/api/bangumi/collections` 与 `/api/subscriptions` 上；
   **电视台**取自 Bangumi infobox 的「播放电视台」（bangumi-data 里没这个字段，没收录就写「Bangumi 未收录」）

**「已完结」怎么判**（用户要求：完结的番别显示编造的更新时间）：

| 判据 | 说明 |
|---|---|
| ① bangumi-data 的 `end` | 有值且已经过去 → 已完结 |
| ② 首播 + 周期 × 总话数 | 最后一集 = 首播 + 周期×(总话数−1)，再宽限 1 天 → 之后算已完结（总话数取自 Bangumi） |
| ③ 判不出来就不判 | 没有 `end`、又不知道总话数时，照常显示下一次更新（宁可不判也不误报） |

实测：你「在看」里 35 部 → 15 部在播（显示下次更新）+ 20 部已完结（显示「已完结」+ 最后一集时间）。
列表页「只看在播/未完结」默认**不勾选**，所以 35 部全都在页面上；勾上才会把已完结的藏起来。

实测（北京时间）：

| 番剧 | 首播 | 下次更新 | 日本时间 |
|---|---|---|---|
| 药屋少女的呢喃 第三季 | 10-02 22:00 周五 | 10-16 22:00 | 10-16 23:00 |
| 黑暗召唤师在地下恋爱中 | 10-05 00:20 周一 | 10-12 00:20（AniList 同） | 10-12 01:20 |
| 转生就是剑 第二季 | 10-07 23:00 周三 | 10-14 23:00 | 10-15 00:00 |

> ⚠️ 这是**日本电视台播出时刻**，不是资源出现时刻：字幕组通常晚 10 分钟 ~ 几小时（有的隔天）。
> 想让"出了就下"更及时，可以在播出时刻后加密检查（本次没有改追番节奏，只做了展示）。

### 缓存与自动更新是怎么工作的

```
第一次拉取在看（约 9 秒，36 部）
   └─ 顺带后台预热：逐部搜索三站资源并落盘（进度显示在 Token 面板下方）
再次拉取在看
   └─ 15 分钟内：直接读缓存（0.0 秒）
   └─ 超过 15 分钟：先用旧数据显示，同时后台线程去 Bangumi 拉最新并写回
点开某部番剧
   └─ 命中预热缓存：0.01 秒显示（搜索状态处标注「来自缓存 · N 分钟前」）
   └─ 点「手动搜索」：强制重新联网（约 4~26 秒，取决于站点响应）；
      搜索框里填了词就只按这个词搜，留空＝按番剧名/别名搜
换 token 时
   └─ 缓存键包含 token 指纹，自动失效，不会把上一个号的数据当自己的
```

设置页有「资源缓存」面板：可立即预热全部番剧、停止预热、清理 `search:` 前缀缓存。
相关配置在 `data/config.json` 的 `cache` 段（`collections_ttl_minutes` / `search_ttl_minutes` /
`auto_search_on_fetch` / `auto_search_concurrency`）。


---

## 三、目录结构

```
自动下载番剧/
├─ start.bat                  双击启动（无窗口后台）
├─ start-debug.bat            带日志窗口启动
├─ stop.bat                   结束进程
├─ setup.bat                  重装系统后的一步配置
├─ install-autostart.bat      注册开机自启动
├─ uninstall-autostart.bat    取消开机自启动
├─ app/
│  ├─ main.py                 启动入口
│  ├─ core/
│  │  ├─ config.py            配置读写（data/config.json）
│  │  ├─ http.py              HTTP 客户端（分用途代理、Cookie 会话、重试）
│  │  ├─ htmlx.py             极简 HTML 解析器（标准库封装）
│  │  ├─ bangumi.py           Bangumi API + 多语言别名
│  │  ├─ qbittorrent.py       qBittorrent WebUI API（不走代理）
│  │  ├─ subs.py              订阅存储
│  │  ├─ watcher.py           自动追番引擎
│  │  └─ logger.py            日志
│  ├─ sources/
│  │  ├─ base.py              Resource 结构与过滤/排序
│  │  ├─ dmhy.py              动漫花园适配器
│  │  ├─ kisssub.py           爱恋动漫适配器（含访客验证处理）
│  │  ├─ nyaa.py              Nyaa 适配器
│  │  ├─ romaji.py            假名 → 罗马字
│  │  └─ engine.py            搜索调度与字幕组汇总
│  └─ web/                    前端（原生 HTML/CSS/JS，无构建步骤）
├─ data/                      运行数据（配置、订阅、日志、封面缓存）
└─ tests/                     单元测试
```

---

## 四、配置项（`data/config.json`）

配置页保存后写入该文件；重装系统时把这个文件（或 `data\config.example.json` 复制改名）带走即可。

```jsonc
{
  "bangumi_token": "",                  // Bangumi Access Token
  "server":  { "host": "127.0.0.1", "port": 7788, "allow_lan": false, "open_browser_on_start": true },
  "proxy":   { "enabled": false, "url": "http://127.0.0.1:7890",
               "for_bangumi": true, "for_sources": true },   // 不代理 qBittorrent
  "qbittorrent": { "base_url": "http://127.0.0.1:8080", "username": "admin", "password": "",
                   "category": "Bangumi", "tags": "自动追番", "create_subfolder": true, "start_paused": false },
  "sources": [                            // 数组顺序即优先级（priority 1 最高）
    { "id": "dmhy",    "name": "动漫花园", "enabled": true, "base": "https://share.dmhy.org",  "priority": 1 },
    { "id": "kisssub", "name": "爱恋动漫", "enabled": true, "base": "https://www.kisssub.org",  "priority": 2 },
    { "id": "nyaa",    "name": "Nyaa",     "enabled": true, "base": "https://nyaa.si",         "priority": 3 }
  ],
  "download": { "root": "D:\\Anime", "folder_mode": "name_cn", "preferred_resolution": "1080p",
                "min_seeders": 0, "exclude_batch_on_subscribe": true },
  "subscription": { "enabled": true, "interval_minutes": 30, "initial_mode": "latest",
                    "max_episodes_per_round": 3, "search_group_first": true },
  "search": { "max_keyword_variants": 4, "per_source_limit": 100, "timeout_seconds": 20 }
}
```

### 加入订阅时的「首次下载」策略

| 取值 | 行为 |
|---|---|
| `latest` | 只下载当前最新一集，之后追新 |
| `all` | 补齐已播出的剧集（每轮最多 `max_episodes_per_round` 集） |
| `none` | 不补旧，把当前最高集数记为基线，只下载之后的新集 |

---

## 五、开机自启动（AlwaysUp 托管）

本项目的部署形态是「一个本机 Web 服务 + 少量后台线程」，托管给 AlwaysUp 后是一个 Windows 服务：
开机即启动（**不用登录**）、进程退出后自动拉起、启停都在 AlwaysUp 界面里点。

### 5.1 在 AlwaysUp 里添加（只有 General 页要填）

| 页签 | 字段 | 填什么 |
| --- | --- | --- |
| General | Name | `Anime Auto Downloader`（服务名会变成 `… (managed by AlwaysUpService)`） |
| General | Application | `python.exe` 的**绝对路径**（控制台版，别填 `pythonw.exe`） |
| General | Arguments | `-m app.main --no-browser` |
| General | **Start in directory** | **部署目录**（项目根，即 `app\` 的上一级） |
| General | Start the application | `Automatically, when the system boots` |
| Logon | —— | 保持默认（Local System Account，不勾「用指定账户」） |
| Restart | —— | 勾 `When the application stops, restart it immediately` |
| Extras | Capture output to this log file | 勾上，路径填 `部署目录\data\alwaysup.out` |

两个必须注意的点：

- **Start in directory 一定要填项目根**：`python -m app.main` 靠当前目录找包，留空会报 `No module named app`。
- **用 `python.exe` 而不是 `pythonw.exe`**：服务本来就没有桌面窗口，只有控制台版能让 AlwaysUp 把
  stdout/stderr 落到日志文件；用 `pythonw` 时启动期报错一行都留不下。

### 5.2 平时的启停

```powershell
# 路径换成你机器上的 AlwaysUp.exe
& "C:\Program Files\AlwaysUp\AlwaysUp.exe" -start   "Anime Auto Downloader"
& "C:\Program Files\AlwaysUp\AlwaysUp.exe" -stop    "Anime Auto Downloader"
& "C:\Program Files\AlwaysUp\AlwaysUp.exe" -restart "Anime Auto Downloader"
```

等价做法：`net start "Anime Auto Downloader (managed by AlwaysUpService)"` / `net stop …`，
或者在 AlwaysUp 主窗口选中条目点 Start / Stop / Restart。

> **`stop.bat` 不再是日常停止手段**：它按命令行杀掉 `app.main` 进程，而 AlwaysUp 勾了
> 「退出后立即重启」，会马上把服务再拉起来。停止服务用上面三条之一。

### 5.3 升级代码

改完 `app/` → 把改动文件复制到部署目录的 `app/` → `-restart "Anime Auto Downloader"`。
**别用 `start.bat`**：它会在 AlwaysUp 之外再起一份实例，端口被迫顺延到 7789，
两份进程同时写 `data/`（订阅 / 待下载队列 / 日志互相覆盖）。

### 5.4 没有 AlwaysUp 的机器

```
install-autostart.bat      # 注册登录时自动启动（任务计划 AnimeAutoDownloader）
uninstall-autostart.bat    # 取消
```

原理：`schtasks` 注册登录触发任务，命令为 `pythonw.exe -m app.main --no-browser`。
**两个方案二选一**，同时启用会在登录后再起一份实例。

---

## 六、重装系统后的快速配置

```
1. 安装 Python 3.10+（勾选 Add python.exe to PATH）
2. 把整个项目目录复制回原位置（或在原盘保留）
3. 双击 setup.bat    -> 生成 data\config.json（用 AlwaysUp 托管的，这里问「是否注册开机自启」时答 N，见第五节）
4. 编辑 data\config.json（或打开网页设置页）：
     - bangumi_token: 你的 Token
     - qbittorrent.base_url: 你的 qBittorrent WebUI 地址与端口
     - download.root: 下载根目录
5. 双击 start.bat 验证，然后交给 AlwaysUp（第五节）
```

> qBittorrent 端只要保持「WebUI 已启用 + 本机免密（或填对用户名密码）」即可；
> 本工具不会修改你的 qBittorrent 配置，也不会代理它的流量。

---

## 七、后台占用优化

- 整个服务是**单进程 + 少量短生命周期线程**：Web 服务线程按需创建，追番检查每个站点并发 1 个请求
- 空闲时后台线程每 30 秒才醒一次做时间判断，不做任何网络请求
- 追番检查默认 30 分钟一轮，只对**已订阅**的番剧发请求；每个站点每部番最多 3~4 个关键词
- 封面图代理后落盘缓存（`data/covers/`），浏览器不再重复联网
- 日志自动滚动，单个文件上限 2 MB，最多保留 3 个备份
- **不代理 qBittorrent**，也不参与它的任何下载流量

---

## 八、常见问题

**qBittorrent 连不上**
检查设置页的 WebUI 地址与端口是否与 qBittorrent「选项 → WebUI」一致；点「测试连接」看具体错误。
本机访问通常免密；如果开启了「对本地主机跳过身份验证」的反向设置，请在设置页填用户名密码。

**爱恋动漫搜不到**
该站有「访客验证」反爬页，程序会自动完成一次验证并复用 Cookie。若偶发失败，等下一次检查即可（会自动重试）。

**Nyaa 搜不到中文名**
Nyaa 以罗马字/英文标题为主，程序会优先用英文名与假名转罗马字搜索；如果这部番在 Nyaa 上确实没有资源，属正常。

**字幕组列表里没有我想要的组**
字幕组来自真实搜索结果，只有这部番在该站点被该组发布过才会出现。可以先在资源列表里看看该组的命名，或把「限定字幕组」留空。

**下载的文件放在哪**
`<下载根目录>\<简体名>\`，可以在订阅页点「打开目录」直接跳转。qBittorrent 里分类为 `Bangumi`。

**想改端口 / 让局域网其他设备访问**
设置页可改端口，并勾选「允许局域网访问」（监听 `0.0.0.0`）。

---

## 九、开发者：测试

```bash
python -m unittest discover -s tests -t . -v     # 单元测试（274 例，离线）
python -m app.main --port 7799 --no-browser      # 指定端口的调试启动
```

单元测试会把数据目录指向临时目录（`tests/__init__.py` 里设 `ANIME_DATA_DIR`），
所以测试不会写你真实的 `data/`（订阅、配置、关键词学习记录都不动）。

`_probe/` 下是开发期的自测脚本（可直接复用做回归）：

| 脚本 | 作用 |
|---|---|
| `_probe/verify_all.py` | 一键跑完全部 6 步验证（编译/单测/离线解析/追番引擎/API 联调/端到端） |
| `_probe/t_sources3.py` | 三站点真实联网搜索与字幕组枚举 |
| `_probe/t_watcher.py` | 追番逻辑离线自测（剧集筛选/站点优先级/initial_mode 语义） |
| `_probe/t_e2e.py` | 端到端：真实加入订阅 → qBittorrent 收下任务 → 检查 → 清理（用工作区临时下载目录） |
| `_probe/t_lang.py` | 字幕语言识别 73 项：三站点真实标题写法 + 繁体标注 + 缓存补算 + 适配器签名 + 精确筛选口径 |
| `_probe/t_keyword.py` | 手动搜索（自定义关键词）接口级 17 项：隔离数据目录、真实联网、含缓存口径与订阅存储 |
| `_probe/t_manual_keyword_ui.py` | mock 页面 10 项：搜索框里的词就是联网搜索的关键词 / 点「手动搜索」必带 `force` / 留空按番剧名搜 / 「重新搜索」按钮已删 / 加入订阅存下这个词 |
| `_probe/t_romaji.py` | 罗马字生成 + 「像罗马音」判断（`Kusuriya no Hitorigoto` ✓ / `The Apothecary Diaries` ✗）
| `_probe/t_htmlx_order.py` | HTML 解析文本顺序（内联标签不能把文字挪到末尾） |
| `_probe/shoot_lang.py` | 真实页面可视化验收 22 项：语言列 / 语言筛选 / 手动搜索 + 截图（`shots/23~25`） |
| `_probe/shoot_more_results.py` | 真实页面：本季过滤 + 标题完整性（用户报「少了一大堆 / 上一季混进来」的那一屏，`shots/26`） |
| `_probe/shoot_episode.py` | 真实页面：集数换算（`[ANi] Season 2 - 171` 显示成本季第 1 集，`shots/27`） |
| `_probe/shoot_ui_batch.py` | 真实页面 32 项：表头排序 / 标题截断+悬浮提示 / 不横向溢出 / 下拉滚轮不关 / 本季过滤 / 管理已下载 / 罗马音关键词（`shots/28~29`） |
| `_probe/shoot_lang_filter.py` | 真实页面语言筛选回归 8 项：选「简体」只剩简体（简繁被筛掉）、选「简繁/双语」只剩简繁（`shots/30`） |
| `_probe/shoot_airtime.py` | 「下次更新 / 已完结」18 项：卡片文案（不带周几·北京时间）、已完结替换文案与悬浮说明、弹窗与订阅页、与接口一致、卡片等高（`shots/35~37`） |
| `_probe/t_queue.py` | 待下载队列端到端 21 项：qB 掉线入队→重试→恢复补下载→接口增删→取消订阅清理（真实 HTTP + 假 qB） |
| `_probe/shoot_design.py` | UI 改版截图：在看 / 订阅 / 设置 / 日志 / 弹窗两页签 / 最近更新 / 浅色主题 / 800px 窄屏（mock 页面，可重复） |
| `_probe/shoot_queue.py` | 队列界面 13 项：侧栏「待下载 N 集」、卡片提示、汇总条按钮、点补下载后行消失（`shots/42~44`） |
| `_probe/shoot_sidebar.py` | 侧栏「最近更新」25 项：只列近 2 天更新过的、`第 N 集 · 时间 · 相对时间`、与接口一致、位置与点击跳转、**「更多」弹窗（最多 50 条 / 同序 / 点行跳转 / Esc 关闭）**（`shots/40~41`） |

> 上表里的截图（`_probe/shots/*.png`）含个人番剧库画面，**未随仓库发布**（已在 `.gitignore` 中排除）；
> 探针脚本本身都在 `_probe/` 里，需要时自己跑一遍即可重新生成截图。
| `_probe/t_airtimes.py` | 构建/校验 `data/airtimes.json`，打印几部番的北京时间（含期望值比对；`R/…/P7D` 周期换算） |
| `_probe/t_airtime.py` | 更新时刻**数据源调研**：Bangumi / bangumi-data / AniList / Jikan 各家到底能给到什么（含官网实测输出） |
| `_probe/shoot_bgm_link.py` | 卡片「跳 Bangumi 详情页」17 项：href/新标签/noopener/SVG 图标/右上角位置与复选框对称/点它不弹窗（`shots/33~34`） |
| `_probe/t_keyword_fix.py` | 关键词现场回归 11 项：这条番剧从 1 条变多条、学到的关键词排第一、学习结果进缓存键（`shots/32`） |
| `_probe/t_lan.py` | 局域网访问 12 项：`lan_enabled`/地址列表、真的能从局域网 IP 连上（只绑 127.0.0.1 时会失败）、监听地址、防火墙、设置页地址显示（`shots/31`） |
| `_probe/fix_episode_numbers.py` | 一次性修正订阅里记错的集号（`--apply` 才写入，改前自动备份 `subscriptions.json`） |
| `_probe/cdp_test.py` | 真实 Chrome（CDP）测量文字对齐：列共线、数字右对齐、行高一致、无溢出 |
| `_probe/cdp_ui.py` | 真实 Chrome 全流程 UI 测试 + 截图（97 项：自绘下拉 / 三态主题 / 一步订阅 / 批量订阅 / 补下载） |
| `_probe/cdp_forms.py` | 表单一致性量测（控件高度、字号、圆角、label 基线、列宽） |
| `_probe/diag_radius.py` | 扫描全页「直角元素」与间距，防止 UI 规范回退 |
| `_probe/t_cache.py` | 缓存与预热端到端（含「带字幕组的搜索不能命中全量缓存」回归） |
| `_probe/make_fixture.py` | 由 `index.html` + mock 数据生成 UI 测试页（`?mock` 模式）；改完 HTML 记得重跑一次 |

### 实测结论（本机环境）

- Bangumi：token 校验通过，读取到 36 部「在看」，含视觉图与多语言别名
- 三站点：动漫花园 / 爱恋动漫 / Nyaa 均能搜索并解析出字幕组、分辨率、大小、做种、磁力
- 字幕组：动漫花园原生 `team_id` 精确过滤；跨站字幕组按「繁简转换 + 后缀归一 + 前缀相似」匹配
  （如「天月動漫&發佈組」与「天月动漫」视为同一组）
- qBittorrent：添加的任务分类为 `Bangumi`、标签为 `自动追番`、保存路径为 `<下载根目录>\<简体名>`
- UI：真实 Chrome 测量下，表格每列左边缘与数字列右边缘偏差均为 0px，行高一致，无横向溢出

### UI 规范（改样式时请遵守）

| 项目 | 取值 |
|---|---|
| 控件高度 | 输入框 / 下拉 / 面板按钮统一 **40px**；表格行内按钮 32px；大按钮 46px |
| 圆角 | 控件 10px、卡片与面板 16px、弹窗 22px、胶囊（badge/chip/文件夹）999px |
| 表单栅格 | `.form-grid`（2 列）+ `.form-cell`（label 20px / 控件 / 提示），行间距 20px、标签到控件 12px |
| 字号 | 面板标题 15px、控件与按钮 13.5px、表单 label 12px、提示 11.5px |
| 数字对齐 | 一律 `class="num"`（等宽数字 + 右对齐） |
| 主题 | 三态：`html[data-theme]` 为生效主题，`html[data-theme-mode]` 为用户模式（auto/dark/light），两套颜色变量必须一一对应 |
| 下拉框 | 由 `app/web/ui.js` 自绘（原生弹层无法设圆角）；原生 `select` 仍留在 DOM 作真值来源，新增 select 会被自动接管 |

> 注意 1：写输入框选择器时用 `input:not([type="checkbox"])...` 而不是 `input[type="text"]` ——
> 没有 `type` 属性的 `<input>` 匹配不到属性选择器，会导致同表单里控件高度不一致（踩过这个坑）。
>
> 注意 2：自绘下拉**不要**按可见性做接管门槛。曾经的实现是「隐藏视图里的 select 不接管，
> 靠重试等它出现」，结果是用户十秒后才打开弹窗时，里面的下拉又变回原生样式（已修：隐藏也先建好）。
>
> 注意 3：`select.value = x` 不会触发 `change`，自绘文案会停在旧值。用 app.js 的 `setSelectValue()`
> 而不是直接赋值。
>
> 注意 4：`/api/search` 的缓存键包含「是否限定字幕组」。限定字幕组与不限定是两份不同的缓存，
> 否则限定某组时会命中全量缓存、显示别的组的资源（踩过这个坑）。
> 手动搜索关键词同样进缓存键（`...|kw=<词>`），不同关键词互不串味；而且关键词口径**只认自己的缓存**，
> 没有就联网，绝不回退别名口径的缓存（`server._pick_search_cache`，回归：`tests/test_cache_pick.py`）。
>
> 注意 5：**改默认值不等于生效**。`config.load()` 是 `_deep_merge(DEFAULT_CONFIG, raw)`，
> 已存在的持久化值会覆盖新默认值 —— 所以把默认从 true 改成 false 对老机器无效。
> 这类「行为性默认值」的变更必须走 `config._migrate()` 迁移（按 `version` 号一次性纠正），
> 例：`qbittorrent.create_subfolder` 从 true 改 false 就是这样落地的。
>
> 注意 6：**改了资源解析/识别规则，要同时让旧搜索缓存失效**。搜索缓存是「上一版程序」算好的结果，
> 直接复用会让用户一直看到旧字段（踩过：新增「字幕语言」后旧 payload 里没有 `lang`，
> 界面上全显示「未标注」；修好 Nyaa 解析后缓存里又缺 Nyaa 结果）。
> 现在 `warmup.SEARCH_SCHEMA` 是「解析相关源码的内容指纹」，改了 `sources/*.py`、`core/util.py`、
> `core/htmlx.py` 就自动作废重搜；读缓存时还会用 `base.normalize_items()` 重算一遍派生字段兜底。
>
> 注意 7：`engine.search_by_subject()` 统一用 `adapter.search(kw, group=…, page=…, lang=…)` 调站点，
> **每个适配器的 `search()` 都必须能接住这些关键字参数**。曾经 `NyaaAdapter.search()` 少了 `lang`，
> `TypeError` 被上层吞掉 → Nyaa 整站静默返回空结果，界面上只写一句「失败」。
> `_probe/t_lang.py` 第 7 节会用 `inspect.signature().bind()` 检查每个站点的签名。
>
> 注意 8：站点限流（HTTP 429）不能秒级重试。爱恋动漫在大批量预热时会返回 429，
> 现在按 `Retry-After` 退避（没有该头就等 3s×次数），并给该站点记 60 秒冷却，
> 冷却期内直接快速失败（报错写清楚还剩多少秒），不会把重试风暴打进站点。
>
> 注意 9：`htmlx.Node.text` 必须**按文档顺序**拼接文本（文本与子元素交错）。
> 以前的实现是「本节点所有文本 + 子节点文本」，于是动漫花园把命中关键词用
> `<span class="keyword">` 包起来时，标题会被拼成「[组] ！/ 其它名 - 14**关键词**」——
> 关键词跑到末尾、中段少一块（用户一眼就能看出标题不对）。回归：`_probe/t_htmlx_order.py`。
>
> 注意 10：**订阅选了字幕组，自动追番就必须真的只用这个组**。站点搜索是模糊匹配，
> 搜「[ANi] 番名」时 Nyaa 会把 AnoZu / ToonsHub / SubsPlease 等组的结果一起带回来；
> 早期版本只在**搜索词**里带组名、**候选列表完全不过滤**，于是选 ANi 却下到了 [AnoZu] 的第 3 集
> （用户报的）。现在 `watcher._new_candidates` 会用 `engine._group_match()` 再核对一次。
> 同时修掉了组名匹配的误判：旧规则拿「较短名字的前 2 个字符」做包含判断，
> `ani`[:2] = `an` 正好出现在 `anozu` 里 → 两个不同的组被判成同一个。现在 ASCII 名之间
> 只认「相等 / 去后缀相等 / ≥4 字符的包含」，前缀相似只对中日文名生效。
> 回归：`tests/test_engine.py::TestNewCandidates::test_group_filter_only_keeps_chosen_group`。
>
> 注意 11：**qBittorrent 没开时，下载失败的资源必须存下来**（用户报：番剧更新时 qB 没开，
> 之后再打开也不会补）。为什么不能只靠「下一轮重新搜」：
> ① 站点搜索结果按做种数/时间排，几小时后同一集可能已经掉出第一页，搜不回来就永远补不上；
> ② 追番每 30 分钟才跑一轮，用户开着 qB 也要等半小时；
> ③ 站点抖动时（dmhy 500 / SSL 超时）那一轮连搜索结果都拿不到，更别说下载。
> 现在 `watcher.check_subscription` 下载失败就把资源（**含 magnet**）写进 `data/pending.json`
> （`app/core/pending.py`，原子写、去重、上限 200 条、7 天过期），
> 后台巡检线程 `anime-pending` 每 `queue.retry_seconds`（默认 60 秒）探一次 qBittorrent，
> 连上了就按加入顺序补下载（每次最多 `queue.max_per_flush` 条），成功一条删一条；
> 每轮追番开始时也会顺手补一次。界面：侧栏 `待下载 N 集`（点一下手动重试）、
> 订阅卡片提示、汇总条「立即补下载」按钮，补完自动消失并提示「已补下载 N 集」。
> 回归：`tests/test_pending.py`（14 例）、`_probe/t_queue.py`（端到端 21 项）。
>
> 注意 12：**「修改订阅」就是点卡片那一整套弹窗，别另做一个精简页**。它的两个页签都在
> （资源列表 + 订阅设置），默认停在资源列表，并用 `applySubscriptionFilterToFilters()` 把
> 这条订阅的字幕组 / 语言 / 分辨率预选到 `#f-*`（和「补下载单集」共用同一个函数）。
> 因此**订阅设置那一页的布局保持原样**：不要再往里塞「筛选结果」之类的预览区块
> —— 用户明确否过一次（先加过一版，按原话撤掉了，见 `STATUS.md` 的会话记录）；要看筛选后的结果就切到资源列表。
> 两个页签的主按钮在 edit 模式下都是「保存修改」，只写回设置、不带 `resource`。
> **在哪一页点保存，存的就是哪一页看到的值**：资源列表那页会先把 `#f-*` 里**用户真的改过**的项
> （`syncSubFormFromResFilters()`，与打开时的 `modal.resFilterBaseline` 比对）同步进 `#s-*` 再提交；
> 没动过的项保持订阅里的原值 —— 否则「订阅限定的项这一轮没搜到、筛选条是空白」会把设置洗掉。
> 以前这里直接提交 `#s-*` 的旧值，用户改完字幕组点保存「怎么没改成功」就是这个 bug。
> 回归：`_probe/t_edit_sub_ui.py`（40 项，含「订阅设置页结构 = 原版」和这条保存链路的守卫）。
>
> 注意 13：**季判定只能算一次，而且「重新编号的季」必须靠 Bangumi 的上一季范围区分撞号**。
> `watcher.search_for()` 里已经调过 `rules.filter_items()`（季判定+集号换算的唯一入口），
> 返回的资源 `episode` **已经是本季编号**；`watcher._new_candidates()` 必须用
> `normalized=True` 调用，否则会再减一次偏移 —— 后果是「字幕组用系列连续编号」的季
> （药屋 49、冰之城墙 15、黑五 171、凡人 177）候选永远是 0，自动追番一条都下不了，
> 界面上只显示「搜索到 N 条，无更新」（用户报过，2026-11-19 修）。
> 另一半：第二季**又从第 1 集重新编号**时（Bangumi 起点 = 1），上一季的第 12 集与本季第 12 集撞号，
> 必须用 Bangumi 关联「前传」的章节表上界（`meta.fetch_prev_season` → 缓存 `prev_end_ep`）
> 把「没写季标识、集号 ≤ 上界」的资源判为上一季。上一季范围**拿不到就不筛**（宁可不筛，不能误杀）。
> 缓存由 `meta.ensure_ranges()` 维护（7 天一刷，启动时后台补），运行期不要直接改
> `data/bangumi_meta.json` 里的 `start_ep/prev_end_ep`，让它自己刷。
> 回归：`tests/test_watcher_season.py::AutoDownloadRegressionTest`（含完整链路
> `filter_items → _new_candidates(normalized=True)`）与 `PoisonedWatermarkTest`。

---

## 许可证

**GNU General Public License v3.0（GPL-3.0-only）**，全文见 [LICENSE](LICENSE)；
数据来源、边界声明与免责见 [NOTICE.md](NOTICE.md)。

```
Copyright (C) 2026 kelstna

This program is free software: you can redistribute it and/or modify it under the
terms of the GNU General Public License as published by the Free Software Foundation,
version 3 of the License.  This program is distributed in the hope that it will be
useful, but WITHOUT ANY WARRANTY; without even the implied warranty of MERCHANTABILITY
or FITNESS FOR A PARTICULAR PURPOSE.  See the GNU General Public License for more details.
```

简单说：可以自由使用、修改、再分发（含商用），但**再分发时必须开源、保留声明、标明改动**。
第三方站点与下载内容的权利仍归各自权利人，本许可证不改变这些条款。




