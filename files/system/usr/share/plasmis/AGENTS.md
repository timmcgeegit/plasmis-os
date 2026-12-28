# Plasmis OS — Agent Operations Contract

> Baked into `/usr/share/plasmis/AGENTS.md` and versioned with the OS image.
> Read this file before modifying desktop settings, troubleshooting, or proposing changes.

## 1. Architecture at a Glance
- **Immutable Host:** Universal Blue Aurora (`bootc`), read-only `/usr`. Updates run automatically via `uupd.timer` (manual: `ujust update`). OS rollback: `sudo bootc rollback`.
- **Layered KDE Defaults (`XDG_CONFIG_DIRS`):** Image defaults live read-only in `/usr/share/plasmis/xdg/` (prepended via `/usr/lib/environment.d/90-plasmis.conf`). User edits in `~/.config/` always win.
- **Per-User Config History:** `~/.local/share/plasmis/config-history/` is a local Git repo snapshotting `~/.config/k*rc`, `kdeglobals`, `plasma-org.kde.plasma.desktop-appletsrc`, and `~/.config/plasmis/` automatically via `plasmis-config-git.timer`.

## 2. Iron Rules for AI Agents
1. **Diagnose first, propose before mutating.** Start every troubleshooting session with `plasmis doctor --json`.
2. **Never blindly overwrite `$HOME` configs or run `--yes` on destructive layout switches without explicit user approval.**
3. **Always inspect user config history before guessing:** Run `git -C ~/.local/share/plasmis/config-history log -n 10 --stat` or `git -C ~/.local/share/plasmis/config-history diff HEAD~1` to see what changed and when.
4. **Never hand-edit `plasma-org.kde.plasma.desktop-appletsrc` directly** unless reverting a known-good snapshot via `plasmis undo`.
5. **Respect `kglobalacceld`:** Global shortcuts are held in memory by `kglobalacceld`; do not assume writing `~/.config/kglobalshortcutsrc` with `kwriteconfig6` takes effect live. Read live bindings via `plasmis cheatsheet --live` (`org.kde.kglobalaccel` D-Bus).
6. **Never copy or send `doctor` output externally without letting the user review the redaction preview.**

## 3. Safe Operator Verbs
- `plasmis doctor --json` — Read-only sanitized health + config-diff report.
- `plasmis theme list` / `plasmis theme set <name>` — Switch semantic color theme (KDE + Konsole).
- `plasmis mode everyday|power` — Explicit guarded Look-and-Feel layout switch (snapshots config before `--resetLayout`).
- `plasmis cheatsheet` — Print active shortcuts (live D-Bus with static fallback).
- `plasmis snapshot "reason"` / `plasmis undo` — Save or revert a KDE config checkpoint.
- `ujust update` / `sudo bootc rollback` — Host OS update & rollback.
