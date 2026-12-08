# Bookmark Manager API

A small REST API for saving, searching, updating, and deleting personal bookmarks. It uses FastAPI and SQLite.

## Project information

- Project: Bookmark Manager API
- Course: Modern Software Engineering
- Student / group member: Kanan Aghayev
- Second group member: Not applicable (individual work)
- Group: M666i2
- Submission type: Individual work
- Version: 1.0.0
- Target date: 31 December 2026

The assignment describes a group of two. This submission was prepared by one student. No second member or review has been invented. Please confirm that an individual submission is accepted by the instructor.

## Features

- Create a bookmark with a URL, title, and tags.
- List bookmarks with text search, tag filter, and pagination.
- Get one bookmark by its ID.
- Replace a bookmark.
- Delete a bookmark.
- Keep each user's bookmarks private through API-key ownership.
- Reject duplicate URLs for the same user.
- Validate request fields and return errors in one format.
- Write structured JSON request logs.
- Provide a database health endpoint.
- Apply a simple per-API-key rate limit.

## API endpoints

| Method | Path | Purpose | Authentication |
|---|---|---|---|
| GET | `/health` | Check service and database status | No |
| POST | `/v1/bookmarks` | Create a bookmark | Yes |
| GET | `/v1/bookmarks` | List, filter, and search bookmarks | Yes |
| GET | `/v1/bookmarks/{bookmark_id}` | Get one bookmark | Yes |
| PUT | `/v1/bookmarks/{bookmark_id}` | Replace a bookmark | Yes |
| DELETE | `/v1/bookmarks/{bookmark_id}` | Delete a bookmark | Yes |

The API documentation is in `docs/openapi.yaml`. When the service is running, interactive documentation is also available at `/docs` and the generated schema is at `/openapi.json`.

## Requirements

- Python 3.12 or newer
- Docker (optional)
- Git

## Install and run locally

1. Open a terminal in the project folder.
2. Create and activate a virtual environment.

```bash
python -m venv .venv
source .venv/bin/activate
```

On Windows PowerShell, use `.venv\Scripts\Activate.ps1`.

3. Install the application packages.

```bash
python -m pip install -r requirements.txt
```

4. Generate a private API key for a user.

```bash
python scripts/generate_api_key.py --user kanan
```

Copy the printed `export API_KEYS_JSON=...` command and run it in the same terminal. The key is generated locally and is not written into the repository. Keep it private.

5. Start the service.

```bash
uvicorn src.main:app --reload --host 127.0.0.1 --port 8000
```

The API is available at `http://127.0.0.1:8000`. The health check is `http://127.0.0.1:8000/health`.

## Configuration

| Variable | Meaning | Default |
|---|---|---|
| `API_KEYS_JSON` | JSON object that maps API keys to user IDs | Required |
| `DATABASE_PATH` | SQLite database file location | `./data/bookmarks.db` |
| `RATE_LIMIT_REQUESTS` | Maximum authenticated requests in a time window | `60` |
| `RATE_LIMIT_WINDOW_SECONDS` | Rate-limit window in seconds | `60` |
| `PORT` | Port used by the container | `8000` |

Example format for `API_KEYS_JSON`:

```json
{"replace-with-a-private-key":"kanan","another-private-key":"user-two"}
```

Do not use the example values as real keys. Do not commit real keys, `.env` files, passwords, or database files. The `.env.example` file contains variable names only.

## Use the API

Set the key in a shell variable after generating it, or copy the generated value into your API client. Send it in the `X-API-Key` header.

Create a bookmark:

```bash
curl -X POST http://127.0.0.1:8000/v1/bookmarks \
  -H "Content-Type: application/json" \
  -H "X-API-Key: YOUR_API_KEY" \
  -d '{"url":"https://fastapi.tiangolo.com","title":"FastAPI docs","tags":["python","api"]}'
```

List bookmarks:

```bash
curl http://127.0.0.1:8000/v1/bookmarks -H "X-API-Key: YOUR_API_KEY"
```

Filter by tag and search by text:

```bash
curl "http://127.0.0.1:8000/v1/bookmarks?tag=python&q=FastAPI&limit=20&offset=0" \
  -H "X-API-Key: YOUR_API_KEY"
```

