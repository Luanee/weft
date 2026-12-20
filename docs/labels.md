# GitHub labels

Use one issue for a shared problem across browsers. Split it when each browser
needs a different fix or release schedule.

| Group   | Labels                                                                                                  | How to choose                                                                                                                    |
| ------- | ------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------- |
| Kind    | `bug`, `enhancement`, `maintenance`, `question`                                                         | Pick the main reason for the issue.                                                                                              |
| Browser | `browser: chrome`, `browser: edge`, `browser: firefox`, `browser: safari`                               | Add each confirmed browser. Leave blank for browser-independent work or while investigating.                                     |
| Area    | `documentation`, `internal`, `ui`, `content scripts`, `background`, `storage`, `permissions`, `release` | Pick the parts that need changes. Use `internal` for developer tooling and CI.                                                   |
| Triage  | `regression`, `needs info`, `blocked`                                                                   | Record the last working version, missing information, or blocking dependency in the issue. Remove temporary flags when resolved. |

## Examples

| Issue                                                        | Labels                                                                |
| ------------------------------------------------------------ | --------------------------------------------------------------------- |
| Popup forgets settings in Firefox and Safari after an update | `bug`, `regression`, `storage`, `browser: firefox`, `browser: safari` |
| Chrome setup guide points to the wrong build folder          | `bug`, `documentation`, `browser: chrome`                             |
| Update Biome in CI                                           | `maintenance`, `internal`                                             |
| Add keyboard navigation to the options page                  | `enhancement`, `ui`                                                   |

## Sync the catalog

Edit [the catalog](../.github/labels.json) to change label names, colors, or
descriptions. From the worktree, use an authenticated GitHub CLI account with
permission to manage labels. Replace `OWNER/REPO` with the target repository.

```sh
pnpm labels:sync OWNER/REPO
```

The command creates missing labels and updates the color and description of
matching labels. Other labels and issue assignments stay intact. You can rerun
it after an interrupted sync. Rename existing labels in GitHub before changing
their names in the catalog to preserve assignments.
