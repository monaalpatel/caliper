#!/bin/sh
# Install or update Caliper as a global Antigravity plugin (macOS / Linux).
# Usage: curl -fsSL https://raw.githubusercontent.com/monaalpatel/caliper/main/scripts/install.sh | sh
set -eu

REPO_URL="${CALIPER_REPO_URL:-https://github.com/monaalpatel/caliper.git}"
INSTALL_DIR="${CALIPER_DIR:-$HOME/tools/caliper}"
PLUGIN_DIR="${ANTIGRAVITY_PLUGINS_DIR:-$HOME/.gemini/config/plugins}"
TARGET="$PLUGIN_DIR/caliper"

if ! command -v git >/dev/null 2>&1; then
  echo "Error: git is required to install Caliper." >&2
  exit 1
fi

mkdir -p "$(dirname "$INSTALL_DIR")" "$PLUGIN_DIR"

if [ -d "$INSTALL_DIR/.git" ]; then
  echo "Updating Caliper in $INSTALL_DIR..."
  git -C "$INSTALL_DIR" pull --ff-only
else
  if [ -e "$INSTALL_DIR" ]; then
    echo "Error: $INSTALL_DIR already exists and is not a git repo. Set CALIPER_DIR to choose another path." >&2
    exit 1
  fi
  echo "Cloning Caliper to $INSTALL_DIR..."
  git clone --depth 1 "$REPO_URL" "$INSTALL_DIR"
fi

if [ -L "$TARGET" ] || [ ! -e "$TARGET" ]; then
  ln -sfn "$INSTALL_DIR" "$TARGET"
else
  echo "Note: $TARGET already exists and is not a symlink; updating skipped at plugin path." >&2
  echo "Remove it or set ANTIGRAVITY_PLUGINS_DIR to link cleanly." >&2
  exit 1
fi

echo "Done. Linked $TARGET -> $INSTALL_DIR"
echo "Open Antigravity -> Customizations -> Plugins and enable Caliper."
