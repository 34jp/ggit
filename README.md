# ggit

**g - git, aber einfacher.** One command instead of three.

```
g push            # add + auto commit message from the diff + push
g pull            # pull --rebase --autostash
g create [name]   # new GitHub repo from the current folder (private, --public for public)
g delete <repo>   # delete a GitHub repo (asks for confirmation)
g undo            # undo last commit, keep changes
g <anything>      # passed straight to git
```

This repo was created and pushed with `g` itself.

## Install

**Arch Linux (pacman package):**
```
git clone https://github.com/34jp/ggit && cd ggit
makepkg -si
```

**Other Linux / macOS:**
```
git clone https://github.com/34jp/ggit && cd ggit
./install.sh
```

**Windows (PowerShell):**
```
git clone https://github.com/34jp/ggit; cd ggit
powershell -ExecutionPolicy Bypass -File install.ps1
```

Needs: Python 3, git, GitHub CLI (`gh auth login` once).
For `g delete`: `gh auth refresh -s delete_repo` once.

## Uninstall

- Arch: `sudo pacman -R ggit`
- Linux/macOS: `./uninstall.sh`
- Windows: `powershell -ExecutionPolicy Bypass -File uninstall.ps1`

## License

MIT (c) 34dev
