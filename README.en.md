[繁體中文](README.md)

# 🏯 Bakufu (幕府)

> **Bakufu: peace for your AI, Tokugawa-style.**

![Claude Code Skill](https://img.shields.io/badge/Claude_Code-Skill_%2Fedo-D97757?style=flat-square)
![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B_stdlib_only-3776AB?style=flat-square)
![Playbook 17 sections](https://img.shields.io/badge/Playbook-17_sections-2F363D?style=flat-square)
![Templates 27 files](https://img.shields.io/badge/Templates-27_files-2F363D?style=flat-square)

Ever watched an AI chat get longer and foggier, until it turns around and walks straight into the thing you banned an hour ago? Had several sessions open at once and lost track of which one is actually in charge? That is the Warring States period.

From 1603 to 1868, the Tokugawa did not bet the realm on one genius holding everything together. They divided the duties, changed office by the rules, and kept it all in writing, and got two hundred sixty-odd years of peace in return. **Bakufu** (幕府, "shogunate") turns that rulebook into the `/edo` skill for Claude Code. It splits medium-to-large jobs across several AI sessions, with four roles that each keep to their post: Gate (窗口), Steward (總管), Line (線), and Aide (幕僚). Sessions prepare to hand off at 65% of context and rotate before 75%. What you say is logged to files word for word, and anything that needs your approval waits until your own words have been verified.

A big job no longer has to gamble on whether one session can go the distance. Take the three steps below, open your bakufu, and lead your AI team out of the Warring States.

(Ads are ads. What it can and cannot do is spelled out in "Honest Notes" near the bottom.)

> **Language note:** the playbook (`手冊.md`), the templates, the skill entry, and the set phrases the AI uses with you are all written in Traditional Chinese. This README is the only part that has been translated. It has not been tried with an English-speaking user, so the AI may answer you in Chinese; you can ask it to reply in English.

---

## ⚡ Open Your Bakufu in Three Steps: Give the Nod, and Edo Is Open

```bash
git clone https://github.com/kblab2024/open-bakufu bakufu
python3 bakufu/install.py
```

Step 3: once it is installed, open a new Claude Code session in the root of your workspace (the folder where you normally open Claude Code to work) and type `/edo`, or just say 「開幕府」 ("open a bakufu"). If you want it to open the other sessions by itself, read "For Full Automation, Turn On Remote Control First" below before you start.

You do not have to fill in any settings before the first time. The entry asks you a few questions and writes this workspace's settings page for you. Once it is installed, Claude Code will usually also ask you whether to open a bakufu when it is handed a job that looks medium-to-large. If you say no, it carries on in a single session as usual.

You can clone `bakufu` anywhere. `install.py` puts the entry into `~/.claude/skills/edo/`, writes the location of your clone into the installed entry, and does not touch any file in the clone.

If you move the clone later, run `python3 install.py` again.

Would rather not install first? Paste this line in the root of your Claude Code workspace:

```text
讀 <path-to-clone>/skill/edo/SKILL.md，開幕府做 <your task>
```

*(Meaning: "Read `<path-to-clone>/skill/edo/SKILL.md` and open a bakufu for `<your task>`.")*

### For Full Automation, Turn On Remote Control First

For `/edo` to open the Steward, Line, and Aide sessions by itself, it relies on Claude Code's **Remote Control**. That is what the playbook means by 「遙控伺服器」 ("remote-control server"):

1. In a terminal, go to the root of your workspace, run `claude remote-control`, and leave it running. `--capacity` sets how many sessions can be open at the same time; the default is 32.
2. Open the URL it prints (or scan its QR code with the Claude app). That takes you to claude.ai/code. Open a session there and type `/edo`.

According to the official documentation as of December 2026, Remote Control requires a Pro, Max, Ultra, Team, or Enterprise plan. API keys are not supported, and neither is use through Amazon Bedrock, Google Cloud, or Microsoft Foundry. For commands and conditions, go by what the [official documentation](https://code.claude.com/docs/en/remote-control) says at the time.

The first thing the entry does is check whether your session actually has the tools for opening sessions and sending messages. The official documentation does not list these tools by name, and we have only used them in our own environment, so we cannot promise that everyone has them. If yours does not, the entry tells you so, and you open one session per role yourself instead (Section 17 of `手冊.md`). The rules still work that way.

---

## 🗺️ The Org Chart: Four Posts, and Everyone Minds Their Own

```mermaid
flowchart TB
    U(["User"])
    W["Gate (窗口) | Opens sessions · Returns IDs · Logs your words"]
    M["Steward (總管) | Single point of contact · Splits work · Collects approvals"]
    LA["Line A (線 A) | Does the work · Writes checkpoints"]
    LB["Line B (線 B) | Does the work · Writes checkpoints"]
    S["Aide (幕僚) | Patrols · Keeps the books · Runs the subagent throttle"]

    U -.->|"Where a bakufu starts"| W
    U <-->|"Questions · Decisions · Approvals"| M
    W -->|"Opens tier-1 session"| M
    W -->|"Opens tier-1 session"| LA
    W -->|"Opens tier-1 session"| LB
    W -->|"Opens tier-1 session"| S
    M <-->|"Assignments and reports"| LA
    M <-->|"Assignments and reports"| LB
    S -.->|"Reports anomalies"| M
    S -.->|"Subagent registration and quick check"| LA
    S -.->|"Subagent registration and quick check"| LB
```

| Role | Handles | Stays out of |
|---|---|---|
| **Gate** (窗口) | The first session the user opens; creates the working folder, opens sessions from request files (all at tier 1), sends an agent to do the things only it has the tools for, returns session IDs, and logs word for word what the user says in the Gate session | Doing the work, reading large files, collecting or relaying approvals |
| **Steward** (總管) | The one role that deals with the user; splits up the work, schedules resources, prepares questions and approval sheets, and maintains `00_現況.md` (the status file) | Doing the work itself, opening sessions, committing on behalf of Lines |
| **Line** (線) | The one that does the work; each Line owns one stretch of the job, writes approval sheets, acts only after verifying the user's own words, keeps writing checkpoints, and commits on a working branch | Opening sessions, asking the user questions about the content of the work in its own session (those all go to the Steward) |
| **Aide** (幕僚) | Always on patrol, on a cheaper-tier model; takes check-ins, checks that newly opened sessions are running, checks usage, retitles sessions, archives predecessors, records spending, and runs the subagent throttle for every session | Judging whether content is right, collecting or relaying approvals or the user's words |

> Every session is opened by the **Gate**. However many times the Steward, the Lines, and the Aide rotate, the hierarchy never gets deeper.

---

## 🔥 Farewell, Warring States: How Many of These Five Disasters Have You Lived Through?

- **Context fills up and gets auto-compacted.** The rules you set and the paths you ruled out are quietly squeezed into a vague summary, and the AI starts stepping into traps you banned an hour ago. A bakufu **prepares to hand off at 65% and rotates before 75%** instead of gambling on compaction. The Gate is the one exception: it brings its checkpoint up to date first, you type `/compact`, and it rereads its files before carrying on.
- **A new session remembers nothing.** You explain the background all over again, and whether it knows how far the last one got, or what was promised to whom, is down to luck. A bakufu requires a checkpoint after every step, plus a handoff memo and a briefing file at every rotation, so the thread is picked up from files on disk.
- **Several sessions run at once and nobody can tell which one is current.** The titles look alike, old sessions are still open, and a message pasted into the wrong one sinks without a trace. A bakufu fixes the title format (`★現任 總管N`, "current Steward N"; `勿刪｜窗口`, "do not delete | Gate"), always keeps the three key current IDs on the first line of `00_現況.md`, and archives a session that has handed off once four conditions are met.
- **Your words change shape after two relays.** The Steward condenses them for a Line, or a secondhand paraphrase gets treated as a go-ahead. A bakufu requires everything the user says to be logged word for word in `使用者的話.md` ("the user's words"). For anything that needs approval, the Line doing the work runs `user_words.py` itself first and starts only when it finds the words the user typed.
- **Subagents get launched in droves, and the whole house freezes while still showing `RUNNING`.** Several Lines launch lots of subagents at the same time, connections drop silently, and nobody notices. A bakufu puts the Aide on the subagent throttle: register first, launch once cleared. A five-minute quick check on file write times catches the ones that have stopped.

---

## ✨ Seven House Laws for a Peaceful Reign

1. **Prepare at 65%, rotate before 75%, and the Lines keep running while the Steward rotates**
   Every role uses the same thresholds, and rotating does not require asking the user. (The Gate compacts at the threshold, and rotates only if that does not work.) The Lines carry on while the Steward hands off, and the incoming Steward recaps the key context to the outgoing one before taking over (playbook Section 6).
2. **No secondhand approvals: verify the user's own words before acting**
   Anything over the threshold starts with an approval sheet, and only what is written on it is approved. Even after the user says yes in the Steward's session, the Line doing the work still runs `user_words.py` to check the message the user typed before it acts (playbook Section 7).
3. **A cheaper model as resident Aide, on patrol and on the subagent throttle**
   The Aide checks usage and archiving every 30 minutes, uses local file times every 5 minutes to catch stalls (no API calls), and keeps the number of subagents running at once to 4 for the whole job and 2 per session (playbook Section 12).
4. **Model and effort level follow the table, and exceptions get reviewed**
   The session making the request writes down the values from the table, and the Gate opens with those and specifies both explicitly. Anything that departs from the table needs a reason, and if the Gate disagrees, it compares notes with the Steward for one round first. Opening a Line on a cheaper-tier model takes strong agreement from both (playbook Section 11).
5. **Write everything down, read very little at startup**
   Checkpoints are written after each step, and long reports go into files with only the path and a summary sent along. A new session reads just the few small files it needs, so the back records do not eat its context. The playbook and the shared briefing both come in two layers: read one page first, and fetch a section only when it is needed (playbook Sections 5 and 13).
6. **Signposts for shared resources, and rules for sleeping and waking**
   Before using an external engine or editing a file others also edit, a session signs the occupancy sheet, and each Line commits only the paths it changed on its working branch. If the network is going down or you are stepping away, say 休眠 ("sleep") and work stops and is saved to files. When you return, it resumes after your words have been verified. There are also templates for handing a sleeping job to another AI product and taking it back later (on trial; playbook Sections 4, 9, and 14).
7. **Before dissolving, draw up plans for the next house and have an agent read them cold**
   Before wrapping up or opening the next bakufu, the team writes a startup plan for the new root, a dissolution memo, and a full project record. An agent that took no part then reads them cold to look for dropped threads. No old approval carries over (playbook Section 15).

---

## 🧰 Props for Opening Day: What You Need, and What Happens Without It

| Item | What it is for | Without it |
|---|---|---|
| **Claude Code** | The main environment, used with the `/edo` skill | See the next section, "Can Other AIs Enter the Castle?" |
| **Remote session tools** | `create_session`, `send_message`, `get_session`, `set_session_title`, `archive_session`, `list_events`, and so on (go by the names your environment actually lists); full automation needs them. For how to get them, see "For Full Automation, Turn On Remote Control First" above | The entry tells you it cannot be the Gate. If you have a remote-control server, it asks you to open a new session there; if not, it switches to `開府.md`, and you open one session per role yourself, following Section 17 of `手冊.md` |
| **Python 3.8 or later** | Runs `install.py` and the Python scripts in `scripts/` (standard library only, no packages to install) | All the rules still work; measuring context usage and copying the user's words become manual jobs |
| **macOS (zsh)** | `scripts/activity_check.sh` uses zsh and the macOS forms of `stat` and `date` | This one script does not run on Linux. The Python scripts do not have this restriction, but the whole setup has only been used on macOS so far, and Windows has not been tried. `manual.sh` and `rule.sh` need zsh too; without it, open the file and find the section yourself |

---

## 🔌 Can Other AIs Enter the Castle? A Generic Entry Is Included

This module is built around a **Claude Code skill**. Ways to use it with other tools are provided as an extra.

The repo root has a generic entry that is not tied to any tool, [`開府.md`](開府.md). As long as the AI tool you use can read and write files on your computer, paste one line into a session with it:

```text
讀 <path-to-clone>/開府.md，開幕府做 <your task>
```

*(Meaning: "Read `<path-to-clone>/開府.md` and open a bakufu for `<your task>`.")*

- If the tool can read and write files, open independent sessions by itself, and send messages between them, it follows the same automatic division of work.
- If it can only read and write files, and cannot open sessions or message between them, it uses the manual layering in Section 17 of `手冊.md` and Section 4 of `開府.md`: you open one session per role yourself, paste one line into each telling it to read its briefing file, and messages travel through `紀錄.md` (the log).
- A tool that can only chat and cannot reach your files will not work, because this way of working relies on handing over through files. Section 2 of `開府.md` has the AI check itself first and say so plainly if it cannot do it.
- The scripts in `scripts/` that measure usage, copy the user's words, and run the quick check can only read Claude Code's local transcripts. With other tools, go by the usage the tool itself displays, log the user's words by hand, and have the user confirm approvals in person in the session that will act.

You can also install the entry as a skill. According to each vendor's official documentation as of December 2026, tools such as OpenAI Codex, Google Antigravity, and GitHub Copilot CLI read skills in the `SKILL.md` format from `~/.agents/skills/`, and the same installer can put the entry there:

```bash
python3 bakufu/install.py --skills-dir ~/.agents/skills
```

What you type differs by tool (for example, `$edo` in Codex, `/edo` in Antigravity and Copilot). When the entry finds that it is not running in Claude Code, it switches to `開府.md`. If you installed this way, pass the same `--skills-dir` when you check, update, or uninstall later.

> **Note:** as of the first public release, **neither `開府.md` nor this way of installing has been tested on any tool other than Claude Code**.

---

## 🛠️ Purveyed to the Shogun: Small Tools You Can Take Home Separately

`scripts/` has five small programs you can run directly (plus one shared module), without installing the entry first. The first three only read Claude Code's local transcripts and never modify them; the last two only read the playbook and the detailed rules. None of them needs third-party packages.

Below, replace `<path-to-clone>` with the full path of your clone. A **local ID** is the first eight characters of a transcript's filename (for example, `1a2b3c4d`); `ctx_usage.py` prints it when it measures a session. If a path contains spaces, put the whole path in quotes.

- **Measure context usage** (default thresholds 65% / 75%):
  ```bash
  python3 <path-to-clone>/scripts/ctx_usage.py --list
  ```
  `--list` shows how much each running session has used; add `--cwd <keyword>` to list only those whose working folder contains that text. To measure just one, replace `--list` with its session ID or local ID. If you ask the AI to run it inside a Claude Code session, running it with no arguments measures that session itself. In an ordinary terminal the program cannot tell which session is "itself", so give it an ID or use `--list`. The denominator defaults to 400,000, meaning roughly where auto-compaction happens, not the model's stated maximum. If your sessions auto-compact at a different point (200,000, for example), you must add `--window <number>`, or the thresholds will be off. Adjust the thresholds with `--prep` and `--hand`.

- **Copy out the user's words verbatim** (takes only what the user typed, `origin.kind=human`, and answers given in question boxes):
  ```bash
  python3 <path-to-clone>/scripts/user_words.py 1a2b3c4d --since "2026-12-23 16:30"
  ```
  This prints them for you to look at first. To add them to the end of a file, use `--append <使用者的話.md>` (the file has to exist already; create it from `templates/使用者的話.md`; anything already copied is not copied again). The session about to act uses this to verify that the user typed the approval in person. It also supports `--who` for the name the user goes by, `--label` for the heading, and the environment variables `BAKUFU_WHO` and `BAKUFU_PRIVATE`.

- **The Aide's five-minute quick check** (looks only at when the local transcript files were last written; no API calls):
  ```bash
  cd <your-workspace-root>
  zsh <path-to-clone>/scripts/activity_check.sh 1a2b3c4d 5e6f7a8b
  ```
  The arguments are the local IDs of the sessions you want to check. It shows how long each session's main turn has gone without writing and which subagents have written within the last ten minutes. Run it from the workspace root, because it works out where the transcripts are from the folder you are in. To run it anywhere else, first set the environment variable `BAKUFU_PROJ` to the absolute path of the folder that holds the transcripts. For now this one only runs in zsh on macOS.

- **Fetch one section of the playbook** (no need to read it all):
  ```bash
  zsh <path-to-clone>/scripts/manual.sh 12
  ```
  With no arguments it lists the title and size of every section. Add a keyword (for example, `12 閘門`) to print only the paragraphs of that section that contain it.

- **Fetch one section of a job's detailed rules**:
  ```bash
  zsh <path-to-clone>/scripts/rule.sh <working-folder>/00_細則.md 核准
  ```
  The second argument is text from the section title; leave it out to list the sections. This one is only useful once a bakufu is open and has a working folder.

- **Shared reader module**: `scripts/cc_transcript.py` is the read-only module underneath `ctx_usage.py` and `user_words.py`. It finds Claude Code's local transcripts and parses them line by line, and is not meant to be run by itself.

---

## 🚀 A New Domain Opens: Lay Down House Rules for Your Workspace

You can skip this part: just type `/edo`, and the entry asks a few questions and writes the settings page for you using the defaults. If you would rather see what can be adjusted and settle it yourself first, follow the three steps below.

1. Copy [`套用_範例.md`](套用_範例.md) to `套用_<your-workspace>.md` (keep it in the same folder) and replace its **22 adjustable parameters** with your own values, row by row: what to call you, approval thresholds, outward-facing actions, off-limits paths, and so on. To keep a default, write 「照預設」 ("use the default").
2. Add a line headed 「開工先判斷規模」 ("judge the size before starting") to your workspace's rules file (such as `CLAUDE.md` or `AGENTS.md`), so that a new session handed a big job asks you more reliably whether to open a bakufu before it starts. (With the entry installed, it will usually ask anyway; a tool without skills only learns that this way of working exists from this line. A ready-made line is in Section 4 of `套用_範例.md`, and this corresponds to the last three steps of Section 16 of `手冊.md`.)
3. From then on, the Gate copies this page of parameters into that job's `00_細則.md` (the detailed rules) every time work starts; the "do not touch" list goes into `00_共同須知.md` (the shared briefing).

The `套用_*.md` files you write are not tracked by git, so a later `git pull` that updates the playbook and templates will not conflict with them.

---

## 🔄 Easy to Update, and Just as Easy to Leave

To update, pull the new version and run the installer again:

```bash
cd <path-to-clone>
git pull
python3 install.py
```

`install.py` supports only these four options:

| Option | What it does |
|---|---|
| `--check` | Shows whether the entry is installed and whether it is the same version as this copy of the repo (looks only, changes nothing, does not use the network) |
| `--uninstall` | Removes the entry this installer installed (anything placed there by hand is not deleted) |
| `--skills-dir <dir>` | Installs into the skills folder you specify (for example, a project's `.claude/skills`). If you installed this way, pass the same `--skills-dir` for `--check`, updates, and `--uninstall` as well |
| `--force` | If the destination already has an entry of the same name that this installer did not install, moves the old one outside the skills folder and keeps it there, then installs the new one |

If the environment variable `CLAUDE_CONFIG_DIR` is set, the default destination is `skills/` under that folder, and the programs in `scripts/` look for transcripts under it too.

---

## 🏮 The Edo Comparison Chart (for Fun)

| What the bakufu does | What it resembles in Edo Japan | Why |
|---|---|---|
| A cheaper model as resident Aide, on patrol every 30 minutes with a quick check every 5 | **Metsuke / ōmetsuke** (目付／大目付), the inspectors | Their job is to look for anyone overstepping or stalled. They report what they find and do not make decisions for others |
| The "do not touch" list and `00_共同須知.md` | **Buke shohatto** (武家諸法度), the laws for the warrior houses | Written law comes first when the house opens: the lines not to be crossed, in black and white |
| Prepare at 65% of context, rotate before 75% | **Tsukiban** (月番制), the monthly duty roster | Senior councillors and magistrates took turns on duty, so no one person had to tough it out alone (in Edo the same people took turns; here the post passes to a new session) |
| Checkpoints after every step, with `使用者的話.md` and `紀錄.md` kept in full | **Yūhitsu** (右筆), the scribes | Government ran on dedicated clerks writing and filing, so whoever came next could open the books and pick up the story |
| An approval sheet for anything over the threshold, and the user's own words verified before acting | **Shuinjō** (朱印狀), the vermilion-seal letters | Hearsay does not count; only a document issued by the highest authority does (the originals covered trade and landholdings; this borrows the spirit) |
| Subagents registered with the Aide first and launched only once cleared | **Sekisho and tsūkō tegata** (關所與通行手形), the barrier stations and travel passes | To move people, you go through the barrier and get your pass first, so they do not all pour out at once and block the road |

---

## 🧭 Honest Notes: Cost, Limits, Origin

**What to use it for, and what not to**
Section 1 of `手冊.md` defines a "medium-to-large job" with four conditions, and a bakufu is worth considering only if at least one of them holds: two or more Lines are needed at the same time; one session is not expected to finish, so there will be a rotation; the job runs over several days or has to wait for someone else to deliver; or batches of agents or whole workflows will run more than once. **Do not use it for small jobs.** As measured in actual use, every additional rotation costs about **100,000 tokens** just to read the startup files. For changing a small script, fixing a figure, or answering a question, a single session is faster and cheaper.

**Default limits and thresholds**
The defaults in the playbook lean conservative: no more than **8** live sessions for one job; no more than **4** subagents running at once for the whole job and **2** per session, which the Steward can raise to 7 at most. At 8 sessions or 7 subagents, nothing more may be opened: the playbook treats these two numbers as hard limits, and a workspace can only set lower ones. Having **4 or more** working agents running at once, an estimated cost above **US$50**, or running a whole workflow all require the user's approval by default. This way of working is not guaranteed to save money, nor to be faster than a single session. What you get in exchange is long work that can be handed over and picked up again, and a record to consult when something goes wrong.

**Known limitations**
- Everything described here is a rule written for the AI to follow, not something a program enforces. "Verify the user's own words before acting" and "rotate at the threshold" depend on the AI doing what the playbook says. When it does not, what you have is the record left in the files, which you can look back through. It is not a lock that can stop the AI.
- The fully automatic flow depends on Claude Code's remote session tools. Without them, you have to open sessions and paste in the briefing files by hand.
- Newly opened sessions run under your own permission settings. If those require a person to allow every action, a session nobody is watching will stop there and wait, and from the outside it looks as if it has stalled.
- When the Gate fills up, you have to type `/compact` in the Gate session yourself and let the Steward know. This has been done once, with one Gate. Rules in the playbook marked 〔試行〕 ("on trial") or 〔未驗〕 ("not verified") have not been used enough, or not been checked, yet; the list is at the end of Section 2.
- The context denominator defaults to 400,000 (roughly where auto-compaction happens, not the model's stated maximum), and the entry does not ask what yours is. If it is not that number, write it in row 5 of the settings page and add `--window` when measuring.
- Everything in `scripts/` except `manual.sh` and `rule.sh` is tied to Claude Code's local transcript format. With other tools, both usage and verification of the user's words have to be done by hand.
- The generic entry `開府.md` has not been tested on other vendors' tools as of the first public release.
- The playbook is written for local Claude Code plus remote sessions. A purely cloud-based session cannot read an entry and playbook installed on your own machine; this has not been tried.
- The whole setup has only been used on macOS. `scripts/activity_check.sh` does not run on Linux, and Windows has not been tried.
- The playbook, templates, and entries are all written in Chinese.
- The model tiers in Section 11 of the playbook are currently assigned by the nature of the task. Which tier is the most economical has not been settled by measurement.

**Origin**
This is a way of working that one person arrived at through heavy use of Claude Code for their own work. It took shape after a trial in December 2026 and was then organized, following that person's habits, into a reusable module. Entries in the playbook marked `〔使用者定〕` ("set by the user") are personal choices made at the time, and you are free to change them when you use it. Put your changes in your own `套用_<your-workspace>.md` (each workspace has 22 adjustable parameters) instead of editing `手冊.md` directly, so that a later `git pull` does not conflict.

---

## 📂 The Bakufu Archive: What Is in the Box

| Path | Description |
|---|---|
| `install.py` | Installer; puts the `/edo` entry into `~/.claude/skills/edo/` and writes in the path of your clone |
| [`手冊_綱要.md`](手冊_綱要.md) | One-page outline of the playbook; the AI reads this first |
| [`手冊.md`](手冊.md) | The playbook: the full rules (17 sections), fetched one section at a time |
| [`skill/edo/SKILL.md`](skill/edo/SKILL.md) | The `/edo` skill entry for Claude Code |
| [`開府.md`](開府.md) | Generic entry not tied to any tool (an extra) |
| [`套用_範例.md`](套用_範例.md) | Sample workspace settings page (with the 22 adjustable parameters and the line for your rules file) |
| `templates/` | 27 Markdown templates (shared briefing, detailed rules, the Gate's one-page briefing, request file for the Gate, status, table of Lines, approval sheet, briefing files for each role, handoff, patrol, handing a job to another product and taking it back, dissolution, and so on) |
| [`scripts/ctx_usage.py`](scripts/ctx_usage.py) | Reads Claude Code's local transcripts and works out a session's context usage |
| [`scripts/user_words.py`](scripts/user_words.py) | Copies out, word for word, the messages the user typed and their question-box answers, for verifying approvals |
| [`scripts/cc_transcript.py`](scripts/cc_transcript.py) | Read-only module shared by `ctx_usage.py` and `user_words.py` |
| [`scripts/activity_check.sh`](scripts/activity_check.sh) | The Aide's five-minute quick check; looks at when local transcripts were last written |
| [`scripts/manual.sh`](scripts/manual.sh) | Prints one section of the playbook |
| [`scripts/rule.sh`](scripts/rule.sh) | Prints one section of a job's detailed rules |
| [`變更紀錄.md`](變更紀錄.md) | Changelog |
| [`README.md`](README.md) | The Traditional Chinese README |
| [`LICENSE`](LICENSE) | License terms (MIT) |

---

## 📄 License: MIT, So Help Yourself

[MIT](LICENSE). Use it, modify it, and redistribute it freely, as long as you keep the copyright notice. It comes with no warranty of any kind.
