#!/bin/bash
#
# Installation script for git-hook-helper
# Copies the tool to a location in your PATH and makes it executable
#

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SOURCE_FILE="$SCRIPT_DIR/git_hook_helper.py"

# Determine installation directory
if [ -n "$GIT_HOOK_HELPER_INSTALL_DIR" ]; then
    INSTALL_DIR="$GIT_HOOK_HELPER_INSTALL_DIR"
elif command -v git-hook-helper >/dev/null 2>&1; then
    # Already installed, find where
    INSTALL_DIR="$(dirname "$(command -v git-hook-helper)")"
elif [ -d "$HOME/bin" ]; then
    INSTALL_DIR="$HOME/bin"
elif [ -d "$HOME/.local/bin" ]; then
    INSTALL_DIR="$HOME/.local/bin"
else
    INSTALL_DIR="$HOME/.local/bin"
fi

INSTALL_PATH="$INSTALL_DIR/git-hook-helper"

# Check if source file exists
if [ ! -f "$SOURCE_FILE" ]; then
    echo "Error: git_hook_helper.py not found in $SCRIPT_DIR" >&2
    exit 1
fi

# Create install directory if it doesn't exist
if [ ! -d "$INSTALL_DIR" ]; then
    echo "Creating installation directory: $INSTALL_DIR"
    mkdir -p "$INSTALL_DIR"
fi

# Check if we can write to the directory
if [ ! -w "$INSTALL_DIR" ]; then
    echo "Error: Cannot write to $INSTALL_DIR" >&2
    echo "Try running with sudo or set GIT_HOOK_HELPER_INSTALL_DIR" >&2
    exit 1
fi

# Check if already installed
if [ -f "$INSTALL_PATH" ] || [ -L "$INSTALL_PATH" ]; then
    echo "Updating existing installation at $INSTALL_PATH"
    rm "$INSTALL_PATH"
fi

# Copy the file
echo "Installing git-hook-helper to $INSTALL_PATH"
cp "$SOURCE_FILE" "$INSTALL_PATH"
chmod +x "$INSTALL_PATH"

# Verify installation
if command -v git-hook-helper >/dev/null 2>&1; then
    echo ""
    echo "Installation successful!"
    echo "Run 'git-hook-helper --help' to get started"
else
    echo ""
    echo "Installation complete, but git-hook-helper may not be in your PATH"
    echo ""
    echo "Add $INSTALL_DIR to your PATH by adding one of these lines to your shell config:"
    echo ""
    if [ -n "$BASH_VERSION" ]; then
        echo "  echo 'export PATH=\"\$PATH:$INSTALL_DIR\"' >> ~/.bashrc"
    elif [ -n "$ZSH_VERSION" ]; then
        echo "  echo 'export PATH=\"\$PATH:$INSTALL_DIR\"' >> ~/.zshrc"
    else
        echo "  export PATH=\"\$PATH:$INSTALL_DIR\""
    fi
    echo ""
    echo "Then restart your shell or run: source ~/.bashrc (or ~/.zshrc)"
fi
