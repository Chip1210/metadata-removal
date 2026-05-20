#!/usr/bin/env bash
# Metadata Removal — macOS / Linux installer.
# Creates an isolated virtualenv and symlinks `clean-meta` and `clean-meta-gui`
# into ~/.local/bin.
set -euo pipefail

INSTALL_DIR="$HOME/.local/share/metadata-removal"
BIN_DIR="$HOME/.local/bin"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# --- find Python 3 ---
if command -v python3 >/dev/null 2>&1; then
    PY=python3
elif command -v python >/dev/null 2>&1 && python -c 'import sys; sys.exit(0 if sys.version_info[0] == 3 else 1)'; then
    PY=python
else
    echo "Error: Python 3 not found." >&2
    echo "Install it with:  brew install python" >&2
    exit 1
fi

echo "Using $($PY --version)"

# --- check tkinter for GUI ---
if ! "$PY" -c "import tkinter" >/dev/null 2>&1; then
    echo
    echo "Warning: Tkinter is not available for this Python."
    echo "The CLI will still work, but the GUI (clean-meta-gui) will not."
    echo "To enable the GUI, install Tcl/Tk and a Python with Tk support:"
    echo "    brew install python-tk"
    echo
fi

mkdir -p "$INSTALL_DIR" "$BIN_DIR"

# --- create or reuse venv ---
if [ ! -d "$INSTALL_DIR/venv" ]; then
    echo "Creating virtualenv at $INSTALL_DIR/venv"
    "$PY" -m venv "$INSTALL_DIR/venv"
fi

# --- install package ---
"$INSTALL_DIR/venv/bin/python" -m pip install --upgrade pip >/dev/null
"$INSTALL_DIR/venv/bin/python" -m pip install "$SCRIPT_DIR"

# --- symlink commands ---
ln -sf "$INSTALL_DIR/venv/bin/clean-meta" "$BIN_DIR/clean-meta"
ln -sf "$INSTALL_DIR/venv/bin/clean-meta-gui" "$BIN_DIR/clean-meta-gui"

echo
echo "Installed."
echo "  CLI: $BIN_DIR/clean-meta"
echo "  GUI: $BIN_DIR/clean-meta-gui"
echo

# --- PATH check ---
case ":$PATH:" in
    *":$BIN_DIR:"*) ;;
    *)
        echo "Note: $BIN_DIR is not on your PATH."
        if [ -n "${ZSH_VERSION:-}" ] || [ "$(basename "${SHELL:-}")" = "zsh" ]; then
            SHELL_RC="$HOME/.zshrc"
        else
            SHELL_RC="$HOME/.bashrc"
        fi
        echo "Add it by running:"
        echo "  echo 'export PATH=\"\$HOME/.local/bin:\$PATH\"' >> $SHELL_RC"
        echo "  source $SHELL_RC"
        ;;
esac
