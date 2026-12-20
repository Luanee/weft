# Weft

Weft targets Chrome, Edge, Firefox, and Safari with a shared TypeScript codebase.
Keep extension entrypoints small, group behavior by feature, and isolate differences
between browsers in manifest configuration or the affected browser integration.

## Git strategy (mandatory)

Read [the Git workflow](docs/git.md) before starting a task.

- Fetch `origin/main` and create a unique branch and linked worktree under
  `.worktrees/<task-name>` for every task and agent session. Do all edits, builds,
  checks, and commits there. Keep the primary checkout clean and `.worktrees/` untracked.
- Set both author and committer to `Pit Nahrstedt <pit.nahrstedt@outlook.de>`.
  Enable the tracked hooks with `git config --local core.hooksPath .githooks` once per clone.
  Omit AI attribution and co-author trailers from commits and PRs.
- Use Python and uv for repository scripts. Run the [local checks](docs/git.md#local-checks).
  Use Conventional Commits for commit messages. Open a GitHub PR targeting `main`.
- Write [PR titles](docs/git.md#pr-titles) as short, plain-language release notes.
  Start with a verb, as in `Add a Weft switch to the Fabric header`.
  Omit emoji and Conventional Commit prefixes, even in auto-filled titles.
- Only the Changelog workflow may update `docs/release-notes.md` directly on `main`.
  Open a [release PR](docs/releases.md) manually when a batch is ready.
- Own the PR through merge. Watch CI, fix failures, and address review feedback.
  After confirming the merge, remove only your worktree and merged local branch.

## Documentation

Use [Zensical Content Authoring](https://github.com/AI-Riksarkivet/ra-mcp/blob/089ad5b4bfa9afe0af35662bd7f072120172f521/.claude/skills/zensical-authoring/SKILL.md)
when writing pages in `docs/`. Preview both themes and run the
[strict build](docs/git.md#documentation). Keep `docs/release-notes.md` in the
format expected by `scripts/changelog.py`.
