# git-hook-helper

A simple CLI to manage and organize git hooks. Because manually dealing with `.git/hooks/` is annoying and I always forget where I put that pre-commit script.

## Why this exists

Git hooks are great but the default setup sucks:
- Hooks live in `.git/hooks/` which is not tracked by git
- Copying hooks between repos is a pain
- No easy way to see what's installed
- Forgetting to `chmod +x` every single time

This tool fixes that by keeping your custom hooks in a `.git-hooks/` directory (which you can track in git if you want) and symlinking them to the actual hooks directory.

## Installation

### Using the install script (recommended)

```bash
./install.sh
```

This will install `git-hook-helper` to a directory in your PATH. You can customize the install location:

```bash
GIT_HOOK_HELPER_INSTALL_DIR=/usr/local/bin ./install.sh
```

### Manual installation

Just drop `git_hook_helper.py` somewhere in your PATH and rename it:

```bash
cp git_hook_helper.py ~/bin/git-hook-helper
chmod +x ~/bin/git-hook-helper
```

Or symlink it, whatever floats your boat.

No dependencies. It's just Python stdlib.

## Quick Start

```bash
# Initialize the custom hooks directory
git-hook-helper init

# Add your pre-commit script
git-hook-helper add pre-commit ./scripts/my-pre-commit.sh

# Install it to .git/hooks/
git-hook-helper install pre-commit

# Check what's installed
git-hook-helper list
```

## Commands

### `list-available`

Shows all standard git hooks you can work with:

```bash
git-hook-helper list-available
```

### `list`

Shows what's currently installed in `.git/hooks/`:

```bash
git-hook-helper list
```

Output includes whether each hook is executable and if it's a custom hook or native.

### `list-custom`

Shows hooks stored in your `.git-hooks/` directory:

```bash
git-hook-helper list-custom
```

### `init`

Creates the `.git-hooks/` directory and adds it to `.gitignore`. Also drops a README in there so you don't forget what it's for.

```bash
git-hook-helper init
```

### `install <hook-name>`

Installs a hook from `.git-hooks/` to `.git/hooks/` as a symlink. If you want to use a custom source file:

```bash
git-hook-helper install pre-commit --from /path/to/script.sh
```

### `remove <hook-name>`

Removes a hook from `.git/hooks/`:

```bash
git-hook-helper remove pre-commit
```

### `enable <hook-name>` / `disable <hook-name>`

Toggles the executable bit on a hook:

```bash
git-hook-helper disable pre-commit  # temporarily disable
git-hook-helper enable pre-commit   # re-enable it
```

### `add <hook-name> <file>`

Copies a script to `.git-hooks/` for later use:

```bash
git-hook-helper add commit-msg ./validate-commit-msg.sh
```

### `template <hook-name>`

Prints a basic template for a hook. Handy when you can't remember the exact syntax:

```bash
git-hook-helper template pre-commit
git-hook-helper template commit-msg
```

## Workflow I Use

1. Create a new repo
2. Run `git-hook-helper init`
3. Add my standard hooks to `.git-hooks/`
4. Commit the `.git-hooks/` directory (yes, I track it)
5. On clone, run `git-hook-helper init` and `git-hook-helper install <hook>` for each hook

Not perfect but way better than copying files around manually.

## Notes

- Hooks are installed as symlinks, so editing the file in `.git-hooks/` updates the installed hook
- If you're on Windows, symlinks might be weird. You've been warned.
- The `.git-hooks/` directory is automatically added to `.gitignore` but you can remove it if you want to track your hooks

## License

Do whatever you want with it.
