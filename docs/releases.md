# Releasing Weft

Use one long-lived branch, `main`. Merge short-lived feature and fix branches
through pull requests. A tag such as `v0.1.0` identifies the source for all four
browsers. Each store can review and publish its package on its own schedule.

## Cut a release

Start from a clean, up-to-date `main` after the checks pass. Choose a patch
version for fixes, a minor version for new features, or a major version for
breaking changes. Preview first, then create the annotated local tag.

```sh
uv run --locked scripts/release.py 0.1.0
uv run --locked scripts/release.py 0.1.0 --tag
```

Publish the tag with `git push origin v0.1.0` when ready. The script handles
tagging only. Build each browser package from the tagged commit, using the
version without the leading `v` in the extension manifest. Record store status
and links in the GitHub release notes.

## If one browser needs a fix

For a Safari-only fix, merge the change into `main`, tag `v0.1.1`, and submit
the Safari package. Chrome, Edge, and Firefox can stay on `v0.1.0`. Keep tags
immutable.
