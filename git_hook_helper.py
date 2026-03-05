#!/usr/bin/env python3
"""
git-hook-helper: A CLI tool to manage and organize git hooks.
"""

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

GIT_HOOKS = [
    "applypatch-msg",
    "commit-msg",
    "fsmonitor-watchman",
    "post-update",
    "pre-applypatch",
    "pre-commit",
    "pre-merge-commit",
    "pre-push",
    "pre-rebase",
    "pre-receive",
    "prepare-commit-msg",
    "update",
]

HOOKS_DIR_NAME = ".git-hooks"


def get_git_root():
    """Get the root directory of the current git repository."""
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            capture_output=True,
            text=True,
            check=True,
        )
        return Path(result.stdout.strip())
    except subprocess.CalledProcessError:
        print("Error: Not a git repository", file=sys.stderr)
        sys.exit(1)


def get_hooks_dir(git_root):
    """Get the .git/hooks directory path."""
    return git_root / ".git" / "hooks"


def get_custom_hooks_dir(git_root):
    """Get the custom hooks storage directory."""
    return git_root / HOOKS_DIR_NAME


def ensure_custom_hooks_dir(git_root):
    """Create the custom hooks directory if it doesn't exist."""
    custom_dir = get_custom_hooks_dir(git_root)
    custom_dir.mkdir(exist_ok=True)
    return custom_dir


def list_available_hooks():
    """List all standard git hooks."""
    print("Available git hooks:")
    print("-" * 30)
    for hook in GIT_HOOKS:
        print(f"  {hook}")
    print("-" * 30)
    print(f"Total: {len(GIT_HOOKS)} hooks")


def list_installed_hooks(git_root):
    """List hooks currently installed in the repository."""
    hooks_dir = get_hooks_dir(git_root)
    
    if not hooks_dir.exists():
        print("No .git/hooks directory found")
        return
    
    installed = []
    for hook in GIT_HOOKS:
        hook_path = hooks_dir / hook
        if hook_path.exists() or hook_path.is_symlink():
            status = "executable" if os.access(hook_path, os.X_OK) else "not executable"
            is_custom = False
            custom_dir = get_custom_hooks_dir(git_root)
            if hook_path.is_symlink():
                try:
                    target = hook_path.resolve()
                    if str(target).startswith(str(custom_dir)):
                        is_custom = True
                except (OSError, ValueError):
                    pass
            source = "custom" if is_custom else "native"
            installed.append((hook, status, source))
    
    if installed:
        print("Installed hooks:")
        print("-" * 50)
        print(f"{'Hook':<25} {'Status':<15} {'Source':<10}")
        print("-" * 50)
        for hook, status, source in installed:
            print(f"{hook:<25} {status:<15} {source:<10}")
        print("-" * 50)
        print(f"Total: {len(installed)} hooks installed")
    else:
        print("No hooks currently installed")


def list_custom_hooks(git_root):
    """List hooks stored in the custom hooks directory."""
    custom_dir = get_custom_hooks_dir(git_root)
    
    if not custom_dir.exists():
        print(f"No custom hooks directory ({HOOKS_DIR_NAME}) found")
        return
    
    custom_hooks = []
    for item in custom_dir.iterdir():
        if item.is_file():
            is_exec = os.access(item, os.X_OK)
            custom_hooks.append((item.name, "executable" if is_exec else "not executable"))
    
    if custom_hooks:
        print(f"Custom hooks in {HOOKS_DIR_NAME}/:")
        print("-" * 40)
        print(f"{'Hook':<25} {'Status':<15}")
        print("-" * 40)
        for hook, status in custom_hooks:
            print(f"{hook:<25} {status:<15}")
        print("-" * 40)
        print(f"Total: {len(custom_hooks)} custom hooks")
    else:
        print(f"No custom hooks found in {HOOKS_DIR_NAME}/")


