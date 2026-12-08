# DualSubs YouTube Separate — 项目记忆

Surge 里的模块名是「DualSubs:YouTube Separate」（2026-11-02 起，之前叫「DualSubs:YouTube Separate (独立重构版)」）。

YouTube 双语字幕：译文在视频顶部，原文在底部。一个 Surge 模块加 4 个脚本，用 git 管理。

## 用在哪里

| 设备 | 用途 | 说明 |
|---|---|---|
| MacBook，Safari 看 www.youtube.com | **主要用途** | 走网页流程（JSON 接口 + timedtext） |
| iPhone，YouTube App | 双语字幕 | 去广告由 `../YouTubeEnhance` 负责，要去广告就两个模块都开 |
| iPhone Safari（m.youtube.com） | 可用 | 和 Mac 走同一套网页流程 |

模块没有平台限制（没有 `#!system`），Mac 和 iPhone 都会加载。Surge 配置目录在 iCloud 里，两台设备共用。

## 文件

| 文件 | 内容 |
|---|---|
| `DualSubs.YouTube.Separate.sgmodule` | 模块。`script-path` 相对 Surge 配置目录，写成 `../Modules/DualSubs/x.js` |
| `Request.js` `Response.js` `Composite.js` `Translate.js` | 在用的脚本（打包压缩过，没有源码），带本地补丁，见下文 |

## 和 YouTube Enhance 解耦（2026-11-02）

**原则：两个模块不要用 `http-response` 脚本匹配同一个接口。**
- Surge 对同一个请求只执行第一个匹配的 `http-response` 脚本，后面匹配的会被跳过。
- 以前本模块接管了 App 的 `youtubei.googleapis.com/youtubei/v1/{player,get_watch}`（proto），并用 Combo.js 把 Enhance 的去广告代码打包进来。结果两个项目互相依赖，Enhance 一更新就要重新生成 Combo。
- 现在这两条 proto 响应规则已删掉，Combo.js 和 build_combo.py 也删了（git 历史里还在）。这两个接口完全交给 Enhance 处理。
- 已在 iPhone App 实测（2026-11-02）：没有广告，双语字幕正常（"♪ 永远不会让你失望 ♪" / "♪ Never gonna let you down ♪"）。App 的双语字幕只靠 timedtext 请求重写，不需要改 player 响应。
- 剩下的 `Player.request.proto` 是 `http-request` 规则，和 Enhance 的 `http-response` 不冲突。

## 请求流程

### 网页（Mac Safari、iPhone Safari）

1. `/youtubei/v1/player` 请求（JSON）→ `Request.js`：按 `AutoCC` 设置 `autoCaptionsDefaultOn`。
2. `/youtubei/v1/player` 响应（JSON）→ `Response.js`：字幕轨设为可翻译，补全翻译语言列表，按 AutoCC 默认打开字幕。
3. `/api/timedtext` 请求 → `Request.js`：
   - 加上 `tlang`（目标语言）和 `subtype=Official`，并按视频记下目标语言（存储键 `DualSubsSeparate`）。
   - 本地补丁：命中缓存时直接返回字幕；Safari 未命中时先等 0.8 秒再查一次（Safari 每次加载会连发约 3 个字幕请求）。
4. `subtype=Official` 的响应 → `Composite.js`：拿 YouTube 官方机翻，再用 `$httpClient` 拉一份原文，合成双语字幕。
   - 本地补丁：遇到 429（YouTube 对 tlang 限流）时返回 302，跳到 `subtype=Translate`。
5. `subtype=Translate` 的响应 → `Translate.js`：用 Google Translate 翻译原文，再合成双语字幕。
6. 第 4、5 步成功后都会写缓存：存储键 `DualSubsSeparate.Cache` 是索引，`DualSubsSeparate.Cache.0..2` 存字幕正文，最多 3 个视频，30 分钟过期。

### YouTube iOS App

