# Deployment

## Local SQLite slice

```powershell
cd backend
.\.venv\Scripts\activate
$env:PYTHONPATH=".."
uvicorn app.main:app --reload --port 8000
```

```powershell
cd frontend
npm run dev
```

## Docker Compose

Requires Docker Desktop running:

```powershell
docker compose up --build
```

## Kubernetes (local)

```powershell
kubectl apply -f infrastructure/kubernetes/namespace.yaml
kubectl apply -f infrastructure/kubernetes/api-deployment.yaml
```

Images must exist locally as `agentsphere-api:local`. Helm chart under `infrastructure/helm/agentsphere` is incomplete until values are wired to templates.

## Terraform

```powershell
cd infrastructure/terraform
terraform fmt -check
terraform init
terraform validate
```

Do not apply paid cloud resources without explicit approval.
