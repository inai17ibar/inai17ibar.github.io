#!/bin/sh
# 記事の検査4本をまとめて流す。前の3本で当たりがあれば終了コード 1。
#   sh .claude/skills/blog/scripts/check.sh _drafts/<slug>.md [--line 25]
set -u
if [ $# -lt 1 ]; then
  echo "使い方: sh check.sh <記事.md> [--line N]" >&2
  exit 2
fi
dir=$(cd "$(dirname "$0")" && pwd)
file=$1
shift
status=0
echo "== check-phrases"
python3 "$dir/check-phrases.py" "$file" || status=1
echo "== check-density"
python3 "$dir/check-density.py" "$file" "$@" || status=1   # --line はここだけに渡す
echo "== check-commas"
python3 "$dir/check-commas.py" "$file" || status=1
echo "== check-story（警告だけ）"
python3 "$dir/check-story.py" "$file"
exit $status