- App 的 timedtext 请求（UA 是 `com.google.ios.youtube`）一律改走 `subtype=Translate`，也就是始终用 Google Translate 合成双语字幕。
- `player` 请求（proto）经过 `Request.js`。`player`/`get_watch` 的响应不归本模块处理，见上文的解耦部分。

## 每个脚本的组成

每个文件 = 本地补丁（文件开头的 `__dsc*` 缓存函数）+ 重构版新逻辑 + 整份上游旧版 bundle（v1.5.11，2024/12；新逻辑处理不了的路径都交给它兜底）。重新下载上游脚本会覆盖这些本地补丁（429 回退、缓存、等待重查）。

## Surge 的坑（都实测过）

- **脚本深度限制（iOS 5.23.0）**：本地脚本离配置目录最多隔两层文件夹才会执行。`Modules/DualSubs/x.js` 能运行，`Modules/DualSubs/scripts/x.js` 不能运行，但日志照样显示"已找到脚本，响应已被脚本修改"。**本目录下不要再建子目录放脚本。** macOS 版（Surge Mac 6.11.0）没有这个限制：2026-11-02 用测试脚本实测，`Modules/DualSubs/_dt/x.js`（深一层）照样执行并返回了内容。但为了 iPhone 能用，仍然不要放子目录。
- 改完脚本，`reload` 不会重新读取脚本文件，要把模块关掉再打开，Mac 和 iPhone 各做一次。
- Surge 会识别子文件夹里所有 `.sgmodule`，同名模块会一起打开。备份的模块文件一律加 `.bak` 后缀。
- Surge 按模块文件的绝对路径记录启用状态。移动或改名模块文件后，每台设备都要重新启用一次。

## 历史

- 2026-10-25：删掉 YouTube Music 歌词翻译（4 条 browse 规则、MITM 的 `music.youtube.com`、`Types` 参数）。加上 429 回退和缓存补丁。为了和 Enhance 共存引入 Combo.js。
- 2026-11-01：`initplayback … oad=` 的 REJECT 规则和 `*.googlevideo.com` 的 MITM 拆出去，成为独立模块；2026-11-02 并入 `../YouTubeEnhance/YouTube.Enhance.Local.sgmodule`。
- 2026-11-02：脚本从 `scripts/` 移到本目录（深度限制）。和 Enhance 解耦，删除 Combo。开始用 git 管理。

## 验证结果（Mac Safari，2026-11-02）

- 模块列表：只加载「DualSubs:YouTube Separate」；YouTube Enhance 因限定 iOS 不出现在 Mac 的列表里（`#!requirement=SYSTEM = 'iOS'` 和后来改用的 `#!system=ios` 都实测过），旧的 initplayback 模块也已消失。
- `www.youtube.com/youtubei/v1/player`：`Player.request.json` 和 `Player.response.json` 都命中，显示 "Response is modified by script"。
- `/api/timedtext`：`TimedText.request` 命中。生成的字幕写进缓存 `DualSubsSeparate.Cache.0`（en → ZH-HANS，Official，Position=Separate），英文句和中文句交替，是双语字幕。后续请求直接返回缓存（响应头 `X-DualSubs-Cache: HIT`）。
- Mac 当时显示器关着，没有看画面，只确认了 Safari 收到的字幕数据。
- Mac 上启用的内置模块「Disable HTTP Engine」不影响 MITM 和脚本。

## 验证方法（iPhone）

- iCTRL：`ictrl.sh call open_url '{"url":"youtube://www.youtube.com/watch?v=dQw4w9WgXcQ&t=30"}'`，再用 `page_source` 过滤 `id.ui.video_caption`，看到两行（中文和原文）就说明字幕正常。
- Surge HTTP API（`127.0.0.1:6171`，key 在 `Profiles/Template.dconf` 的 `http-api`）：用 `/v1/requests/recent` 查看每个请求命中了哪个脚本；用 `/v1/modules` 开关模块。