def install_hook(git_root, hook_name, source_path=None):
    """Install a hook to the .git/hooks directory."""
    if hook_name not in GIT_HOOKS:
        print(f"Error: '{hook_name}' is not a valid git hook", file=sys.stderr)
        print("Run 'git-hook-helper list-available' to see all available hooks")
        sys.exit(1)
    
    hooks_dir = get_hooks_dir(git_root)
    custom_dir = get_custom_hooks_dir(git_root)
    hook_path = hooks_dir / hook_name
    
    if source_path:
        source = Path(source_path).resolve()
        if not source.exists():
            print(f"Error: Source file '{source}' does not exist", file=sys.stderr)
            sys.exit(1)
    else:
        source = custom_dir / hook_name
        if not source.exists():
            print(f"Error: No custom hook '{hook_name}' found in {HOOKS_DIR_NAME}/", file=sys.stderr)
            sys.exit(1)
    
    if hook_path.exists() or hook_path.is_symlink():
        hook_path.unlink()
    
    try:
        hook_path.symlink_to(source)
        if os.access(source, os.X_OK):
            print(f"Installed '{hook_name}' from '{source}' (symlink)")
        else:
            print(f"Warning: Source file is not executable")
            print(f"Run: chmod +x '{source}'")
    except OSError as e:
        print(f"Error creating symlink: {e}", file=sys.stderr)
        sys.exit(1)


def remove_hook(git_root, hook_name):
    """Remove a hook from the .git/hooks directory."""
    hooks_dir = get_hooks_dir(git_root)
    hook_path = hooks_dir / hook_name
    
    if not hook_path.exists() and not hook_path.is_symlink():
        print(f"Hook '{hook_name}' is not installed")
        return
    
    try:
        if hook_path.is_symlink() or hook_path.is_file():
            hook_path.unlink()
            print(f"Removed hook '{hook_name}'")
        else:
            print(f"Error: '{hook_name}' is not a regular file or symlink", file=sys.stderr)
            sys.exit(1)
    except OSError as e:
        print(f"Error removing hook: {e}", file=sys.stderr)
        sys.exit(1)


def enable_hook(git_root, hook_name):
    """Make a hook executable."""
    hooks_dir = get_hooks_dir(git_root)
    hook_path = hooks_dir / hook_name
    
    if not hook_path.exists():
        print(f"Error: Hook '{hook_name}' is not installed", file=sys.stderr)
        sys.exit(1)
    
    try:
        os.chmod(hook_path, os.stat(hook_path).st_mode | 0o111)
        print(f"Enabled hook '{hook_name}'")
    except OSError as e:
        print(f"Error enabling hook: {e}", file=sys.stderr)
        sys.exit(1)


def disable_hook(git_root, hook_name):
    """Make a hook non-executable."""
    hooks_dir = get_hooks_dir(git_root)
    hook_path = hooks_dir / hook_name
    
    if not hook_path.exists():
        print(f"Error: Hook '{hook_name}' is not installed", file=sys.stderr)
        sys.exit(1)
    
    try:
        os.chmod(hook_path, os.stat(hook_path).st_mode & ~0o111)
        print(f"Disabled hook '{hook_name}'")
    except OSError as e:
        print(f"Error disabling hook: {e}", file=sys.stderr)
        sys.exit(1)


def add_custom_hook(git_root, hook_name, source_file):
    """Add a custom hook script to the custom hooks directory."""
    if hook_name not in GIT_HOOKS:
        print(f"Warning: '{hook_name}' is not a standard git hook name")
        print("It will still be added, but git won't recognize it automatically")
    
    custom_dir = ensure_custom_hooks_dir(git_root)
    source = Path(source_file).resolve()
    
    if not source.exists():
        print(f"Error: Source file '{source}' does not exist", file=sys.stderr)
        sys.exit(1)
    
    dest = custom_dir / hook_name
    
    if dest.exists():
        print(f"Warning: Custom hook '{hook_name}' already exists, overwriting")
        dest.unlink()
    
    try:
        shutil.copy2(source, dest)
        print(f"Added custom hook '{hook_name}' to {HOOKS_DIR_NAME}/")
    except (OSError, shutil.Error) as e:
        print(f"Error copying file: {e}", file=sys.stderr)
        sys.exit(1)


def init_hooks_dir(git_root):
    """Initialize the custom hooks directory structure."""
    custom_dir = ensure_custom_hooks_dir(git_root)
    
    gitignore_path = git_root / ".gitignore"
    gitignore_content = ""
    
    if gitignore_path.exists():
        with open(gitignore_path, "r") as f:
            gitignore_content = f.read()
    
    if HOOKS_DIR_NAME not in gitignore_content:
        with open(gitignore_path, "a") as f:
            if gitignore_content and not gitignore_content.endswith("\n"):
                f.write("\n")
            f.write(f"{HOOKS_DIR_NAME}/\n")
        print(f"Added {HOOKS_DIR_NAME}/ to .gitignore")
    else:
        print(f"{HOOKS_DIR_NAME}/ already in .gitignore")
    
    readme_path = custom_dir / "README.md"
    if not readme_path.exists():
        with open(readme_path, "w") as f:
            f.write("# Custom Git Hooks\n\n")
            f.write("Place your custom hook scripts in this directory.\n")
            f.write("Then use `git-hook-helper install <hook-name>` to activate them.\n")
        print(f"Created {HOOKS_DIR_NAME}/README.md")
    
    print(f"Initialized {HOOKS_DIR_NAME}/ directory")


