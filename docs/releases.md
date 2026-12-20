# Releasing Weft

Merge feature and fix PRs into `main` at your own pace. Start a release when
the batch is ready. One release PR covers every browser.

## After each merge

The Changelog workflow (`.github/workflows/changelog.yml`) updates
**Latest Changes** in
[the release notes](release-notes.md) on `main`. This is the only automated
exception to the pull request rule. It commits only that file.

Use a PR title that reads well in release notes. The workflow groups titles by
label in priority order, with links to the PR and author.

| Label                     | Section  |
| ------------------------- | -------- |
| `enhancement`             | Features |
| `bug`                     | Fixes    |
| `documentation`           | Docs     |
| `maintenance`, `internal` | Internal |
| Other or missing          | Other    |

The workflow reconciles merged PRs against the checked-out history. Re-running
it picks up missing entries and corrected titles or labels. It preserves
versioned sections and skips the release PR itself.

## When the batch is ready

1. Wait for Changelog to finish. Choose **Actions → Release → Run workflow** on
   `main` and enter a higher version such as `0.1.0` without the `v` prefix.
2. Review the PR from `release/weft`. It changes `package.json` and moves the
   pending entries into a dated section. If another PR lands, run Release again
   with the same version to refresh the open PR before merging. The workflow
   owns this branch and regenerates both files.
3. Merge the release PR on GitHub to create the annotated tag `v0.1.0` on its
   merge commit and publish the reviewed section as a GitHub Release. Closing
   without merging cancels publication. If publishing fails, rerun the failed
   job. It reuses a tag at the same commit and refuses to move an existing tag.

Build browser packages from the shared tag. Each store has its own schedule.
For a Safari-only fix, the next tag might be `v0.1.1` while the other stores
still distribute `v0.1.0`. Store submission is separate.

## GitHub setup

- Under **Settings → Actions → General → Workflow permissions**, allow GitHub
  Actions to create pull requests.
- For protected `main`, install a dedicated GitHub App on this repository with
  **Contents** write access. Add just that app to the ruleset bypass list with
  **Always allow**. Set the Actions variable `CHANGELOG_APP_ID` to its client ID
  and the secret `CHANGELOG_APP_PRIVATE_KEY` to its private key. Only Changelog
  uses the app for the notes push. Without the app it uses the standard workflow
  token, which must be allowed to push to `main`.
- Reserve the same-repository `release/weft` branch for the Release workflow
  (`.github/workflows/release.yml`). Review and merge its PR as a maintainer.
  The workflow publishes from that merge event.
