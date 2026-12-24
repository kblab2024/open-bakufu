#!/bin/zsh
# 幕僚的五分鐘快查：看每個 session 與它派的代理最後一次寫本機紀錄是幾分鐘以前。只讀檔案時間，不呼叫 API。
# 用法（在工作區根目錄跑）：zsh <clone 的位置>/scripts/activity_check.sh <本機代號> [<本機代號> ...]
#   本機代號＝紀錄.md 報到那一行的八碼（對話紀錄檔名的開頭）
# 對話紀錄的資料夾：照「現在所在的資料夾」推（<設定資料夾>/projects/ 底下，路徑裡英數以外的字換成 -）；
#   設定資料夾：有設環境變數 CLAUDE_CONFIG_DIR 就用它，沒有就是 ~/.claude。
#   不在工作區根目錄跑、或推不到時，先設 BAKUFU_PROJ=<放對話紀錄的那個資料夾的絕對路徑>（有設就只看它）。
# 讀法：主回合「幾分鐘前」很大而且沒有代理在動 → 可能停住；代理最後寫的時間在十分鐘內 → 算在跑。
# 只能在 macOS 上用（stat -f 與 date -r 是 macOS 的寫法）。
C=${CLAUDE_CONFIG_DIR:-$HOME/.claude}
[[ $C == '~' || $C == '~/'* ]] && C=$HOME${C#'~'}
# 一個字換一個 -，不受終端機語系影響：用位元組處理，先去掉 UTF-8 的後續位元組；
# BMP 以外的字（開頭位元組 F0–F4）換兩個。
slug() { pwd | LC_ALL=C tr -d '\200-\277' | LC_ALL=C sed -e $'s/[\360-\364]/--/g' -e 's/[^A-Za-z0-9]/-/g' }
P=${BAKUFU_PROJ:-$C/projects/$(slug)}
if [ ! -d "$P" ]; then echo "找不到對話紀錄的資料夾：$P（設 BAKUFU_PROJ）"; exit 1; fi
now=$(date +%s)
echo "現在 $(date '+%H:%M:%S')｜$P"
tot=0
for c in "$@"; do
  # session 可能有附屬資料夾、有紀錄檔，或只有其中一樣（還沒派過代理的只有檔）
  found_dirs=( $P/${c}*(N-/) )
  found_files=( $P/${c}*.jsonl(N-.) )
  ids=( ${found_dirs:t} ${found_files:t:r} )
  ids=( ${(u)ids} )
  if (( ${#ids} == 0 )); then echo "$c｜找不到這個代號"; continue; fi
  if (( ${#ids} > 1 )); then echo "$c｜這個代號對到 ${#ids} 個 session，下面逐個列；要只看一個就把代號給長一點"; fi
  for id in $ids; do
    name=$c
    (( ${#ids} > 1 )) && name=$id
    d="$P/$id"
    m="$d/remote-control/$id.jsonl"
    [ -f "$m" ] || m="$P/$id.jsonl"
    if [ -f "$m" ]; then
      t=$(stat -f %m "$m"); echo "$name｜主回合最後寫 $(date -r $t '+%H:%M:%S')（$(( (now-t)/60 )) 分鐘前）"
    else
      echo "$name｜找不到主回合的紀錄檔"
    fi
    n=0; act=0
    for a in $d/subagents/*.jsonl(N); do
      n=$((n+1)); t=$(stat -f %m "$a"); age=$(( (now-t)/60 ))
      if [ $age -lt 10 ]; then act=$((act+1)); echo "    代理 $(basename $a .jsonl | cut -c1-14)｜最後寫 $(date -r $t '+%H:%M:%S')（$age 分鐘前，算在跑）"; fi
    done
    tot=$((tot+act))
    echo "    代理共 $n 個，十分鐘內有寫的 $act 個"
  done
done
echo "合計十分鐘內有寫的代理：$tot 個"
