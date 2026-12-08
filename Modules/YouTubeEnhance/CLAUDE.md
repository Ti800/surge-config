# YouTube Enhance（本地版）— 项目记忆

Surge 里的模块名是「YouTube Enhance」，和上游同名（2026-11-02 起，之前叫「YouTube Enhance (Local)」）。

iPhone 上 YouTube App 的去广告模块（同时提供后台播放、画中画、自动高清等功能）。上游是 gholts/surge（基于 Maasea 的代码，Apache-2.0），现在下载到本地维护，用 git 管理。

## 用在哪里

**只在 iOS 上用。** 只有一个模块，靠 `#!system=ios` 限定平台（上游写的是 `#!requirement=SYSTEM = 'iOS'`，效果一样）。Surge 配置目录在 iCloud 里，Mac 也能看到这些文件，但不会加载这个模块。Mac Safari 只需要双语字幕（`../DualSubs`）。

## 文件

| 文件 | 内容 |
|---|---|
| `YouTube.Enhance.Local.sgmodule` | 模块「YouTube Enhance」，iOS 去广告全部规则都在这里 |
| `key.js` `request.js` `response.js` `ump.js` | 在用的 4 个脚本，和上游完全一样，没有改过 |
| `upstream/` | 上游原件：4 个 js，`youtube-enhance.sgmodule.bak`（加 `.bak` 是为了不让 Surge 当成模块加载），`COMMIT`（当前同步到的 commit） |
| `update.py` | 检查和同步上游 |

## 相对上游的改动（仅限 sgmodule）

1. `#!name` 和上游相同；删掉了上游的 `#!category=gholts`；平台限制 `#!requirement=SYSTEM = 'iOS'` 改写成 `#!system=ios`。
2. `script-path` 从 GitHub 远程地址改为 `../Modules/YouTubeEnhance/*.js`。
3. 追加 `[Rule]` 段，只有一条 `URL-REGEX … initplayback(\?.*oad=.+)$ → REJECT-TINYGIF`。它来自原来单独的 `YouTube.iOS.sgmodule`（2026-11-01 从 DualSubs 拆出，2026-11-02 并入本模块后删除）。
   - 2026-11-02 实测：关掉这条规则，只靠上游的 `ump.js` 处理 initplayback，5 个视频都没有广告，说明它不是必需的，留着只是多一层保险。
   - 所需的 MITM `*.googlevideo.com` 上游已经包含。

其余规则正则、参数、MITM 都和上游一样。可以这样对比：`diff upstream/youtube-enhance.sgmodule.bak YouTube.Enhance.Local.sgmodule`。

## 和 DualSubs 解耦（2026-11-02）

- Surge 对同一个请求只执行第一个匹配的 `http-response` 脚本。
- 本模块独占 `youtubei.googleapis.com/youtubei/v1/{player,get_watch,browse,next,…}` 的响应。DualSubs 不再用 `http-response` 规则匹配这些接口，Combo 方案已废弃。
- 两个模块可以单独开关：关掉 DualSubs 不会让广告回来，关掉本模块也不会影响字幕。
- 以后改规则时，不要让两个项目的 `http-response` 匹配同一个接口。

## 更新上游

```
python3 update.py          # 只检查有没有更新
python3 update.py --apply  # 写入本目录的 js 和 upstream/，并更新 COMMIT
git diff && git commit -am "sync upstream <sha>"
```
- 写入后，在 iPhone 的 Surge 里把模块关掉再打开。`reload` 不会重新读取脚本文件。
- 上游的 sgmodule 有变化时，脚本只提示，并把新版存为 `upstream/youtube-enhance.sgmodule.bak.new`，需要手动合并。合并时保留上面列出的本地改动。

## Surge 的坑（都实测过）

- **脚本深度限制（iOS 5.23.0）**：本地脚本离配置目录最多隔两层文件夹才会执行。`Modules/YouTubeEnhance/x.js` 能运行，再深一层就不运行，但日志照样显示"已找到脚本"。**本目录下不要再建子目录放脚本。**（`upstream/` 只是存档，不会被执行。）
- Surge 按模块文件的绝对路径记录启用状态。移动或改名模块后，要重新启用。
- 原来的远程模块也叫「YouTube Enhance」，和本地版同名。如果某台设备上远程版还在模块列表里，按名字开关会分不清，应该把远程版删掉。
- 模块文件删除后，Surge 的启用列表里也会随之消失；删除前最好先在 Surge 里停用。

## 验证方法（iPhone）

- iCTRL：`ictrl.sh call open_url '{"url":"youtube://www.youtube.com/watch?v=dQw4w9WgXcQ"}'`，再用 `page_source` 过滤 `广告|滑块`。出现「赞助商广告」就是有广告；总时长是正片时长（这个视频是 3:33）说明没有广告。
- Surge HTTP API（`127.0.0.1:6171`，key 在 `Profiles/Template.dconf` 的 `http-api`）：用 `/v1/requests/recent` 看 `get_watch` 是不是命中了 `youtube.enhance.response`，并且显示 "Response is modified by script"。
- 只看日志显示"已找到脚本"不能确认脚本真的执行了，以 App 里的实际效果为准。
