#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Usage: install_standard_skill.sh [--codex] [--claude] [--all] [--link] [--force]

  --codex   Install to ~/.codex/skills
  --claude  Install to ~/.claude/skills
  --all     Install to both Codex and Claude skill directories
  --link    Create a symlink instead of copying
  --force   Replace an existing installation
EOF
}

SKILL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SKILL_NAME="graduate-advisor-feedback"
INSTALL_CODEX=0
INSTALL_CLAUDE=0
LINK_MODE=0
FORCE=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --codex)
      INSTALL_CODEX=1
      shift
      ;;
    --claude)
      INSTALL_CLAUDE=1
      shift
      ;;
    --all)
      INSTALL_CODEX=1
      INSTALL_CLAUDE=1
      shift
      ;;
    --link)
      LINK_MODE=1
      shift
      ;;
    --force)
      FORCE=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown argument: $1" >&2
      usage >&2
      exit 1
      ;;
  esac
done

if [[ "$INSTALL_CODEX" -eq 0 && "$INSTALL_CLAUDE" -eq 0 ]]; then
  INSTALL_CODEX=1
fi

install_one() {
  local root="$1"
  local dest_root="$HOME/$root/skills"
  local dest_dir="$dest_root/$SKILL_NAME"

  mkdir -p "$dest_root"
  if [[ -e "$dest_dir" || -L "$dest_dir" ]]; then
    if [[ "$FORCE" -ne 1 ]]; then
      echo "Refusing to overwrite existing skill: $dest_dir" >&2
      echo "Re-run with --force to replace it." >&2
      exit 1
    fi
    rm -rf "$dest_dir"
  fi

  if [[ "$LINK_MODE" -eq 1 ]]; then
    ln -s "$SKILL_DIR" "$dest_dir"
    echo "Linked $SKILL_NAME to: $dest_dir"
  else
    cp -R "$SKILL_DIR" "$dest_dir"
    echo "Installed $SKILL_NAME to: $dest_dir"
  fi
}

if [[ "$INSTALL_CODEX" -eq 1 ]]; then
  install_one ".codex"
fi

if [[ "$INSTALL_CLAUDE" -eq 1 ]]; then
  install_one ".claude"
fi
