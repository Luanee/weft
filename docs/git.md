---
description: Start a Weft worktree, configure hooks, run checks, and clean up after your pull request merges.
---

# Git workflow

## Parallel Development & Git Worktrees (Mandatory)

All code changes, feature branches, bug fixes, and agent sessions in this repository
**MUST** run inside an isolated Git worktree under `.worktrees/`. Each concurrent
task gets a unique branch and directory. This keeps files, dependencies, and builds
independent across developers and agents.

**Never** edit, commit, or run destructive Git operations directly in the primary
checkout unless the user explicitly instructs you to do so. Use the primary checkout
for worktree management. **Never** track or commit anything under `.worktrees/`.
Keep it excluded in both `.gitignore` and `.dockerignore`.

Every agent owns the full lifecycle from worktree creation through PR merge and cleanup.
The commands below assume a clone with `origin/main`, GitHub CLI access, pnpm, and uv.

### 1. Start a task from the primary checkout

Choose a unique, short task name. Use `feat/`, `fix/`, `docs/`, or `chore/`
to describe the work. Replace `popup-settings` with your task name. Keep the same shell open
through cleanup so the variables stay available.

```sh title="Primary checkout"
repo=$(git rev-parse --show-toplevel)
task=popup-settings
branch="feat/$task"
worktree="$repo/.worktrees/$task"

git fetch origin
git worktree add --no-track -b "$branch" "$worktree" origin/main
cd "$worktree"
```

If either name is taken, choose a new one. Use `git worktree list` to locate existing work.
Open this directory as your editor workspace.

### 2. Configure the clone and work inside the worktree

**Commit authorship & zero AI attribution (Mandatory)**. Every commit MUST be
authored and committed as `Pit Nahrstedt <pit.nahrstedt@outlook.de>`. Never commit
under an agent identity such as Claude, `noreply@anthropic.com`, Codex, or Copilot.
Never add `Co-Authored-By`, `Claude-Session`, `Generated with`, or other AI attribution
trailers or footers to commit messages or pull requests.

```sh title="Once per clone"
git config --local user.name "Pit Nahrstedt"
git config --local user.email "pit.nahrstedt@outlook.de"
git config --local core.hooksPath .githooks
```

```sh title="In each new worktree"
uv sync --locked
pnpm install --frozen-lockfile
```

The relative hooks path lets each worktree use its own tracked Python hooks.
The pre-commit framework runs through uv from the tracked hook.

Use [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/)
for ordinary commits. Examples include `fix(lineage): show missing references`,
`feat: compare workspace items` and `feat(storage)!: change the cache format`.
Git can generate merge subjects automatically.

- `.githooks/pre-commit` blocks direct commits to `main` and checks worktree
  location, tracked worktree files, and staged whitespace. The pre-commit
  framework runs Ruff and Biome on staged files, preserving unstaged edits.
- `.githooks/commit-msg` checks the author, committer, subject and attribution.

#### Local checks

```sh title="Run before pushing"
uv run --locked pre-commit run --all-files
uv run --locked ty check
uv run --locked pytest
```

#### Documentation

Run Zensical from the worktree root. It reloads the preview as you edit
`docs/`. Check both themes using the sun or moon in the header.

```sh title="Preview the docs"
uv run --locked --group docs zensical serve
```

Stop the preview with ++ctrl+c++ or use another terminal in the same worktree.
Resolve any build warnings before opening a documentation PR.

```sh title="Build the site in strict mode"
uv run --locked --group docs zensical build --strict
```

### 3. Follow the GitHub PR and CI through merge

#### PR titles

The changelog uses your PR title as the release note. Describe what changed
in one short phrase. Start with a verb such as **Add**, **Fix** or **Keep**.
Keep the title in plain text without emoji.

Use Conventional Commits for Git commits only. Remove any type or scope prefix
from the PR title, including when GitHub fills it in for you.

| Commit message | PR title |
| --- | --- |
| `feat(header): add activation switch` | Add a Weft switch to the Fabric header |
| `fix(storage): persist preferences` | Keep Weft settings after a browser restart |
| `docs: explain temporary installation` | Explain how to try Weft in Firefox |

#### Open the PR

Fill in the verification steps and select the [applicable labels](labels.md#template-labels)
before submitting the pull request.

```sh title="Task worktree"
git push -u origin "$branch"
gh pr create --base main --head "$branch" --template pull_request_template.md
gh pr checks --watch
gh pr view --comments
```

Fix failing checks and address review feedback on the same branch. Push the fixes
and watch the new checks. Follow repository review and merge requirements. Keep
the worktree until GitHub confirms the PR has merged into `main`.

### 4. Clean up after merge

From the task worktree, confirm that the state is `MERGED`, the base is `main`,
the PR head matches local `HEAD`, and the worktree is clean.

```sh title="Verify the merge and local changes"
gh pr view "$branch" --json state,baseRefName,headRefOid,mergedAt
git rev-parse HEAD
git status --short
```

Then return to the primary checkout and remove the completed task.

```sh title="Remove the merged worktree and branch"
cd "$repo"
git fetch origin
git worktree remove "$worktree"
git branch -d "$branch"
git worktree prune
```

??? warning "What if Git refuses to remove the worktree or branch?"

    Inspect the worktree for unsaved changes. If Git refuses branch deletion
    after a squash or rebase merge, verify the merged PR and check for local-only
    commits before proceeding. Never force cleanup of another task.

## Protect main on GitHub

In **Settings → Rules → Rulesets**, create an active branch ruleset targeting
`main`. Enable **Require a pull request before merging** and allow only the
[dedicated changelog app](releases.md#github-setup) to bypass that rule.
For a solo maintainer, set required approvals to zero. This also covers direct pushes from clones where local hooks are disabled.

Use [one release tag](releases.md) for all browser packages.
