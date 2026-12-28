# Plasmis OS

An opinionated, AI-friendly, 100% native **KDE Plasma 6.8** desktop image built on **Universal Blue Aurora (`bootc`)** and **BlueBuild**—designed for Tim (Power Mode) and friends, family, and Lumis teammates (Everyday Mode).

> **Why "Plasmis"?** A mashup of **Plasma** + **Lumis** (parallel to Omarchy's *Omakase + Arch* rhythm, with zero trademark overlap). All branding constants are centralized so renaming later is trivial.

## Design Pillars (Council-Vetted v2)

1. **Immutable & Boring Underneath:** Single universal base (`ghcr.io/ublue-os/aurora:stable` + `aurora-nvidia-open:stable`) with zero external Copr RPMs on the security-update critical path. Automatic background updates via Aurora's `uupd` + staged `:testing` (canary) → `:stable` (fleet) promotion.
2. **Native KConfig Cascade (`XDG_CONFIG_DIRS`):** Defaults ship read-only in `/usr/share/plasmis/xdg/` and cascade underneath `~/.config/`. User GUI edits always win—zero clobbering, clean OS-default upgrades across `bootc` updates.
3. **Per-User Config Git History (`plasmis-config-git.timer`):** Tracks `~/.config/k*rc`, `kdeglobals`, and Plasma layout files in a local Git repo for instant undo (`plasmis undo`), true rollback paired with `bootc rollback`, and AI-readable diffs (`git log -p`).
4. **Dual-Mode Native Plasma 6.8:**
   - **Everyday Mode:** 28px compact top bar + floating auto-hide dock + stock KRunner + Breeze + RustDesk for effortless family/Lumis support.
   - **Power Mode:** 28px compact top bar only (no dock) + keyboard cheat sheet + Distrobox/Homebrew dev tooling.
5. **AI-Native "Glass Box":** Baked-in `/usr/share/plasmis/AGENTS.md` + `plasmis doctor --json` (with mandatory redaction preview before `--copy`) + `colors.toml` (Omarchy 4 semantic theme format) compiler.

## Quickstart

### 1. Run Gate 0 on a Stock Aurora 45 VM First
Before pushing or rebasing, run the 4-point verification spike inside a stock Aurora 45 VM:
```bash
bash scripts/gate0-vm-spike.sh
```

### 2. Run Local Unit & Schema Tests
```bash
python3 -m unittest discover -s tests -v
```

### 3. Build & Promote (GitHub Actions / BlueBuild)
1. Create a GitHub repo and generate cosign keys (`bluebuild generate-signing-key` or `cosign generate-key-pair`), storing the private key as `SIGNING_SECRET` and committing `cosign.pub`.
2. Push to `main` → `.github/workflows/build-testing.yml` builds and signs `ghcr.io/<owner>/plasmis:testing` (and `plasmis-nvidia:testing`).
3. Rebase your canary VM/laptop:
   ```bash
   sudo bootc switch ghcr.io/<owner>/plasmis:testing
   ```
4. After 3–7 days of clean daily driving, trigger `.github/workflows/promote-stable.yml` manually to promote the tested digest to `:stable` for family/Lumis machines.
5. Generate an installer ISO from `:stable`:
   ```bash
   sudo bluebuild generate-iso --iso-name plasmis-stable.iso image ghcr.io/<owner>/plasmis:stable
   ```

## License & Attribution

- Plasmis OS configuration, scripts, and tooling are released under the [MIT License](LICENSE).
- Semantic `colors.toml` theme format compatibility inspired by Omarchy (`omacom/omarchy`, MIT License) and Plasmarchy (`majesticio/plasmarchy`). Plasmis is an independent project and is not affiliated with Omacom Foundation.
