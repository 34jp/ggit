#!/usr/bin/env python3
# g (ggit) - git, but easier / git, aber einfacher
# Author: 34jp
import json
import os
import subprocess
import sys

VERSION = "1.3.0"

# ---------------------------------------------------------------- config

def config_path():
    if os.name == "nt":
        base = os.environ.get("APPDATA", os.path.expanduser("~"))
    else:
        base = os.environ.get("XDG_CONFIG_HOME", os.path.expanduser("~/.config"))
    return os.path.join(base, "ggit", "config.json")

def load_config():
    try:
        with open(config_path(), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}

def save_config(cfg):
    p = config_path()
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2)

# ---------------------------------------------------------------- texts

T = {
    "en": {
        "help": """g - git, but easier.

  g push [msg]        add -A + auto commit message from the diff + push
  g pull              git pull (with --rebase --autostash)
  g create [name]     new GitHub repo from this folder (private, --public)
  g delete <repo>     delete a GitHub repo, asks first
  g traffic [--all]   clones / views / referrers of the last 14 days
  g undo              undo last commit (changes are kept)
  g lang              change language
  g version           show version
  g <anything else>   passed straight to git

Author: 34jp""",
        "no_repo": "Not a git repo. Run 'g create' or 'git init' first.",
        "commit": "Commit: {}",
        "nothing": "Nothing new to commit, only pushing.",
        "risky": "Warning: {} is a whole system folder. Really upload EVERYTHING in it? (yes/no): ",
        "aborted": "Aborted.",
        "delete_usage": "Usage: g delete <repo>  (e.g. g delete testrepo)",
        "delete_confirm": "REALLY delete repo '{}' on GitHub? Type the name again: ",
        "undo_done": "Last commit undone. If it was already pushed: 'g push' makes a new one,\nor 'git push --force-with-lease' overwrites the old one on GitHub.",
        "tr_title": "== {} (last 14 days) ==",
        "tr_clones": "Clones:",
        "tr_views": "Views:",
        "tr_refs": "Referrers:",
        "tr_uniq": "unique",
        "tr_repo": "Repo",
        "lang_set": "Language set to English. Change it anytime with 'g lang'.",
        "yes": ("yes", "y"),
    },
    "de": {
        "help": """g - git, aber einfacher.

  g push [msg]        add -A + Auto-Commit-Message aus dem Diff + push
  g pull              git pull (mit --rebase --autostash)
  g create [name]     neues GitHub-Repo aus dem Ordner (privat, --public)
  g delete <repo>     GitHub-Repo loeschen, fragt vorher nach
  g traffic [--all]   Clones / Views / Referrer der letzten 14 Tage
  g undo              letzten Commit zuruecknehmen (Aenderungen bleiben)
  g lang              Sprache aendern
  g version           Version anzeigen
  g <alles andere>    wird 1:1 an git weitergegeben

Autor: 34jp""",
        "no_repo": "Kein Git-Repo hier. Erst 'g create' oder 'git init'.",
        "commit": "Commit: {}",
        "nothing": "Nichts Neues zum Committen, pushe nur.",
        "risky": "Achtung: {} ist ein ganzer System-Ordner. Wirklich ALLES darin hochladen? (ja/nein): ",
        "aborted": "Abgebrochen.",
        "delete_usage": "Benutzung: g delete <repo>  (z. B. g delete testrepo)",
        "delete_confirm": "Repo '{}' auf GitHub WIRKLICH loeschen? Tipp den Namen nochmal: ",
        "undo_done": "Letzter Commit zurueckgenommen. Wenn er schon gepusht war: 'g push' macht einen neuen,\noder 'git push --force-with-lease' ueberschreibt den alten auf GitHub.",
        "tr_title": "== {} (letzte 14 Tage) ==",
        "tr_clones": "Clones:",
        "tr_views": "Views:",
        "tr_refs": "Referrer:",
        "tr_uniq": "verschiedene",
        "tr_repo": "Repo",
        "lang_set": "Sprache auf Deutsch gestellt. Aendern jederzeit mit 'g lang'.",
        "yes": ("ja", "j", "yes", "y"),
    },
}