Get, replace, or delete one bookmark by using its `id` from the response:

```bash
curl http://127.0.0.1:8000/v1/bookmarks/BOOKMARK_ID -H "X-API-Key: YOUR_API_KEY"

curl -X PUT http://127.0.0.1:8000/v1/bookmarks/BOOKMARK_ID \
  -H "Content-Type: application/json" -H "X-API-Key: YOUR_API_KEY" \
  -d '{"url":"https://example.org","title":"Updated title","tags":["new"]}'

curl -X DELETE http://127.0.0.1:8000/v1/bookmarks/BOOKMARK_ID \
  -H "X-API-Key: YOUR_API_KEY"
```

## Test the project

Install development tools and run the test suite with coverage:

```bash
python -m pip install -r requirements-dev.txt
pytest --cov=src --cov-report=term-missing --cov-fail-under=75
```

Run lint checks:

```bash
ruff check .
```

Run the dependency vulnerability scan:

```bash
pip-audit -r requirements-dev.txt
```

The project includes both GitLab CI (`.gitlab-ci.yml`) and GitHub Actions (`.github/workflows/ci.yml`). Both run lint, tests with coverage, and `pip-audit` on pushes and merge requests or pull requests. A scan report must be reviewed and recorded in `docs/DEPENDENCY_SCAN.md` after the first pipeline run.

## Docker

Build the image:

```bash
docker build -t bookmark-manager-api .
```

Generate an API key using the command above, then start the container:

```bash
docker run --rm -p 8000:8000 \
  -e API_KEYS_JSON="$API_KEYS_JSON" \
  -e DATABASE_PATH=/data/bookmarks.db \
  -v bookmark_data:/data \
  bookmark-manager-api
```

Or use Docker Compose after setting `API_KEYS_JSON` in your shell:

```bash
docker compose up --build
```

The SQLite database is stored in a persistent Docker volume when using the commands above. The container runs as a non-root user.

## Git workflow and release

The intended workflow is documented in `docs/WORKFLOW.md`:

1. Create a short feature branch from `main`.
2. Make a focused change and run tests and lint checks.
3. Push the branch and open a merge request or pull request.
4. Review the diff and pipeline results before merging.
5. Merge only after required checks pass.
6. Update `CHANGELOG.md` and create a semantic version tag.

The initial release version is `1.0.0`. After creating the remote repository, publish the tag with:

```bash
git tag -a v1.0.0 -m "Release 1.0.0"
git push origin v1.0.0
```

No remote repository, merge request, or review has been created by this generated project bundle. Add your actual repository and process evidence before submission. To publish on GitHub, run `git init`, `git branch -M main`, `git add .`, `git commit -m "Initial project version 1.0.0"`, `git remote add origin https://github.com/your-username/bookmark-manager-api.git`, and `git push -u origin main`. To create a GitLab mirror for the requested report link, add `git remote add gitlab https://gitlab.com/your-username/bookmark-manager-api.git` and push with `git push -u gitlab main`.

## Repository and report link

GitHub repository (for your planned upload): `https://github.com/your-username/bookmark-manager-api`

GitLab repository (placeholder requested in the report): `https://gitlab.com/your-username/bookmark-manager-api`

Replace `your-username` with the correct username and project path after creating the repository. GitHub Actions runs on GitHub; GitLab CI runs on GitLab.

## Project structure

```text
.
├── .gitlab-ci.yml
├── .github/workflows/ci.yml
├── Dockerfile
├── README.md
├── PROJECT_REPORT.docx
├── CHANGELOG.md
├── requirements.txt
├── requirements-dev.txt
├── pyproject.toml
├── compose.yaml
├── src/
│   ├── auth.py
│   ├── database.py
│   ├── main.py
│   └── schemas.py
├── tests/
│   ├── conftest.py
│   └── test_bookmarks.py
├── scripts/
│   └── generate_api_key.py
└── docs/
    ├── openapi.yaml
    ├── CHANGELOG.md
    ├── SECURITY.md
    ├── SLO.md
    ├── DEPENDENCY_SCAN.md
    └── WORKFLOW.md
```
