# Changelog

All notable changes are listed here. The project uses semantic versioning.

## [1.0.0] - 2026-12-08

### Added
- REST endpoints to create, list, search, read, update, and delete bookmarks.
- API-key authentication and per-user bookmark ownership.
- URL duplicate detection per user.
- Request validation and a consistent error response format.
- SQLite storage with parameterized SQL statements.
- JSON request logs and a database health endpoint.
- Per-API-key rate limiting.
- Automated tests with coverage reporting.
- Ruff lint and format checks.
- `pip-audit` dependency scan job in GitLab CI.
- Dockerfile and Docker Compose configuration.
- OpenAPI specification, security notes, SLO description, and workflow documentation.

### Notes
- Version `1.0.0` is the initial release version declared by the project.
- The Git tag must be created and pushed after the repository is created.
