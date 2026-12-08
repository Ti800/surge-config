#!/bin/bash
# 推送本仓库到 GitHub。
# - Lists/ 的源头在 iCloud（surge-rules-learner 写那里），先镜像过来。
# - Modules/ 的源头就是本仓库：直接在这里改，各设备用 raw URL 安装模块。
# Profiles/ 含密钥和订阅 token，不上传。
set -euo pipefail
SRC="$HOME/Library/Mobile Documents/iCloud~com~nssurge~inc/Documents"
cd "$(dirname "$0")"
for d in Lists; do
  rsync -a --delete --exclude .git --exclude .DS_Store --exclude '*.bak' --exclude '*.bak.new' \
    --exclude __pycache__ "$SRC/$d/" "$d/"
done
git add -A
if git diff --cached --quiet; then echo "no changes"; exit 0; fi
git commit -q -m "sync: ${1:-$(date '+%F %T')}"
git push -q origin main
echo "pushed $(git rev-parse --short HEAD)"
