# Plasmis OS user convenience recipes (integrated into Aurora's `ujust`)

# List or apply a Plasmis theme (usage: ujust plasmis-theme tokyo-night)
plasmis-theme name="":
    #!/usr/bin/env bash
    set -euo pipefail
    if [ -z "{{name}}" ]; then
        plasmis theme list
    else
        plasmis theme set "{{name}}"
    fi

# Switch Plasmis desktop mode (usage: ujust plasmis-mode everyday|power)
plasmis-mode target="":
    #!/usr/bin/env bash
    set -euo pipefail
    if [ -z "{{target}}" ]; then
        echo "Usage: ujust plasmis-mode everyday | ujust plasmis-mode power"
        exit 1
    fi
    plasmis mode "{{target}}"

# Show active keyboard shortcuts cheat sheet
plasmis-cheatsheet:
    plasmis cheatsheet

# Run AI-friendly system & config diagnostics
plasmis-doctor:
    plasmis doctor

# Undo the last tracked KDE config change
plasmis-undo:
    plasmis undo
