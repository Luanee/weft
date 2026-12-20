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
The commands below assume a clone with `origin/main`, GitHub CLI access, and pnpm.

### 1. Start a task from the primary checkout

Choose a unique, short task name. Use `feat/`, `fix/`, `docs/`, or `chore/`
to describe the work. Run the following in one shell, substituting your task name.

```sh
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

```sh
git config --local user.name "Pit Nahrstedt"
git config --local user.email "pit.nahrstedt@outlook.de"
./scripts/install-hooks.sh
pnpm install --frozen-lockfile
```

Run the configuration and hook installer once per clone. PowerShell users can run
`./scripts/install-hooks.ps1`. The relative `core.hooksPath` lets every worktree use
its own tracked hooks. Install dependencies separately in each worktree.

**Hooks enforce the cheap rules**

- `.githooks/pre-commit` checks the worktree location, rejects tracked worktree
  contents, checks staged whitespace, and runs Biome on staged TypeScript,
  JavaScript, JSON, JSONC, and CSS. It reads the index so partial commits work.
- `.githooks/commit-msg` verifies the author and committer and rejects common
  attribution trailers and footers. Review the PR title and body separately.

Do all editing, builds, and verification inside the worktree. Run `pnpm check`,
stage specific files, review `git diff --cached`, and make small, focused commits.

### 3. Follow the GitHub PR and CI through merge

Fill in the verification steps and select the [applicable labels](labels.md#template-labels)
before submitting the pull request.

```sh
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

```sh
gh pr view "$branch" --json state,baseRefName,headRefOid,mergedAt
git rev-parse HEAD
git status --short
```

Then return to the primary checkout and remove the completed task.

```sh
cd "$repo"
git fetch origin
git worktree remove "$worktree"
git branch -d "$branch"
git worktree prune
```

If removal fails, inspect the worktree for unsaved changes. If Git refuses branch
deletion after a squash or rebase merge, verify the merged PR and any local-only
commits before proceeding. Never force cleanup of another task.
