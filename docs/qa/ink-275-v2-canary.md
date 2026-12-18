# INK-275 v2 canary — temporary, do not merge

This Markdown-only change exists solely to exercise the trusted v2 Jenkins Multibranch path for a real, non-draft GitLab merge request. The test must prove build-start SCM revision capture, trusted source/target binding, dispatch, independent completed-build observation, and retained evidence.

- Target branch: `develop`.
- Product scope: none; this is an operational acceptance probe only.
- Merge: prohibited. Keep the MR unmerged and close it after its evidence is reconciled.
- Ordinary CI activation: only after every technical interlock is independently evidenced.

## Corrected binding retry

This new docs-only revision exists solely to force a fresh MR-26 indexing attempt after restoring the already-existing trusted discovery credential reference.
