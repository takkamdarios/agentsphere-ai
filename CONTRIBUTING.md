# Contributing

## Branches

- `main` — stable demonstrable branch
- `develop` — integration branch
- `feature/*`, `fix/*`, `docs/*`, `refactor/*` — short-lived work

## Commits

Use Conventional Commits (`feat`, `fix`, `test`, `docs`, `ci`, `chore`, …).

## Pull requests

1. Open against `develop` (or `main` for hotfixes).
2. Fill `.github/PULL_REQUEST_TEMPLATE.md`.
3. Link the related OBJ issue.
4. Ensure CI is green before merge.
5. Repository write operations from local automation must respect the private Brussels publishing windows.

## Secrets

Never commit `.env`, tokens, Terraform state, or restricted datasets.
