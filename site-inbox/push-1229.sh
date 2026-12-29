#!/bin/bash
cd ~/wiki/najieip-verify || exit 1
git add -A || exit 1
git commit -q -m "SiteOps 2026-12-29 deploy-log 追加（191 条）+ live 断言修正" || exit 1
GIT_SSH_COMMAND='ssh -i /Users/ziganghe/.ssh/id_ed25519 -o IdentitiesOnly=yes' git push origin main 2>&1
echo "PUSH_EXIT=$?"
git log --oneline -2
