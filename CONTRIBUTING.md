# Contributing

Thanks for helping improve DevSphere. Keep pull requests focused, explain
user-visible behavior, and include tests for changed behavior.

## Development setup

Follow the setup steps in [README.md](README.md). Use a local `.env` and never
commit secrets or real user data.

## Before opening a pull request

- Run the relevant backend tests, Ruff, and Black checks.
- Run the frontend lint and production build when client files change.
- Update API, schema, or architecture documentation when behavior changes.
- Keep database changes in Alembic migrations; do not create production tables
  from application startup code.

## Pull requests

Use the pull request template, link related issues, and describe migration,
security, and configuration impacts. A maintainer review is required before
merging.