LANG = "en"

def t(key, *a):
    s = T[LANG][key]
    return s.format(*a) if a else s

def choose_language():
    global LANG
    print("ggit setup")
    print("  1) English")
    print("  2) Deutsch")
    while True:
        try:
            c = input("Language / Sprache [1/2]: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            sys.exit(1)
        if c in ("1", "en", "english"):
            LANG = "en"
            break
        if c in ("2", "de", "deutsch", "german"):
            LANG = "de"
            break
    cfg = load_config()
    cfg["lang"] = LANG
    save_config(cfg)
    print(t("lang_set"))
    print()

# ---------------------------------------------------------------- helpers

def run(cmd, capture=False, check=True):
    r = subprocess.run(cmd, text=True, capture_output=capture)
    if check and r.returncode != 0:
        if capture and r.stderr:
            print(r.stderr.strip())
        sys.exit(r.returncode)
    return r.stdout.strip() if capture else r.returncode

def ok(cmd):
    return subprocess.run(cmd, text=True, capture_output=True).returncode == 0

def in_repo():
    return ok(["git", "rev-parse", "--is-inside-work-tree"])

def short(path):
    return os.path.basename(path) or path

def make_message():
    # commit messages stay English, like git itself
    out = run(["git", "diff", "--cached", "--name-status"], capture=True)
    if not out:
        return None
    added, changed, deleted, renamed = [], [], [], []
    for line in out.splitlines():
        parts = line.split("\t")
        s = parts[0]
        if s.startswith("A"):
            added.append(short(parts[1]))
        elif s.startswith("D"):
            deleted.append(short(parts[1]))
        elif s.startswith("R"):
            renamed.append(f"{short(parts[1])} -> {short(parts[2])}")
        else:
            changed.append(short(parts[-1]))

    def fmt(verb, items):
        if not items:
            return None
        if len(items) <= 3:
            return f"{verb} {', '.join(items)}"
        return f"{verb} {', '.join(items[:3])} +{len(items) - 3} more"

    pieces = [p for p in (fmt("Add", added), fmt("Update", changed),
                          fmt("Delete", deleted), fmt("Rename", renamed)) if p]
    msg = "; ".join(pieces)
    stat = run(["git", "diff", "--cached", "--shortstat"], capture=True)
    if stat:
        msg += f"\n\n{stat}"
    return msg

def gh_json(path):
    r = subprocess.run(["gh", "api", path], text=True, capture_output=True)
    if r.returncode != 0:
        return None
    return json.loads(r.stdout)

def gh_user():
    return run(["gh", "api", "user", "--jq", ".login"], capture=True)

def risky_dir():
    cwd = os.path.realpath(os.getcwd())
    home = os.path.realpath(os.path.expanduser("~"))
    bad = {home, os.path.realpath("/")}
    for d in ("Downloads", "Desktop", "Documents", "Dokumente",
              "Schreibtisch", "Bilder", "Pictures"):
        bad.add(os.path.join(home, d))
    return cwd in bad

# ---------------------------------------------------------------- commands

def cmd_push(args):
    if not in_repo():
        sys.exit(t("no_repo"))
    run(["git", "add", "-A"])
    msg = " ".join(args) if args else make_message()
    if msg:
        print(t("commit", msg.splitlines()[0]))
        run(["git", "commit", "-q", "-m", msg])
    else:
        print(t("nothing"))
    branch = run(["git", "branch", "--show-current"], capture=True)
    if ok(["git", "rev-parse", "--abbrev-ref", "@{u}"]):
        run(["git", "push"])
    else:
        run(["git", "push", "-u", "origin", branch])

def cmd_pull(args):
    run(["git", "pull", "--rebase", "--autostash", *args])

def cmd_create(args):
    if risky_dir():
        ans = input(t("risky", os.getcwd()))
        if ans.strip().lower() not in t("yes"):
            sys.exit(t("aborted"))
    pos = [a for a in args if not a.startswith("--")]
    name = pos[0] if pos else os.path.basename(os.getcwd())
    vis = "--public" if "--public" in args else "--private"
    if not in_repo():
        run(["git", "init", "-q", "-b", "main"])
    run(["git", "add", "-A"])
    if not ok(["git", "rev-parse", "HEAD"]):
        run(["git", "commit", "-q", "--allow-empty", "-m", "Initial commit"])
    run(["gh", "repo", "create", name, vis, "--source", ".", "--push"])

def cmd_delete(args):
    if not args:
        sys.exit(t("delete_usage"))
    repo = args[0]
    ans = input(t("delete_confirm", repo))
    if ans.strip() != repo:
        sys.exit(t("aborted"))
    run(["gh", "repo", "delete", repo, "--yes"])

def cmd_undo(args):
    run(["git", "reset", "--soft", "HEAD~1"])
    print(t("undo_done"))

def show_traffic(repo):
    clones = gh_json(f"repos/{repo}/traffic/clones") or {}
    views = gh_json(f"repos/{repo}/traffic/views") or {}
    refs = gh_json(f"repos/{repo}/traffic/popular/referrers") or []
    u = t("tr_uniq")
    print(t("tr_title", repo))
    print(t("tr_clones"))
    print(f"  {clones.get('count', 0)}  ({clones.get('uniques', 0)} {u})")
    print(t("tr_views"))
    print(f"  {views.get('count', 0)}  ({views.get('uniques', 0)} {u})")
    print(t("tr_refs"))
    if refs:
        for ref in refs:
            print(f"  {ref['referrer']}: {ref['count']}  ({ref['uniques']} {u})")
    else:
        print("  0")
    print()

def cmd_traffic(args):
    if "--all" in args:
        me = gh_user()
        names = run(["gh", "repo", "list", me, "--limit", "200",
                     "--json", "name", "--jq", ".[].name"], capture=True).split()
        rows = []
        for n in names:
            c = gh_json(f"repos/{me}/{n}/traffic/clones") or {}
            v = gh_json(f"repos/{me}/{n}/traffic/views") or {}
            rows.append((n, c.get("count", 0), c.get("uniques", 0),
                         v.get("count", 0), v.get("uniques", 0)))
        rows.sort(key=lambda r: (r[2], r[4]), reverse=True)
        w = max([len(r[0]) for r in rows] + [4])
        print(f"{t('tr_repo'):<{w}}  Clones (uniq)  Views (uniq)")
        for n, c, cu, v, vu in rows:
            print(f"{n:<{w}}  {c:>6} ({cu:>3})   {v:>5} ({vu:>3})")
        return
    if args:
        repo = args[0] if "/" in args[0] else gh_user() + "/" + args[0]
    else:
        repo = run(["gh", "repo", "view", "--json", "nameWithOwner",
                    "--jq", ".nameWithOwner"], capture=True)
    show_traffic(repo)

def cmd_lang(args):
    choose_language()

def cmd_version(args):
    print(f"g (ggit) {VERSION}")

COMMANDS = {
    "push": cmd_push, "pull": cmd_pull, "create": cmd_create,
    "delete": cmd_delete, "undo": cmd_undo, "traffic": cmd_traffic,
    "lang": cmd_lang, "version": cmd_version, "--version": cmd_version,
}

# ---------------------------------------------------------------- main

def main():
    global LANG
    cfg = load_config()
    if cfg.get("lang") in T:
        LANG = cfg["lang"]
    elif sys.stdin.isatty() and (len(sys.argv) < 2 or sys.argv[1] != "lang"):
        choose_language()

    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help", "help"):
        print(t("help"))
        return
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd in COMMANDS:
        COMMANDS[cmd](args)
    else:
        sys.exit(subprocess.run(["git", cmd, *args]).returncode)

if __name__ == "__main__":
    main()
