#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把幕府的入口（skill）裝進 Claude Code 的 skills 資料夾。

用法：
    python3 install.py                裝；裝過的話更新成現在這一版
    python3 install.py --check        只看裝了沒有、是不是同一版，什麼都不改
    python3 install.py --uninstall    移除這支程式裝的入口

選項：
    --skills-dir <資料夾>   裝到別的 skills 資料夾（例：某個專案的 .claude/skills）
    --force                 目的地有手動放的 edo/ 時，把舊的移到 skills 資料夾外面留著再裝

這支程式要放在 repo 的根目錄。它不改這個資料夾裡的任何檔，也不連網路；
裝好的入口會記下這個資料夾的位置，所以資料夾搬家以後要再跑一次。
"""
import sys

sys.dont_write_bytecode = True

import argparse
import datetime
import hashlib
import json
import os
import shlex
import shutil
import tempfile

PLACEHOLDER = b"__BAKUFU_HOME__"
NOTE_FILE = ".bakufu-install.json"  # 有這個檔的 edo/ 才算是這支程式裝的
SKILL_NAME = "edo"
SKIP_NAMES = ("__pycache__", ".DS_Store", NOTE_FILE)


class InstallError(Exception):
    pass


def repo_root():
    return os.path.dirname(os.path.realpath(__file__))


def default_skills_dir():
    config = os.environ.get("CLAUDE_CONFIG_DIR")
    if config:
        return os.path.join(os.path.expanduser(config), "skills")
    return os.path.join(os.path.expanduser("~"), ".claude", "skills")


def command_for(root, given, *options):
    """印給使用者照抄的指令。given 是這次帶的 --skills-dir（沒帶就是 None）。"""
    words = ["python3", os.path.join(root, "install.py")] + list(options)
    if given:
        words += ["--skills-dir", os.path.abspath(os.path.expanduser(given))]
    return " ".join(shlex.quote(word) for word in words)


def target_path(skills_dir):
    # 上層的捷徑照著走，最後一層 edo 本身是捷徑的話不跟過去
    return os.path.join(os.path.realpath(os.path.expanduser(skills_dir)), SKILL_NAME)


def overlaps(first, second):
    a = os.path.normpath(first).casefold()
    b = os.path.normpath(second).casefold()
    return a == b or a.startswith(b + os.sep) or b.startswith(a + os.sep)


def read_folder(folder):
    files = {}
    for current, dirs, names in os.walk(folder):
        dirs[:] = [d for d in dirs if d not in SKIP_NAMES]
        for name in names:
            if name in SKIP_NAMES or name.endswith(".pyc"):
                continue
            full = os.path.join(current, name)
            with open(full, "rb") as handle:
                files[os.path.relpath(full, folder)] = handle.read()
    return files


def read_source(root):
    source = os.path.join(root, "skill", SKILL_NAME)
    if not os.path.isfile(os.path.join(source, "SKILL.md")):
        raise InstallError("找不到 %s。install.py 要留在 repo 的根目錄裡跑。"
                           % os.path.join(source, "SKILL.md"))
    return read_folder(source)


def render(files, root):
    """回傳裝過去應有的內容：SKILL.md 裡的記號換成根目錄。"""
    count = files["SKILL.md"].count(PLACEHOLDER)
    if count != 1:
        raise InstallError("skill/edo/SKILL.md 裡的 %s 出現 %d 次，要剛好 1 次。"
                           "這一份 repo 可能被改過。" % (PLACEHOLDER.decode(), count))
    result = dict(files)
    result["SKILL.md"] = files["SKILL.md"].replace(
        PLACEHOLDER, root.encode("utf-8", "surrogateescape"))
    return result


def look(target):
    """目的地的狀態：("absent" | "ours" | "foreign", 標記檔的內容)。"""
    if not os.path.lexists(target):
        return "absent", {}
    note = os.path.join(target, NOTE_FILE)
    if (os.path.islink(target) or not os.path.isdir(target)
            or os.path.islink(note) or not os.path.isfile(note)):
        return "foreign", {}
    try:
        with open(note, encoding="utf-8", errors="surrogateescape") as handle:
            info = json.load(handle)
    except (ValueError, OSError):
        info = {}
    return "ours", info if isinstance(info, dict) else {}


def free_name(path):
    candidate = path
    number = 1
    while os.path.lexists(candidate):
        number += 1
        candidate = "%s-%d" % (path, number)
    return candidate


def keep_link_target(moved, old_folder):
    """舊的是一個相對路徑的捷徑時，移了位置會指錯地方，改成指向原來那個位置。"""
    if not os.path.islink(moved) or os.path.isabs(os.readlink(moved)):
        return
    real = os.path.normpath(os.path.join(old_folder, os.readlink(moved)))
    temporary = free_name(moved + ".tmp")
    try:
        os.symlink(real, temporary)
        os.replace(temporary, moved)
    except OSError:
        print("注意：%s 原本是相對路徑的捷徑，移過去以後要自己改成指向 %s。" % (moved, real))


def build_new(parent, files, root, source_skill):
    """在 skills 資料夾裡先把新的一份做好，回傳它的位置。"""
    staging = tempfile.mkdtemp(prefix=".edo-new-", dir=parent)
    os.chmod(staging, 0o755)
    for rel, data in files.items():
        full = os.path.join(staging, rel)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "wb") as handle:
            handle.write(data)
    note = {"home": root,
            "installed_at": datetime.datetime.now().astimezone().isoformat(),
            "skill_md_sha256": hashlib.sha256(source_skill).hexdigest()}
    with open(os.path.join(staging, NOTE_FILE), "w", encoding="utf-8",
              errors="surrogateescape") as handle:
        json.dump(note, handle, ensure_ascii=False, indent=1)
        handle.write("\n")
    return staging


def install(root, skills_dir, force, given=None):
    source_files = read_source(root)
    wanted = render(source_files, root)
    target = target_path(skills_dir)
    if overlaps(target, os.path.join(root, "skill", SKILL_NAME)):
        raise InstallError("安裝的目的地和 repo 裡的 skill/edo 是同一個地方，換一個 --skills-dir。")
    state, _info = look(target)
    if state == "foreign" and not force:
        print("%s 已經有東西，而且不是這支程式裝的，沒有動它。" % target)
        print("要換掉（舊的會移到 skills 資料夾外面留著）：%s"
              % command_for(root, given, "--force"))
        return 1

    parent = os.path.dirname(target)
    os.makedirs(parent, exist_ok=True)
    staging = build_new(parent, wanted, root, source_files["SKILL.md"])
    moved = None
    try:
        if state == "foreign":
            # 備份放在 skills 資料夾的上一層，留在裡面會被當成另一個 skill
            stamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
            moved = free_name(os.path.join(os.path.dirname(parent),
                                           "%s.bak-%s" % (SKILL_NAME, stamp)))
        elif state == "ours":
            moved = free_name(os.path.join(parent, ".edo-old-%d" % os.getpid()))
        if moved:
            os.rename(target, moved)
        try:
            os.rename(staging, target)
        except OSError:
            if moved:
                os.rename(moved, target)
            raise
    finally:
        if os.path.isdir(staging):
            shutil.rmtree(staging)
    if state == "ours":
        shutil.rmtree(moved)

    if state == "foreign":
        keep_link_target(moved, parent)
        print("原來的那一份移到 %s（在 skills 資料夾外面，不會被當成 skill）；"
              "確認新的沒問題以後可以刪掉。" % moved)
    print("%s：%s" % ("更新好了" if state == "ours" else "裝好了", target))
    print("記下的根目錄：%s" % root)
    print("下一步：新開一個 Claude Code 的 session，在工作區根目錄打 /edo 或說「開幕府」。")
    print("第一次用不必先填設定，入口會問幾題、替你寫好這個工作區的一頁；"
          "想先自己定，把 %s 複製成 套用_<你的工作區>.md 再改。"
          % os.path.join(root, "套用_範例.md"))
    return 0


def check(root, skills_dir, given=None):
    target = target_path(skills_dir)
    state, info = look(target)
    if state == "absent":
        print("沒有安裝：%s 不存在。" % target)
        print("要安裝：%s" % command_for(root, given))
        return 1
    if state == "foreign":
        print("%s 有東西，但不是這支程式裝的（沒有 %s），不知道是哪一版。" % (target, NOTE_FILE))
        print("要換成這一份（舊的會移到 skills 資料夾外面留著）：%s"
              % command_for(root, given, "--force"))
        return 1
    recorded = str(info.get("home") or "")
    present = bool(recorded) and os.path.isfile(
        os.path.join(recorded, "skill", SKILL_NAME, "SKILL.md"))
    print("裝在：%s" % target)
    print("記的根目錄：%s（%s）" % (recorded or "讀不到", "還在" if present else "不在了"))
    moved_away = recorded != root
    if moved_away:
        print("裝好的入口指到的不是現在這一份（%s）。" % root)
    wanted = render(read_source(root), recorded or root)
    same = read_folder(target) == wanted
    print("版本：和 repo 裡現在的%s。" % ("一樣" if same else "不一樣"))
    if same and present and not moved_away:
        return 0
    print("要換成現在這一份，再跑一次：%s" % command_for(root, given))
    return 1


def uninstall(skills_dir):
    target = target_path(skills_dir)
    state, _info = look(target)
    if state == "absent":
        print("沒有安裝，不用移除：%s" % target)
        return 0
    if state == "foreign":
        print("%s 不是這支程式裝的（沒有 %s），沒有刪。" % (target, NOTE_FILE))
        return 1
    shutil.rmtree(target)
    print("已移除：%s" % target)
    return 0


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        # 主控台印不出的字用替代字元，不要整支程式停掉
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")
    if sys.version_info < (3, 8):
        print("需要 Python 3.8 以上。", file=sys.stderr)
        return 1
    parser = argparse.ArgumentParser(description="把幕府的入口裝進 Claude Code")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--check", action="store_true", help="只看，不改")
    action.add_argument("--uninstall", action="store_true", help="移除這支程式裝的入口")
    parser.add_argument("--skills-dir", help="skills 資料夾（預設 ~/.claude/skills，"
                                             "有 CLAUDE_CONFIG_DIR 就用它底下的 skills）")
    parser.add_argument("--force", action="store_true",
                        help="換掉手動放的 edo/（舊的移到 skills 資料夾外面留著）")
    args = parser.parse_args(argv)

    skills_dir = args.skills_dir or default_skills_dir()
    try:
        if args.check:
            return check(repo_root(), skills_dir, args.skills_dir)
        if args.uninstall:
            return uninstall(skills_dir)
        return install(repo_root(), skills_dir, args.force, args.skills_dir)
    except (InstallError, OSError) as error:
        print("失敗：%s" % error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
