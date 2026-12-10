#!/usr/bin/env python3
"""
g - git, aber einfacher.

  g push [msg]        add -A + Auto-Commit-Message aus dem Diff + push
  g pull              git pull (mit --rebase --autostash)
  g create [name]     neues GitHub-Repo aus dem aktuellen Ordner (gh)
  g delete <repo>     GitHub-Repo loeschen (gh), mit Bestaetigung
  g traffic [--all]   Clones/Views/Referrer der letzten 14 Tage
  g undo              letzten Commit zuruecknehmen (Aenderungen bleiben)
  g version           Version anzeigen
  g <alles andere>    wird 1:1 an git weitergegeben

Author: 34jp
"""
VERSION = "1.2.0"
import subprocess
import sys
import os

def run(cmd, capture=False, check=True):
    r = subprocess.run(cmd, text=True, capture_output=capture)
    if check and r.returncode != 0:
        if capture and r.stderr:
            print(r.stderr.strip())
        sys.exit(r.returncode)
    return r.stdout.strip() if capture else r.returncode

def in_repo():
    r = subprocess.run(["git", "rev-parse", "--is-inside-work-tree"],
                       text=True, capture_output=True)
    return r.returncode == 0

def short(path):
    return os.path.basename(path) or path

def make_message():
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

def cmd_push(args):
    if not in_repo():
        sys.exit("Kein Git-Repo hier. Erst 'g create' oder 'git init'.")
    run(["git", "add", "-A"])
    msg = " ".join(args) if args else make_message()
    if msg:
        print(f"Commit: {msg.splitlines()[0]}")
        run(["git", "commit", "-q", "-m", msg])
    else:
        print("Nichts Neues zum Committen, pushe nur.")
    branch = run(["git", "branch", "--show-current"], capture=True)
    has_upstream = subprocess.run(
        ["git", "rev-parse", "--abbrev-ref", "@{u}"],
        text=True, capture_output=True).returncode == 0
    if has_upstream:
        run(["git", "push"])
    else:
        run(["git", "push", "-u", "origin", branch])

def cmd_pull(args):
    run(["git", "pull", "--rebase", "--autostash", *args])

def risky_dir():
    cwd = os.path.realpath(os.getcwd())
    home = os.path.realpath(os.path.expanduser("~"))
    bad = {home, os.path.realpath("/")}
    for d in ("Downloads", "Desktop", "Documents", "Dokumente", "Schreibtisch", "Bilder", "Pictures"):
        bad.add(os.path.join(home, d))
    return cwd in bad

def cmd_create(args):
    if risky_dir():
        ans = input(f"Achtung: {os.getcwd()} ist ein ganzer System-Ordner. Wirklich ALLES darin hochladen? (ja/nein): ")
        if ans.strip().lower() not in ("ja", "j", "yes", "y"):
            sys.exit("Abgebrochen.")
    args = [a for a in args]
    pos = [a for a in args if not a.startswith("--")]
    name = pos[0] if pos else os.path.basename(os.getcwd())
    vis = "--private"
    if "--public" in args:
        vis = "--public"
    if not in_repo():
        run(["git", "init", "-q", "-b", "main"])
    run(["git", "add", "-A"])
    has_commit = subprocess.run(["git", "rev-parse", "HEAD"],
                                text=True, capture_output=True).returncode == 0
    if not has_commit:
        run(["git", "commit", "-q", "--allow-empty", "-m", "Initial commit"])
    run(["gh", "repo", "create", name, vis, "--source", ".", "--push"])

def cmd_delete(args):
    if not args:
        sys.exit("Benutzung: g delete <repo>  (z. B. g delete testrepo)")
    repo = args[0]
    ans = input(f"Repo '{repo}' auf GitHub WIRKLICH loeschen? Tipp den Namen nochmal: ")
    if ans.strip() != repo:
        sys.exit("Abgebrochen.")
    run(["gh", "repo", "delete", repo, "--yes"])

def cmd_undo(args):
    run(["git", "reset", "--soft", "HEAD~1"])
    print("Letzter Commit zurueckgenommen. Wenn er schon gepusht war: danach 'g push' macht einen neuen,")
    print("oder 'git push --force-with-lease' ueberschreibt den alten auf GitHub.")

def gh_json(path):
    import json
    r = subprocess.run(["gh", "api", path], text=True, capture_output=True)
    if r.returncode != 0:
        return None
    return json.loads(r.stdout)

def show_traffic(repo):
    clones = gh_json(f"repos/{repo}/traffic/clones") or {}
    views = gh_json(f"repos/{repo}/traffic/views") or {}
    refs = gh_json(f"repos/{repo}/traffic/popular/referrers") or []
    print(f"== {repo} (letzte 14 Tage) ==")
    print("Clones:")
    print(f"  {clones.get('count', 0)}  ({clones.get('uniques', 0)} verschiedene)")
    print("Views:")
    print(f"  {views.get('count', 0)}  ({views.get('uniques', 0)} verschiedene)")
    print("Referrer:")
    if refs:
        for ref in refs:
            print(f"  {ref['referrer']}: {ref['count']}  ({ref['uniques']} verschiedene)")
    else:
        print("  0")
    print()

def cmd_traffic(args):
    if "--all" in args:
        me = run(["gh", "api", "user", "--jq", ".login"], capture=True)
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
        print(f"{'Repo':<{w}}  Clones (uniq)  Views (uniq)")
        for n, c, cu, v, vu in rows:
            print(f"{n:<{w}}  {c:>6} ({cu:>3})   {v:>5} ({vu:>3})")
        return
    if args:
        repo = args[0] if "/" in args[0] else \
            run(["gh", "api", "user", "--jq", ".login"], capture=True) + "/" + args[0]
    else:
        repo = run(["gh", "repo", "view", "--json", "nameWithOwner",
                    "--jq", ".nameWithOwner"], capture=True)
    show_traffic(repo)

def cmd_version(args):
    print(f"g (ggit) {VERSION}")

COMMANDS = {"traffic": cmd_traffic, "undo": cmd_undo, "version": cmd_version, "--version": cmd_version,"push": cmd_push, "pull": cmd_pull,
            "create": cmd_create, "delete": cmd_delete}

def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help", "help"):
        print(__doc__)
        return
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd in COMMANDS:
        COMMANDS[cmd](args)
    else:
        sys.exit(subprocess.run(["git", cmd, *args]).returncode)

if __name__ == "__main__":
    main()
