# config

`infrastructure.example.yaml` holds the shared VPS parameters used by the platform: secret names, paths, the infra repository layout, registry, PostgreSQL and nginx names (D-32).

## Use

1. Copy it: `cp infrastructure.example.yaml infrastructure.yaml`.
2. Replace `<owner>` and adjust paths if your server differs.
3. Skills read `infrastructure.yaml` when it exists, otherwise the example.

## Rules

- Names and paths only. Never a secret value, a real host name or an IP address.
- `infrastructure.yaml` is ignored by Git (see `.gitignore` here).
- Secret values live in GitHub Secrets and in the server `.env` file (mode 0600).
