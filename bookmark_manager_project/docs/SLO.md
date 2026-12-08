# Service Level Objectives

The objectives below describe the expected behavior of this small course project. They are targets, not measured production results.

## SLO 1: Availability

**Target:** At least 99% successful availability in each calendar month, measured by one-minute checks of `GET /health`.

**Reason:** This is a small API with one application process and a local SQLite database. A 99% target is realistic for a learning project while still requiring the service and its database to remain usable. A failed health check or a connection failure counts as unavailable.

## SLO 2: Response time

**Target:** At least 95% of successful API requests should complete within 500 milliseconds over a calendar month, for a small database and normal course-project use.

**Reason:** The service performs short SQLite queries and does not call external services. A 500 ms target gives room for local disk and container overhead while keeping the API responsive. Measure request duration from the structured `duration_ms` field in JSON logs. Exclude requests rejected before application processing only if the measurement policy is documented consistently.

## Measurement and response

- Probe `/health` once per minute from an external monitor for availability.
- Collect JSON application logs and calculate the 95th percentile of `duration_ms` for API requests.
- Review results monthly or before the project demonstration.
- When an objective is missed, inspect health failures and slow-request logs, reproduce the problem, fix it, and record the change in the changelog.

The project includes the health endpoint and duration logs. It does not include a hosted monitoring service, alert manager, or historical SLO dashboard, so the objectives still need an external measurement source for a real report.
