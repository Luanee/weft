---
description: Choose labels for Weft issues and pull requests and sync the GitHub label catalog.
---

# GitHub labels

Keep a shared problem in one issue. For example, if the popup forgets settings
in Firefox and Safari after an update, use `bug`, `regression`, `storage`,
`browser: firefox`, and `browser: safari`. Split the issue if the fixes or
release schedules differ.

## Template labels

The **Apply template labels** workflow runs once when you open an issue or
pull request. If you change a selection later, update the labels in the GitHub
sidebar.

=== "Issues"

    GitHub applies the labels in `.github/ISSUE_TEMPLATE/`. For a bug report,
    the workflow also labels each browser you select under **Affected browsers**.

    | Issue form | Labels |
    | --- | --- |
    | Report a bug | `bug` |
    | Suggest a feature | `enhancement` |
    | Improve the documentation | `documentation` |
    | Plan internal work | `maintenance`, `internal` |
    | Ask a question | `question` |

=== "Pull requests"

    Check the relevant boxes in `.github/pull_request_template.md` before
    submitting. Select a browser only for a browser-specific change.

    | Change type | Label |
    | --- | --- |
    | Bug fix | `bug` |
    | Feature or improvement | `enhancement` |
    | Documentation | `documentation` |
    | Maintenance | `maintenance` |
    | Internal tooling | `internal` |

    A PR can have several labels. The [release notes](releases.md#after-each-merge)
    use the first match in the changelog's priority order.

## Triage an issue

**Browser**

:   Apply `browser: chrome`, `browser: edge`, `browser: firefox`, or
    `browser: safari` for each confirmed browser. Leave these off when the
    issue is browser-independent or you haven't reproduced it yet.

**Area**

:   Choose the parts that need work. Use `ui`, `content scripts`, `background`,
    `storage`, or `permissions` for the extension, `documentation` for the
    guides, `release` for publishing, and `internal` for tooling or CI.

**Triage status**

:   For a `regression`, record the last working version. For `needs info` or
    `blocked`, say what is missing and remove the label once you have it.

## Sync the catalog

Run the sync before accepting submissions so GitHub can find every label.
Edit `.github/labels.json` in your worktree. Replace `OWNER/REPO` with the
target repository and use a GitHub CLI account that can manage its labels.

```sh title="Preview label names and colors locally"
uv run --locked scripts/sync_labels.py OWNER/REPO --dry-run
```

```sh title="Create or update labels on GitHub"
uv run --locked scripts/sync_labels.py OWNER/REPO
```

The sync updates colors and descriptions by name. It leaves unrelated labels
alone. If the sync stops partway through, rerun the same command.

!!! tip "Keep existing assignments when renaming a label"

    Rename the label in GitHub first, then update the catalog and any forms
    or workflows that reference the old name. Otherwise the sync creates a
    second label.
