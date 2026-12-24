# -*- coding: utf-8 -*-
"""把使用者在某個 Claude Code session 打的字與問答框的答案，逐字抄出來（讀本機對話紀錄）。

  python3 user_words.py [session]                         印出來；不給 session＝自己
  python3 user_words.py <session> --since "2026-12-23 16:30"   只抄這個時刻（本機時間）以後的
  python3 user_words.py <session> --append <使用者的話.md>    接在檔尾；已經抄過的不重抄

只抄標明是人打的訊息（origin.kind＝human）：別的 session 寄來的、系統通知、代理的回報都不算。
問答框的題目是 session 寫的，照抄並標明；「使用者的答案」才是他的話。圖片與附檔只記「[圖]」「[附檔]」。
有些工作區的對話不該被別的 session 抄（例：內容受保護的）：把那種工作區的專案代號結尾寫進環境變數
BAKUFU_PRIVATE（逗號分開，例 BAKUFU_PRIVATE=private,secret），代號結尾符合的預設不抄，由那個 session 自己記；
沒有設就都可以抄。在別的資料夾開、但做的是同一類事的 session，程式認不出來：只有同一件工作的 session 可以對它跑，
抄出來的只放那件工作受保護的資料夾；別件工作的不要跑。
"""
import argparse
import datetime as dt
import json
import os
import re
import sys

import cc_transcript as T

WHO = os.environ.get("BAKUFU_WHO", "使用者")

_PRIVATE_NAMES = [s.strip() for s in os.environ.get("BAKUFU_PRIVATE", "").split(",") if s.strip()]
PRIVATE = re.compile(r"-(%s)$" % "|".join(re.escape(s) for s in _PRIVATE_NAMES)) if _PRIVATE_NAMES else None


def text_of(c):
    if isinstance(c, str):
        return c.strip()
    parts = []
    for x in c or []:
        k = x.get("type")
        if k == "text":
            parts.append(x.get("text", ""))
        elif k == "image":
            parts.append("[圖]")
        elif k == "document":
            parts.append("[附檔]")
    # 系統夾在同一則裡的提醒不是他的話
    return "\n".join(p for p in parts if not p.lstrip().startswith("<system-reminder>")).strip()


def is_human(o):
    return isinstance(o, dict) and o.get("kind") == "human"


def entries(path):
    """[(時間 datetime, 記號, 種類, 內文 markdown)]"""
    for d in T.rows(path):
        if d.get("isSidechain") or not d.get("timestamp"):
            continue
        when = dt.datetime.fromisoformat(d["timestamp"].replace("Z", "+00:00")).astimezone()
        mark = (d.get("uuid") or "")[:8]
        att = d.get("attachment") or {}
        res = d.get("toolUseResult")
        if d.get("type") == "user" and is_human(d.get("origin")):
            s = text_of((d.get("message") or {}).get("content"))
            if s:
                yield when, mark, "打字", f"{WHO}（逐字）：「{s}」"
        elif att.get("type") == "queued_command" and is_human(att.get("origin")):
            s = text_of(att.get("prompt"))
            if s:
                yield when, mark, "打字（回合中途）", f"{WHO}（逐字）：「{s}」"
        elif d.get("type") == "user" and isinstance(res, dict) and isinstance(res.get("answers"), dict):
            notes = res.get("annotations") or {}
            for i, (q, ans) in enumerate(res["answers"].items()):
                ans = ans if isinstance(ans, str) else json.dumps(ans, ensure_ascii=False)
                body = f"題目（session 寫的）：{q}\n\n{WHO}的答案（逐字）：「{ans}」"
                note = (notes.get(q) or {}).get("notes")
                if note:
                    body += f"\n\n{WHO}的附註（逐字）：「{note}」"
                yield when, f"{mark}-{i}", "問答框", body


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("session", nargs="?", help="session_…（執行中的）、對話紀錄檔名的前幾碼，或 .jsonl 路徑；不給＝自己")
    ap.add_argument("--since", help="只抄這個時刻以後的（本機時間，例 2026-12-23 16:30）")
    ap.add_argument("--who", help="他在這個工作區的稱呼（預設看環境變數 BAKUFU_WHO，沒有就用「使用者」；例：老闆、主編）")
    ap.add_argument("--label", help="寫在每一則標題裡的 session 名稱（預設用給的 id）")
    ap.add_argument("--append", metavar="檔", help="接在這個檔的最後（檔要已經存在）")
    a = ap.parse_args()
    global WHO
    if a.who:
        WHO = a.who
    path = T.find(a.session)
    if PRIVATE and PRIVATE.search(os.path.basename(os.path.dirname(os.path.abspath(path)))):
        sys.exit("這個 session 的專案代號列在 BAKUFU_PRIVATE，不抄；由那個 session 自己把他的話記下來。")
    since = dt.datetime.fromisoformat(a.since).astimezone() if a.since else None
    label = a.label or a.session or os.path.basename(path)[:8]
    if label.endswith(".jsonl"):
        label = os.path.basename(label)[:8]
    old = ""
    if a.append:
        if not os.path.isfile(a.append):
            sys.exit(f"{a.append} 不存在；先用範本建好再抄。")
        with open(a.append, encoding="utf-8") as fh:
            old = fh.read()
    out, skipped = [], 0
    for when, mark, kind, body in entries(path):
        if since and when < since:
            continue
        if f"〔{mark}〕" in old:
            skipped += 1
            continue
        out.append(f"## {when:%Y-%m-%d %H:%M:%S} {kind}｜{label} 〔{mark}〕\n{body}\n")
    if a.append:
        if out:
            with open(a.append, "a", encoding="utf-8", newline="\n") as fh:
                fh.write(("" if not old or old.endswith("\n") else "\n") + "\n" + "\n".join(out))
        print(f"接了 {len(out)} 則，跳過已經抄過的 {skipped} 則：{a.append}")
    else:
        print("\n".join(out) or f"沒有找到{WHO}的話。")


if __name__ == "__main__":
    main()
