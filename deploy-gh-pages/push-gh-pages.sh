#!/usr/bin/env bash
# 一条命令把 gh-pages 发布到 GitHub（在任一具备写权限的环境执行）
# Push the packaged gh-pages tree to GitHub with a single command.
#
# 用法 / Usage:
#   ./push-gh-pages.sh                 # 使用同目录下的 gh-pages.bundle
#   ./push-gh-pages.sh /path/to/gh-pages.bundle
#   REPO_URL=git@github.com:herry0812/Robot-calculate.git ./push-gh-pages.sh
#
# 前置条件：已具备对该仓库的写权限（例如先 `gh auth login`，或用带 repo 权限的凭据）。
# 行为：不加 --force。远端无 gh-pages 时新建分支；远端已有 gh-pages 时把站点树挂在其
#      最新提交之上生成新提交，属于快进推送，保留历史、不覆盖已有提交。
set -euo pipefail

REPO_URL="${REPO_URL:-https://github.com/herry0812/Robot-calculate.git}"
HERE="$(cd "$(dirname "$0")" && pwd)"
BUNDLE="${1:-$HERE/gh-pages.bundle}"
MESSAGE="${MESSAGE:-site: publish OKS-4W deliverables}"
: "${GIT_COMMITTER_NAME:=Trae Agent}"
: "${GIT_COMMITTER_EMAIL:=trae-agent@users.noreply.github.com}"
: "${GIT_AUTHOR_NAME:=$GIT_COMMITTER_NAME}"
: "${GIT_AUTHOR_EMAIL:=$GIT_COMMITTER_EMAIL}"
export GIT_COMMITTER_NAME GIT_COMMITTER_EMAIL GIT_AUTHOR_NAME GIT_AUTHOR_EMAIL

[ -f "$BUNDLE" ] || { echo "找不到 bundle: $BUNDLE" >&2; exit 1; }

work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

git clone --quiet "$REPO_URL" "$work/repo"
cd "$work/repo"
git fetch --quiet "$BUNDLE" gh-pages:refs/heads/incoming
tree="$(git rev-parse 'incoming^{tree}')"

if git ls-remote --exit-code --heads origin gh-pages >/dev/null 2>&1; then
  git fetch --quiet origin gh-pages:refs/remotes/origin/gh-pages
  commit="$(git commit-tree "$tree" -p origin/gh-pages -m "$MESSAGE")"
else
  commit="$(git commit-tree "$tree" -m "$MESSAGE")"
fi

git push origin "$commit:refs/heads/gh-pages"
echo "远端分支 SHA / remote ref: $(git ls-remote --heads origin gh-pages)"
echo "站点 / site: https://herry0812.github.io/Robot-calculate/"
echo "若 Pages 未启用：仓库 Settings → Pages → Source: Deploy from a branch → gh-pages / (root)"
