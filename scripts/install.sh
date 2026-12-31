#!/bin/sh
# Install or update Caliper as a global Antigravity plugin (macOS / Linux).
# Defaults to the latest vX.Y.Z release tag (set CALIPER_REF=main for bleeding edge).
# Usage: curl -fsSL https://raw.githubusercontent.com/monaalpatel/caliper/main/scripts/install.sh | sh
set -eu

REPO_URL="${CALIPER_REPO_URL:-https://github.com/monaalpatel/caliper.git}"
INSTALL_DIR="${CALIPER_DIR:-$HOME/tools/caliper}"
PLUGIN_DIR="${ANTIGRAVITY_PLUGINS_DIR:-$HOME/.gemini/config/plugins}"
TARGET="$PLUGIN_DIR/caliper"
REQUESTED_REF="${CALIPER_REF:-}"

if ! command -v git >/dev/null 2>&1; then
  echo "Error: git is required to install Caliper." >&2
  exit 1
fi

resolve_latest_tag() {
  git ls-remote --tags --refs "$REPO_URL" 'refs/tags/v[0-9]*.[0-9]*.[0-9]*' 2>/dev/null \
    | sed 's|.*refs/tags/||' \
    | grep -E '^v[0-9]+\.[0-9]+\.[0-9]+$' \
    | sort -t. -k1.2,1n -k2,2n -k3,3n \
    | tail -n 1 || true
}

if [ -n "$REQUESTED_REF" ]; then
  REF="$REQUESTED_REF"
else
  REF="$(resolve_latest_tag)"
  if [ -z "$REF" ]; then
    echo "Error: could not resolve latest release tag from $REPO_URL. Set CALIPER_REF explicitly (e.g. v2.7.0 or main)." >&2
    exit 1
  fi
fi

mkdir -p "$(dirname "$INSTALL_DIR")" "$PLUGIN_DIR"

if [ -d "$INSTALL_DIR/.git" ]; then
  if [ -n "$(git -C "$INSTALL_DIR" status --porcelain)" ]; then
    echo "Error: $INSTALL_DIR has local changes; refusing to overwrite." >&2
    exit 1
  fi
  echo "Updating Caliper in $INSTALL_DIR to $REF..."
  if [ "$REF" = "main" ]; then
    git -C "$INSTALL_DIR" checkout main
    git -C "$INSTALL_DIR" pull --ff-only origin main
  else
    git -C "$INSTALL_DIR" fetch --depth 1 origin "refs/tags/$REF:refs/tags/$REF"
    git -C "$INSTALL_DIR" checkout --detach "refs/tags/$REF"
  fi
else
  if [ -e "$INSTALL_DIR" ]; then
    echo "Error: $INSTALL_DIR already exists and is not a git repo. Set CALIPER_DIR to choose another path." >&2
    exit 1
  fi
  echo "Installing Caliper ($REF) to $INSTALL_DIR..."
  git clone --depth 1 --branch "$REF" "$REPO_URL" "$INSTALL_DIR"
fi

if [ -L "$TARGET" ] || [ ! -e "$TARGET" ]; then
  ln -sfn "$INSTALL_DIR" "$TARGET"
else
  echo "Note: $TARGET already exists and is not a symlink; updating skipped at plugin path." >&2
  echo "Remove it or set ANTIGRAVITY_PLUGINS_DIR to link cleanly." >&2
  exit 1
fi

echo "Done. Linked $TARGET -> $INSTALL_DIR ($REF)"
echo "Open Antigravity -> Customizations -> Plugins and enable Caliper."
