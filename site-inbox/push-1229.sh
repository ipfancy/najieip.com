#!/bin/bash
cd ~/wiki/najieip-verify || exit 1
git add -A || exit 1
git commit -q -m "fix(siteops): articles.json 缩回 indent=1（+6行）；mili 索引新卡 href 相对路径修正" || exit 1
GIT_SSH_COMMAND='ssh -i /Users/ziganghe/.ssh/id_ed25519 -o IdentitiesOnly=yes' git push origin main 2>&1
echo "PUSH_EXIT=$?"
git log --oneline -2
