#!/bin/zsh
# 取手冊的一節，不必整份讀。
#   zsh manual.sh            列出各節的標題與大小
#   zsh manual.sh 12         印第 12 節全文
#   zsh manual.sh 12 閘門    只印第 12 節裡含「閘門」的段落（連同小標）
# 開工先讀 手冊_綱要.md，用到哪一節才取哪一節（手冊第 5 節）。
set -e
here="${0:A:h}"
manual="$here/../手冊.md"
[[ -f "$manual" ]] || { echo "找不到 $manual" >&2; exit 1; }

if [[ $# -eq 0 ]]; then
  awk '
    /^## [0-9]+\./ { if (t != "") printf "%s（約 %d 字）\n", t, c; t = $0; c = 0; next }
    t != ""        { c += length($0) }
    END            { if (t != "") printf "%s（約 %d 字）\n", t, c }
  ' "$manual"
  exit 0
fi

n="$1"
[[ "$n" == <-> ]] || { echo "節號要是數字，例：zsh manual.sh 12" >&2; exit 1; }

section=$(awk -v n="$n" '
  /^## [0-9]+\./ { on = ($0 ~ "^## " n "\\.") }
  on
' "$manual")
[[ -n "$section" ]] || { echo "手冊沒有第 $n 節" >&2; exit 1; }

if [[ $# -ge 2 ]]; then
  # 以空行分段，只留含關鍵字的段落；節的標題一定印
  print -r -- "$section" | awk -v kw="$2" '
    BEGIN { RS = ""; ORS = "\n\n" }
    NR == 1 || index($0, kw)
  '
else
  print -r -- "$section"
fi
