# FastAPI Cloud Run App

FastAPI service deployed on Google Cloud Run with Cloud Build CI/CD and blue-green style traffic rollout.

Repository: `https://github.com/hrshimpi/cloudrun-cicd`

## Table of Contents

- Architecture
- Prerequisites
- Project Structure
- Run Locally
- Run with Docker
- CI/CD Pipeline
- Blue-Green Deployment Flow
- Environment Variables
- Monitoring and Rollback
- Troubleshooting

## Architecture

Git push -> Cloud Build trigger -> Build/test/push -> Cloud Run deploy -> Traffic migration

## Prerequisites

- Python 3.11+
- Docker
- Google Cloud project with Cloud Run, Cloud Build, and Artifact Registry enabled
- IAM permissions for Cloud Build service account to deploy Cloud Run

## Project Structure

```text
cloudrun-cicd/
  cloudbuild.yaml
  Dockerfile
  app/
    app.py
    requirements.txt
    requirements-dev.txt
    test_app.py
```

## Run Locally

1. Create and activate a virtual environment.

```bash
python -m venv venv
venv\Scripts\activate
```

2. Install dependencies.

```bash
pip install -r app/requirements.txt
```

3. Start the API.

```bash
cd app
uvicorn app:app --host 0.0.0.0 --port 8080 --workers 1
```

4. Open endpoints.

- App: `http://localhost:8080/`
- Health: `http://localhost:8080/health`
- Swagger UI: `http://localhost:8080/docs`
- ReDoc: `http://localhost:8080/redoc`

## Run with Docker

```bash
docker build -t cloudrun-cicd .
docker run -p 8080:8080 cloudrun-cicd
```

Verify:

```bash
curl http://localhost:8080/health
```

## CI/CD Pipeline

`cloudbuild.yaml` now supports both `dev` and `prod` deployments using Cloud Build substitutions.

Pipeline behavior by environment:

1. Common stages for both environments: test, build, push, deploy, health check, cleanup.
2. `dev`: deploys directly to `cloudrun-cicd-dev-service`.
3. `prod`: deploys candidate revision with no traffic, validates health, then shifts traffic (10% -> 50% -> 100%).

Pipeline stages:

1. Run tests.
2. Build container image.
3. Push image to Artifact Registry.
4. Deploy new Cloud Run revision.
5. Run health checks.
6. For `prod`, shift traffic in steps (10% -> 50% -> 100%).
7. Clean up older revisions.

### Create Triggers

Create separate triggers for `dev` and `prod` so each passes a different `_DEPLOY_ENV` value.

Dev trigger (for `develop` branch):

```bash
gcloud builds triggers create github \
  --name="cloudrun-cicd-dev-trigger" \
  --repo-name="cloudrun-cicd" \
  --repo-owner="hrshimpi" \
  --branch-pattern="^develop$" \
  --build-config="cloudbuild.yaml" \
  --substitutions="_DEPLOY_ENV=dev"
```

Prod trigger (for `main` branch):

```bash
gcloud builds triggers create github \
  --name="cloudrun-cicd-prod-trigger" \
  --repo-name="cloudrun-cicd" \
  --repo-owner="hrshimpi" \
  --branch-pattern="^main$" \
  --build-config="cloudbuild.yaml" \
  --substitutions="_DEPLOY_ENV=prod"
```

### Key Substitutions

- `_DEPLOY_ENV`: `dev` or `prod`
- `_SERVICE_NAME_DEV`: default `cloudrun-cicd-dev-service`
- `_SERVICE_NAME_PROD`: default `cloudrun-cicd-service`
- `_REGION`: default `us-central1`
- `_AR_REPO`: Artifact Registry repository (default `my-repo`)
- `_IMAGE_NAME`: container image name (default `cloudrun-cicd`)

### Required IAM Roles for Cloud Build Service Account

- `roles/run.admin`
- `roles/iam.serviceAccountUser`

## Blue-Green Deployment Flow

This repository uses Cloud Run revisions and traffic splitting to approximate blue-green deployment:

1. Deploy new revision as candidate (`0%` user traffic).
2. Validate health checks.
3. Shift traffic gradually.
4. Route all traffic to the latest stable revision.
5. Keep recent revisions for quick rollback.

## Environment Variables

| Variable | Purpose | Default |
|---|---|---|
| `PORT` | HTTP port used by Cloud Run container | `8080` |
| `PYTHONUNBUFFERED` | Flush Python logs directly to stdout/stderr | `1` |
| `PYTHONDONTWRITEBYTECODE` | Disable `.pyc` generation | `1` |
| `ENV` | Runtime environment label | `production` |

## Monitoring and Rollback

List revisions:

```bash
gcloud run revisions list \
  --service=cloudrun-cicd-service \
  --region=us-central1
```

Check current traffic split:

```bash
gcloud run services describe cloudrun-cicd-service \
  --region=us-central1 \
  --format="value(status.traffic)"
```

Rollback to a previous revision:

```bash
gcloud run services update-traffic cloudrun-cicd-service \
  --region=us-central1 \
  --to-revisions=<REVISION_NAME>=100
```

Read service logs:

```bash
gcloud run services logs read cloudrun-cicd-service \
  --region=us-central1 \
  --follow
```

## Troubleshooting

Build failures:

```bash
gcloud builds list --limit=5
gcloud builds log <BUILD_ID>
```

Deployment issues:

```bash
gcloud run services describe cloudrun-cicd-service --region=us-central1
gcloud run revisions list --service=cloudrun-cicd-service --region=us-central1
```

Application runtime issues:

```bash
gcloud run services logs read cloudrun-cicd-service --region=us-central1 --limit=50
```

## References

- FastAPI: https://fastapi.tiangolo.com/
- Uvicorn: https://www.uvicorn.org/
- Cloud Run: https://cloud.google.com/run/docs
- Cloud Build: https://cloud.google.com/build/docs

## License

MIT