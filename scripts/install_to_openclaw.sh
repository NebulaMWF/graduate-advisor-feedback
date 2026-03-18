#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Usage: install_to_openclaw.sh [--link] [--force] [--dest DIR]

  --link      Create a symlink instead of copying
  --force     Replace an existing installation
  --dest DIR  Override the managed skills root (default: ~/.openclaw/skills)
EOF
}

SKILL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DEST_ROOT="${OPENCLAW_SKILLS_DIR:-$HOME/.openclaw/skills}"
LINK_MODE=0
FORCE=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --link)
      LINK_MODE=1
      shift
      ;;
    --force)
      FORCE=1
      shift
      ;;
    --dest)
      DEST_ROOT="$2"
      shift 2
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

DEST_DIR="${DEST_ROOT}/graduate-advisor-feedback"
mkdir -p "$DEST_ROOT"

if [[ -e "$DEST_DIR" || -L "$DEST_DIR" ]]; then
  if [[ "$FORCE" -ne 1 ]]; then
    echo "Refusing to overwrite existing skill: $DEST_DIR" >&2
    echo "Re-run with --force to replace it." >&2
    exit 1
  fi
  rm -rf "$DEST_DIR"
fi

if [[ "$LINK_MODE" -eq 1 ]]; then
  ln -s "$SKILL_DIR" "$DEST_DIR"
  echo "Linked skill to: $DEST_DIR"
else
  cp -R "$SKILL_DIR" "$DEST_DIR"
  echo "Installed skill to: $DEST_DIR"
fi

echo "OpenClaw loads managed skills from ~/.openclaw/skills on the next session."
