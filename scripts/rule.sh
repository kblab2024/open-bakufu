#!/bin/zsh
# 取一件工作的細則的一節，不必整份讀。
#   zsh rule.sh <細則檔的路徑>          列出各節的標題與大小
#   zsh rule.sh <細則檔的路徑> 閘門     印標題含「閘門」的那一節全文
# 開工先讀 00_共同須知.md，用到哪一節才取哪一節（手冊第 5 節）。
set -e
[[ $# -ge 1 ]] || { echo "用法：zsh rule.sh <細則檔的路徑> [節名的關鍵字]" >&2; exit 1; }
file="$1"
[[ -f "$file" ]] || { echo "找不到 $file" >&2; exit 1; }

list() {
  # 大小用位元組算（LC_ALL=C），一個中文字三個位元組
  LC_ALL=C awk '
    /^## /  { if (t != "") printf "%s（%.1f KB）\n", t, c / 1024; t = $0; c = length($0) + 1; next }
    t != "" { c += length($0) + 1 }
    END     { if (t != "") printf "%s（%.1f KB）\n", t, c / 1024 }
  ' "$file"
}

if [[ $# -eq 1 ]]; then
  list
  exit 0
fi

kw="$2"
[[ -n "$kw" ]] || { echo "關鍵字是空的" >&2; exit 1; }

# 只比標題，不比內文
hits=$(awk -v kw="$kw" '/^## / && index($0, kw)' "$file")
if [[ -z "$hits" ]]; then
  echo "沒有標題含「$kw」的節。現有的節：" >&2
  list >&2
  exit 1
fi
if [[ "$hits" == *$'\n'* ]]; then
  echo "標題含「$kw」的不只一節，請用更完整的節名：" >&2
  print -r -- "$hits" >&2
  exit 1
fi

awk -v kw="$kw" '
  /^## / { on = (index($0, kw) > 0) }
  on
' "$file"
