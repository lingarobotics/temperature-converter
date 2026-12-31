# Temperature Converter

An independently deployable temperature-conversion application intended to exercise NeuroForge Nexus multi-project delivery. It is a real FastAPI service with a small browser UI, API documentation, health endpoints, automated tests, a Docker image and a GitHub Actions workflow that publishes to GitHub Container Registry (GHCR).

## Supported conversions

- Celsius
- Fahrenheit
- Kelvin
- Rejects non-finite values and temperatures below absolute zero.

## Run locally

Requires Python 3.12+.

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate

python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8080
```

Open http://localhost:8080. API documentation: http://localhost:8080/docs.

## Verify

```bash
python -m pytest
```

Useful endpoints:

- `GET /health/live`
- `GET /health/ready`
- `GET /version`
- `POST /api/v1/convert`

Example request:

```json
{
  "value": 100,
  "from_unit": "celsius",
  "to_unit": "fahrenheit"
}
```

## Build and run with Docker

```bash
docker build -t temperature-converter:local .
docker run --rm -p 8080:8080 temperature-converter:local
```

## GitHub repository and OCI publication

Create a GitHub repository named `temperature-converter` under `lingarobotics`, with default branch `main`, then push this project.

The workflow at `.github/workflows/build-and-publish.yml`:
1. Runs the test suite on pull requests.
2. Runs tests before publishing on pushes to `main`, version tags (`v*`) and manual dispatch.
3. Publishes the OCI image to `ghcr.io/lingarobotics/temperature-converter`.
4. Uses the repository-scoped `GITHUB_TOKEN`; no long-lived registry password is required.

The expected OCI repository is:

`ghcr.io/lingarobotics/temperature-converter`

After the first successful publication, inspect the package in GitHub Packages and set its visibility according to your deployment policy. Do not assume the package is public by default.

## NeuroForge Nexus onboarding

1. Register the GitHub repository with the NeuroForge GitHub App installation.
2. Configure an approved pipeline for repository `lingarobotics/temperature-converter`, branch `main`, and workflow `Build and publish OCI image`.
3. Associate the OCI repository `ghcr.io/lingarobotics/temperature-converter`.
4. Register the OCI workload using a stable key such as `temperature-converter`.
5. Configure target-specific registry pull credentials and deployment settings through the approved NeuroForge configuration flow.
6. Keep execution disabled until the target, provider permissions, health checks and approvals have been validated.

The existing generation-5 converter demonstration is separate and is not adopted or modified by this repository.

## Runtime configuration

- `PORT` (default `8080`)
- `APP_VERSION` (default `0.1.0`)
- `GIT_SHA` (default `local`)

No database or external service is required.