def show_hook_template(git_root, hook_name):
    """Show a template for a specific hook."""
    if hook_name not in GIT_HOOKS:
        print(f"Error: '{hook_name}' is not a valid git hook", file=sys.stderr)
        sys.exit(1)
    
    templates = {
        "pre-commit": """#!/bin/bash
# Pre-commit hook: runs before a commit is created
# Exit with non-zero to abort the commit

echo "Running pre-commit checks..."

# Example: run linter
# npm run lint || exit 1

# Example: run tests
# npm test || exit 1

exit 0
""",
        "commit-msg": """#!/bin/bash
# Commit-msg hook: validates the commit message
# $1 contains the path to the commit message file

commit_msg_file="$1"
commit_msg=$(cat "$commit_msg_file")

echo "Validating commit message..."

# Example: enforce conventional commits
# if ! echo "$commit_msg" | grep -qE "^(feat|fix|docs|style|refactor|test|chore):"; then
#     echo "Error: Commit message must follow conventional commit format"
#     exit 1
# fi

exit 0
""",
        "pre-push": """#!/bin/bash
# Pre-push hook: runs before pushing to remote
# Exit with non-zero to abort the push

remote="$1"
url="$2"

echo "Running pre-push checks for $remote ($url)..."

# Example: run full test suite
# npm test || exit 1

exit 0
""",
    }
    
    template = templates.get(hook_name, f"#!/bin/bash\n# {hook_name} hook\n# Add your logic here\n\nexit 0\n")
    print(template)


def main():
    parser = argparse.ArgumentParser(
        prog="git-hook-helper",
        description="Manage and organize git hooks",
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    subparsers.add_parser("list-available", help="List all available git hooks")
    subparsers.add_parser("list", help="List installed hooks")
    subparsers.add_parser("list-custom", help="List custom hooks")
    
    init_parser = subparsers.add_parser("init", help="Initialize custom hooks directory")
    
    install_parser = subparsers.add_parser("install", help="Install a hook")
    install_parser.add_argument("hook", help="Name of the hook to install")
    install_parser.add_argument("--from", dest="source", help="Source file path (optional)")
    
    remove_parser = subparsers.add_parser("remove", help="Remove an installed hook")
    remove_parser.add_argument("hook", help="Name of the hook to remove")
    
    enable_parser = subparsers.add_parser("enable", help="Enable a hook (make executable)")
    enable_parser.add_argument("hook", help="Name of the hook to enable")
    
    disable_parser = subparsers.add_parser("disable", help="Disable a hook (make non-executable)")
    disable_parser.add_argument("hook", help="Name of the hook to disable")
    
    add_parser = subparsers.add_parser("add", help="Add a custom hook script")
    add_parser.add_argument("hook", help="Name for the hook")
    add_parser.add_argument("file", help="Path to the hook script")
    
    template_parser = subparsers.add_parser("template", help="Show a hook template")
    template_parser.add_argument("hook", help="Name of the hook")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(0)
    
    git_root = get_git_root()
    
    if args.command == "list-available":
        list_available_hooks()
    elif args.command == "list":
        list_installed_hooks(git_root)
    elif args.command == "list-custom":
        list_custom_hooks(git_root)
    elif args.command == "init":
        init_hooks_dir(git_root)
    elif args.command == "install":
        install_hook(git_root, args.hook, args.source)
    elif args.command == "remove":
        remove_hook(git_root, args.hook)
    elif args.command == "enable":
        enable_hook(git_root, args.hook)
    elif args.command == "disable":
        disable_hook(git_root, args.hook)
    elif args.command == "add":
        add_custom_hook(git_root, args.hook, args.file)
    elif args.command == "template":
        show_hook_template(git_root, args.hook)


if __name__ == "__main__":
    main()
