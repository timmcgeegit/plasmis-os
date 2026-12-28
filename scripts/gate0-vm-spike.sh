#!/usr/bin/env bash
# Plasmis OS — Gate 0 Verification Spike for a stock Aurora 45 VM.
# Run inside a graphical Plasma 6 Wayland session on stock Aurora BEFORE rebasing.
set -euo pipefail

LOG_FILE="${HOME}/plasmis-gate0-$(date +%Y%m%d-%H%M%S).log"
exec > >(tee -a "${LOG_FILE}") 2>&1

echo "============================================================"
echo "Plasmis OS — Gate 0 VM Spike ($(date -Is))"
echo "Log file: ${LOG_FILE}"
echo "============================================================"

echo ""
echo "[1/4] Host & Aurora Baseline"
uname -a
plasmashell --version || true
bootc status 2>/dev/null | head -n 20 || true
echo "uupd.timer: $(systemctl is-active uupd.timer 2>/dev/null || true)"
echo "tailscale:  $(tailscale --version 2>/dev/null | head -n 1 || echo 'missing')"
echo "ujust:      $(command -v ujust || echo 'missing')"

echo ""
echo "[2/4] Test XDG_CONFIG_DIRS KConfig Cascade (non-destructive)"
TMP_XDG="$(mktemp -d /tmp/plasmis-gate0-xdg.XXXXXX)"
trap 'rm -rf "${TMP_XDG}"' EXIT
cat > "${TMP_XDG}/plasmis_gate0_testrc" <<'EOF'
[Gate0]
CascadeKey=from-system-default
OverrideKey=from-system-default
EOF

XDG_CONFIG_DIRS="${TMP_XDG}:/etc/xdg" kreadconfig6 --file plasmis_gate0_testrc --group Gate0 --key CascadeKey
VAL="$(XDG_CONFIG_DIRS="${TMP_XDG}:/etc/xdg" kreadconfig6 --file plasmis_gate0_testrc --group Gate0 --key CascadeKey)"
if [ "${VAL}" = "from-system-default" ]; then
    echo "PASS: KConfig reads cascaded default from XDG_CONFIG_DIRS."
else
    echo "FAIL: Expected 'from-system-default', got '${VAL}'"
fi

# Verify user override wins without mutating system default
kwriteconfig6 --file plasmis_gate0_testrc --group Gate0 --key OverrideKey "from-user-home"
OVERRIDE_VAL="$(XDG_CONFIG_DIRS="${TMP_XDG}:/etc/xdg" kreadconfig6 --file plasmis_gate0_testrc --group Gate0 --key OverrideKey)"
rm -f "${HOME}/.config/plasmis_gate0_testrc"
if [ "${OVERRIDE_VAL}" = "from-user-home" ]; then
    echo "PASS: User ~/.config override takes precedence over XDG_CONFIG_DIRS."
else
    echo "FAIL: Expected 'from-user-home', got '${OVERRIDE_VAL}'"
fi

echo ""
echo "[3/4] Test org.kde.kglobalaccel Live D-Bus Introspection"
if command -v qdbus6 >/dev/null 2>&1; then
    COMPS="$(qdbus6 org.kde.kglobalaccel /kglobalaccel org.kde.KGlobalAccel.allComponents 2>&1 || true)"
    echo "${COMPS}" | head -n 10
    if echo "${COMPS}" | grep -q "kwin"; then
        echo "PASS: kglobalaccel D-Bus exposes live shortcut components."
        qdbus6 org.kde.kglobalaccel /kglobalaccel org.kde.KGlobalAccel.allActionsForComponent "kwin" | head -n 10 || true
    else
        echo "WARN: kglobalaccel D-Bus did not list kwin (are you in a live graphical Plasma session?)."
    fi
else
    echo "WARN: qdbus6 not found; check qt6-qttools / busctl fallback."
fi

echo ""
echo "[4/4] Test plasma-apply-lookandfeel Flags"
if command -v plasma-apply-lookandfeel >/dev/null 2>&1; then
    plasma-apply-lookandfeel --help | grep -E "apply|resetLayout|list" || true
    echo "PASS: plasma-apply-lookandfeel available."
else
    echo "FAIL: plasma-apply-lookandfeel missing."
fi

echo ""
echo "============================================================"
echo "Gate 0 Complete. Review PASS/WARN/FAIL lines in ${LOG_FILE}"
echo "============================================================"
