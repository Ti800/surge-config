#!/bin/bash
# 把 iCloud 里的 Surge Lists/ 和 Modules/ 镜像到本仓库并推送到 GitHub。
# 源头是 iCloud（Surge 和 surge-rules-learner 都写那里），本仓库只是供 tvOS 等引用的远程副本。
# Profiles/ 含密钥和订阅 token，不上传。
set -euo pipefail
SRC="$HOME/Library/Mobile Documents/iCloud~com~nssurge~inc/Documents"
cd "$(dirname "$0")"
for d in Lists Modules; do
  rsync -a --delete --exclude .git --exclude .DS_Store --exclude '*.bak' --exclude '*.bak.new' \
    --exclude __pycache__ "$SRC/$d/" "$d/"
done
git add -A Lists Modules
if git diff --cached --quiet; then echo "no changes"; exit 0; fi
git commit -q -m "sync: ${1:-$(date '+%F %T')}"
git push -q origin main
echo "pushed $(git rev-parse --short HEAD)"
