#!/usr/bin/env bash
# One Codex invocation, one controller, one verified deliverable.
set -euo pipefail
if [[ $# != 1 || ! -d "$1" ]]; then
  echo 'Usage: bash run.sh /path/to/contest-project' >&2
  exit 2
fi
flow="$(cd "$(dirname "$0")" && pwd -P)"
project="$(cd "$1" && pwd -P)"
if [[ "$project/" == "$flow/"* || "$flow/" == "$project/"* ]]; then
  echo "Use a separate contest workspace outside the workflow repository." >&2
  exit 2
fi
for bin in python3 latexmk pdftoppm pdftotext codex; do
  command -v "$bin" >/dev/null || { echo "Missing dependency: $bin" >&2; exit 2; }
done
status() {
  python3 -B "$flow/scripts/workflow.py" "$project" status
}
if [[ -f "$project/.mcm/state.json" ]]; then
  previous="$(status)"
  if [[ "$previous" == DONE$'\n'* ]]; then
    printf '%s\n' "$previous"
    exit 0
  fi
fi
codex exec --cd "$project" --sandbox workspace-write --skip-git-repo-check - <<PROMPT
读取 "$flow/SKILL.md" 并执行这一套美赛工作流。项目目录就是当前目录。
优先读项目任务说明、当届题面、附件、原始官方模板和当前状态。
保留 LaTeX 版式，没有真实队号则用 xxx。从当前进度一直执行到最终复验。
自行推进状态，无需用户逐阶段确认。禁止再运行 run.sh，禁止改工作流仓库、发布或提交任何比赛文件。
缺实际必要材料时说明缺口，禁止将未核项目写成 PASS。
PROMPT
result="$(status)"
printf '%s\n' "$result"
if [[ "$result" != DONE$'\n'* ]]; then
  echo "Incomplete. Inspect the review findings and current stage." >&2
  exit 1
fi
