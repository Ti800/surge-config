# YouTube Enhance（本地版）

iPhone YouTube App 去广告，同时提供后台播放、画中画、自动高清等功能。上游是 gholts/surge，现在下载到本地维护。**只在 iOS 上用。**

- 模块：「YouTube Enhance」（文件 `YouTube.Enhance.Local.sgmodule`），只有这一个模块（原来单独的 initplayback 拦截模块已经并入）。
- 更新上游：`python3 update.py`（只检查）/ `python3 update.py --apply`（写入），写入后用 git 提交。
- 和 `../DualSubs`（双语字幕）互不依赖。
- 维护细节写在 [CLAUDE.md](CLAUDE.md)。
