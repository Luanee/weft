---
description: Collect merged changes, review a release pull request, and publish one Weft tag for all four browsers.
---

# Releasing Weft

You choose when to release. If five pull requests merge into `main`, all five
appear under [Latest Changes](release-notes.md#latest-changes). You can review
them together in one release PR. Merging that PR publishes one GitHub Release
for Chrome, Edge, Firefox, and Safari.

## After each merge

The Changelog workflow (`.github/workflows/changelog.yml`) updates only
`docs/release-notes.md`. This is the sole exception to the PR rule on `main`.

Write a PR title that describes the change to a reader. For example, use
“Keep popup settings after a Firefox update” for a settings fix. Each entry
links to the PR and credits its author. With multiple [labels](labels.md),
the first matching row determines the section.

| Label                     | Section  |
| ------------------------- | -------- |
| `enhancement`             | Features |
| `bug`                     | Fixes    |
| `documentation`           | Docs     |
| `maintenance`, `internal` | Internal |
| Other or missing          | Other    |

## When the batch is ready

1. **Prepare the release.** Wait for Changelog to finish. In GitHub, choose
   **Actions → Release → Run workflow** on `main`. Enter a higher version,
   such as `0.1.0`, without the `v` prefix.
2. **Review the PR from `release/weft`.** Check that `package.json` has the
   requested version and the release notes move the pending entries into
   a dated section. Verify each change belongs in this release.
3. **Merge to publish.** The workflow tags the merge commit with an annotated
   tag such as `v0.1.0` and publishes the reviewed notes on GitHub. To cancel,
   close the PR without merging.

!!! warning "Another PR merged during review"

    Wait for Changelog, then run Release again with the same version to
    refresh the open PR. Review the updated diff. The workflow regenerates
    both files, so edits made directly on `release/weft` can be lost.

## Browser packages

The Quality workflow builds and validates Chrome, Edge, Firefox and Safari ZIPs
on each PR. When you merge the release PR, it runs again on that merge commit.
Only after those checks pass does Release tag the commit and attach all four
archives to one GitHub Release. If a package is missing, publication stops.

[Load an unsigned build](installation.md) to test it locally. Store submission
is separate. Safari distribution also requires Apple packaging and signing.

## Troubleshooting

??? question "A change is missing or listed in the wrong section"

    Check that the PR merged into `main`. Correct its title or labels and
    rerun Changelog. It rebuilds pending entries from merged PRs, skips
    the release PR itself, and preserves published sections.

??? question "A tag exists but the GitHub Release is missing"

    Rerun the failed publish job. It reuses the tag if it points to the
    release PR merge commit. If the tag points elsewhere, the job stops
    without moving it.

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
