# Version Control and Collaboration Workflow

## Branch rules

- `main` is the stable branch.
- Create a short branch for each change, for example `feature/bookmark-search` or `fix/tag-validation`.
- Do not push feature work directly to `main`.
- Open a merge request for every change and include a clear summary and test evidence.
- Run lint, tests, and the dependency scan before merging.
- Review the changed files and pipeline output before merging.

## GitLab setup

After creating the repository:

1. Push the initial project to GitLab.
2. Open **Settings > Repository > Branch rules** (the exact menu name may vary) and protect `main` against direct pushes.
3. Require a merge request to merge into `main`.
4. Require the pipeline to pass before merge.
5. Add a second reviewer if the course requires two-person review.

## Release process

The project declares version `1.0.0`. Before a release:

1. Update `CHANGELOG.md`.
2. Check that the pipeline passes.
3. Create a semantic version tag such as `v1.0.0`.
4. Push the tag to GitLab.

## Actual process evidence

This bundle contains the workflow configuration and instructions, but it does not contain real remote merge requests, reviewer approvals, or pipeline screenshots. These can only be created after the repository is pushed to GitLab. The project author worked alone; no second contributor or reviewer is claimed. The assignment states that groups should contain two members, so the student should confirm that a solo submission is permitted or add a partner before final submission.

## GitHub Actions

The repository also includes `.github/workflows/ci.yml`. When the project is pushed to GitHub, it runs lint, tests with coverage, and the dependency scan on pushes and pull requests. Protect the `main` branch in GitHub repository settings and require pull-request review and passing status checks before merging.
