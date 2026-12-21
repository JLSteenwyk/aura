# Install Aura

## Choose an assistant

Run the [Skills CLI](https://github.com/vercel-labs/skills) in your project. Select Codex, Claude Code or OpenCode, then choose your skills.

```sh
npx skills@latest add JLSteenwyk/aura
```

To install just the project guide, add `--skill aura`. For a specific task, use a name such as `--skill aura-board`. In OpenCode you can ask “Use the aura skill to interview me about a print shop, then show me two directions for an opening invitation.”

For the Claude Code plugin, use this alternative. Avoid installing the same skills twice.

```text
/plugin install aura --marketplace JLSteenwyk/aura
```

If your version needs separate steps, run `/plugin marketplace add JLSteenwyk/aura` followed by `/plugin install aura@aura`. Use `/aura:aura` or `/aura:aura-board` for the plugin.

## Offline kit or manual install

Download [the full kit or the smaller skills archive](https://github.com/JLSteenwyk/aura/releases/latest) and unzip it. Open the folder containing `skills/`. You can also clone the project using `gh repo clone JLSteenwyk/aura`. The 28 folders include one project guide and 27 independent specialists.

From this folder in Terminal, inspect the plan, then install. Python 3.9 or later suffices for the installer. There are no package downloads.

```sh
python3 tools/install.py --dry-run
python3 tools/install.py
```

The installer writes to `$CODEX_HOME/skills` or `~/.codex/skills` when that variable is unset. Choose the directory your host reads with `--dest`. Existing, identical folders are skipped. If a selected folder differs, the whole install stops before copying. Back up and compare your edits, or use a separate folder. There is no automatic overwrite.

For a smaller selection, run this instead of the full install.

```sh
python3 tools/install.py --list
python3 tools/install.py --skill aura --skill aura-board --skill aura-guidelines
```

You can also copy any skill folder intact into a configured [Agent Skills](https://agentskills.io/specification) directory. For a direct [Claude Code](https://code.claude.com/docs/en/skills) install, choose `--dest "$HOME/.claude/skills"`. Use one copy per host. Reload the host or open a new session if the skills do not appear.

## Updating an earlier copy

Keep the clean skills folder from the previous version. If you have the repository, you can extract a previous tag into a separate directory. The commands below use the first release as the baseline and run from the new kit root.

```sh
previous=$(mktemp -d)
git archive v1.0.0 skills | tar -x -C "$previous"
python3 tools/install.py --dry-run --upgrade-from "$previous/skills"
python3 tools/install.py --upgrade-from "$previous/skills"
```

For an extracted kit, supply the previous kit's `skills` directory directly. Only installed copies that still match the old version can be replaced. Newly selected skills are added and identical ones are skipped. A changed file stops the update so you can compare your edits. The installer retains previous versions under `aura-backups` beside the installation directory and prints the location. No project folders need to be moved.

## First project

You can [open Board Studio](skills/aura-board/assets/studio/index.html) directly in either kit. Start with **Try 3 directions** or **New**. The [editor guide](skills/aura-board/references/studio.md) includes the project format and export commands.

Use `$aura` in Codex, or `/aura` in a direct Claude Code installation. Ask for one job with `$aura-board` or an equivalent specialist. For example, paste this in a chat with the skills available.

> $aura I have a name and a folded-paper logo for a print studio. Keep the logo intact. Interview me about our first customers, show me two or three visual directions on a poster and a ticket, and wait for my choice before making the board.

The agent reads the supplied project files. Point it to the intended folder or public URL. For each subsequent session, keep that brand's record with its artwork. The [tool guide](skills/aura/references/tools.md) covers optional Python and browser tools. The portable skills archive omits the gallery, examples and test suite.

To remove a direct installation, move only the Aura directories you added out of the selected skills folder and reload your host. Keep your project work separate.
