# Contributing

Write all repository content and GitHub discussion in English.

## Branches and commits

Start each issue on its own branch from the current `main` after its dependencies are merged. Use `issue-<number>-<short-description>`. Keep each commit focused on one reviewable change, using the repository's configured Git identity. Check the staged diff, run the relevant verification, and record how to reproduce the result.

## Review and publication

1. When implementation and local verification are complete, commit the change, publish the issue branch, and open a pull request targeting `main`. Link the issue and include the changes, validation results, and any remaining limitations. Send the PR link to the owner for review. Honor an explicit request for an earlier review stop.
2. When the owner approves the current pull request and asks to continue, merge it after its required checks pass. Verify the merge and issue status before starting the next issue from the updated `main`. Close an issue through its final PR when all acceptance criteria are met.
3. Preserve meaningful commits in the merged history. Direct pushes, force pushes, and deletion of `main` are prohibited.

## Recovery

Keep the issue branch until the merge and verification succeed. To undo a published change, create a new issue branch and revert the relevant commit or merge commit in a reviewed PR. Verify the result with the same checks that covered the original change.

## GitHub setup

Track work through Issues and Milestones. The intended `main` ruleset requires pull requests and blocks force pushes and deletion. Add the CI check as a requirement once its check name is stable and it has run in GitHub Actions. For single-owner pull requests, record the owner's approval outside GitHub's reviewer-count requirement.
