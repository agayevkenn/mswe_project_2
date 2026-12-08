# Security Notes

## Service and protected data

The Bookmark Manager API stores website URLs, titles, tags, user ownership IDs, and timestamps. It does not download or open saved URLs. Every bookmark belongs to the user identity mapped to the API key used for the request.

## Main risks and controls

| Risk | Possible effect | Control in this project |
|---|---|---|
| Missing or stolen API key | An unauthorized person may read or change bookmarks | All bookmark routes require an `X-API-Key`; keys are configured through an environment variable and are not stored in source code |
| Access to another user's data | A user may try to read, update, or delete another user's bookmark | Every database read and write checks both the bookmark ID and the authenticated owner ID |
| SQL injection | User input may change a database query | SQL statements use placeholders and parameterized values; user text is never joined into SQL syntax |
| Invalid or oversized input | Bad data may be stored or requests may use too many resources | Pydantic validates URLs, title length, tag count, tag length, search length, and pagination values; unknown JSON fields are rejected |
| Duplicate records | A user may save the same URL more than once | A unique database index prevents the same URL from being saved twice by the same user; the API returns HTTP 409 |
| Excessive requests | One key may send too many requests | A per-key fixed-window rate limit returns HTTP 429 and a `Retry-After` header |
| Database or application errors | Internal details may be exposed or the service may stop | Errors use a consistent response shape; unexpected errors are logged and return a generic HTTP 500 response |
| Secret leakage through Git | Attackers may reuse an exposed API key | `.gitignore` excludes `.env`; keys are generated locally and passed through environment variables; CI does not need a production key |
| Container compromise | A service process may have excessive permissions | The Docker image runs as a non-root user and stores its database in a mounted data directory |
| Server-side request forgery | A malicious URL may cause the service to contact internal services | The API stores URLs as text and never makes outbound requests to them |

## Authentication and authorization

The `API_KEYS_JSON` environment variable contains a JSON object. Each key maps to one user ID, for example `{"private-key-value":"kanan"}`. Use `scripts/generate_api_key.py` to generate a random key. Send the key in the `X-API-Key` header. The service compares supplied keys with configured keys and uses the mapped user ID for every database operation.

A missing or invalid key returns HTTP 401. If authentication is not configured correctly, bookmark requests fail closed with HTTP 503. The health endpoint is public so a container health check can use it.

## Secret handling

Do not put real API keys in Python files, the README, test fixtures used outside local tests, the Git repository, or screenshots. Keep local values in the shell environment or an untracked `.env` file. Use GitLab CI/CD protected variables for any future deployment secrets. Rotate a key by removing the old mapping and adding a newly generated key.

## Remaining limitations

The current rate limiter stores counters in process memory. It resets when the application restarts and is not shared between multiple replicas. The project is intended for a small course service, not a high-traffic public deployment. For production, use a shared rate-limit store, HTTPS at a reverse proxy, key rotation and revocation management, monitoring, backups, and a managed secret store.

## Dependency scanning

GitLab CI runs `pip-audit -r requirements-dev.txt`. The first scan result must be reviewed and recorded in `DEPENDENCY_SCAN.md`. Do not ignore a finding without recording its package, severity or advisory, the selected fix, and the result of the follow-up scan.
