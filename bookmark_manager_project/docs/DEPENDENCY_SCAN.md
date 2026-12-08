# Dependency Vulnerability Scan Record

## Scan configuration

The GitLab pipeline runs this command in the `security_scan` job:

```bash
pip-audit -r requirements-dev.txt
```

The scan covers the application and development dependencies declared in `requirements-dev.txt`. The job fails when `pip-audit` reports an unresolved vulnerability.

## Initial scan status

**Status: Pending first GitLab pipeline run.**

A scan result is not included in this generated project bundle. The environment used to prepare the project could not reach the Python package index, so `pip-audit` could not be installed and run here. This is not evidence that the dependencies have zero vulnerabilities.

| Package | Finding / advisory | Severity | Action | Follow-up result |
|---|---|---|---|---|
| Not assessed yet | Awaiting first `pip-audit` run | Not assessed | Run the GitLab `security_scan` job and add one row for every finding | Pending |

## How to update this record

1. Push the project to GitLab and wait for the `security_scan` job.
2. Copy each package name, installed version, advisory ID, and fixed version from the scan output.
3. Upgrade the affected package to a fixed compatible version, or document a justified mitigation if no fixed version exists.
4. Re-run the scan and record the result in the final column.
5. Keep this file updated for later dependency changes.

Do not write "no vulnerabilities found" until a real scan completes successfully.
