#!/usr/bin/env python3
"""从 gholts/surge 拉取 YouTube Enhance 最新版，更新本地副本。
用法：python3 update.py          只检查，列出有变化的文件
      python3 update.py --apply  写入本目录的 *.js 和 upstream/
写入后要在 Surge 里把「YouTube Enhance」关掉再打开才生效。之后用 git diff 查看改动并提交。
上游 sgmodule 有变化时只提示，不会自动合并，需要对照 YouTube.Enhance.Local.sgmodule 手动修改。"""
import sys, os, json, hashlib, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
UP = os.path.join(HERE, "upstream")
RAW = "https://raw.githubusercontent.com/gholts/surge/main/"
FILES = {f"scripts/youtube/{n}.js": n for n in ("key", "request", "response", "ump")}

def get(url):
    return urllib.request.urlopen(url, timeout=30).read()

def h(b):
    return hashlib.sha256(b).hexdigest()[:12]

apply = "--apply" in sys.argv
sha = json.loads(get("https://api.github.com/repos/gholts/surge/commits?per_page=1"))[0]["sha"]
old_sha = open(os.path.join(UP, "COMMIT")).read().strip() if os.path.exists(os.path.join(UP, "COMMIT")) else "?"
print(f"上游 commit: {old_sha[:7]} -> {sha[:7]}")

changed = []
for path, name in FILES.items():
    new = get(RAW + path)
    local = os.path.join(HERE, f"{name}.js")
    cur = open(local, "rb").read() if os.path.exists(local) else b""
    if new != cur:
        changed.append(name)
        print(f"  {name}.js 有变化 {h(cur)} -> {h(new)}")
        if apply:
            open(os.path.join(UP, f"{name}.js"), "wb").write(new)
            open(local, "wb").write(new)

mod_new = get(RAW + "modules/youtube-enhance.sgmodule")
mod_old_p = os.path.join(UP, "youtube-enhance.sgmodule.bak")
if mod_new != open(mod_old_p, "rb").read():
    print("  ⚠ 上游 sgmodule 有变化，需要手动对照 YouTube.Enhance.Local.sgmodule 修改")
    if apply:
        open(mod_old_p + ".new", "wb").write(mod_new)
        print("    新版已存为 upstream/youtube-enhance.sgmodule.bak.new")

if not changed:
    print("脚本都已是最新")
if apply:
    open(os.path.join(UP, "COMMIT"), "w").write(sha + "\n")
    print("已写入。到 Surge 里把 YouTube Enhance 关掉再打开，然后 git diff / git commit")
elif changed:
    print("加 --apply 写入")
