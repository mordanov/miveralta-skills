# Security standard

## 1. Purpose

Protect secrets, accounts, data and the host. This standard has the highest priority in the hierarchy (level 1, see `standards/README.md`).

## 2. Scope

Applies to all code, configuration, CI and compose files. This file is the only owner of secret, password, JWT, CORS, upload and exposure rules. Other standards link here. Container hardening is in `standards/docker.md`. nginx headers are in `standards/infrastructure.md`. Deploy key handling is in `standards/cicd.md`.

## 3. Mandatory requirements

- `SEC-M01 [D-42]` No secret value MUST be committed. `.gitignore` MUST contain `.env`, `.env.*` (with `!.env.example`), `*.pem`, `*.key`, `*.keystore`, `*.jks`, `credentials.json` and `*.session`.
- `SEC-M02 [D-42]` A leaked secret MUST be rotated. Removal from git history is not enough.
- `SEC-M03 [D-43]` Production secrets MUST live in the VPS `.env` (mode 0600, owner `deploy`) or in GitHub Secrets. Compose MUST require them with `${VAR:?}` and MUST NOT give them a default value, including database passwords (see `DOCKER-M09`).
- `SEC-M04 [D-43]` No secret MUST pass through `VITE_*` variables or Docker build args. Browser-side keys (maps) are public and MUST be referrer restricted.
- `SEC-M05 [D-44]` Passwords MUST use argon2id (preferred) or bcrypt.
- `SEC-M06 [D-44]` Secret comparison MUST use `secrets.compare_digest`.
- `SEC-M07 [D-44]` There MUST be no default users or default passwords. Seed users only through an explicit one-time command or migration, not on every start.
- `SEC-M08 [D-45]` JWT MUST use **PyJWT**. HS256 MUST use a secret of at least 32 bytes. New code MUST NOT use `python-jose`.
- `SEC-M09 [D-45]` When a browser client exists, tokens MUST go in `HttpOnly`, `Secure`, `SameSite=Lax` cookies.
- `SEC-M10 [D-46]` CORS MUST use an explicit origin list from settings. It MUST NOT use `*` together with credentials.
- `SEC-M11 [D-47]` Uploads MUST apply a size limit first, then a magic-byte MIME check, generated file names, storage outside the web root, and serving through an authenticated route.
- `SEC-M12 [D-47]` Outbound fetches of user-given URLs MUST use an allow-list and https only.
- `SEC-M13 [D-47]` Webhooks MUST verify a signature or shared secret.
- `SEC-M14 [D-49]` Containers MUST NOT mount `/var/run/docker.sock` unless a maintenance service needs it and the reason is documented.
- `SEC-M15 [D-49]` Management UIs (for example pgweb) and database ports MUST NOT be published in production compose.
- `SEC-M16 [D-06]` Production MUST refuse weak or missing secrets at startup. Implementation: `PY-M07`.
- `SEC-M17 [D-09]` Error responses MUST NOT leak internal details. Implementation: `ARCH-M04`.

## 4. Recommended practices

- `SEC-R01 [D-48]` Login and expensive endpoints SHOULD be rate-limited in nginx and in the app.
- `SEC-R02 [D-40]` Secret scanning (gitleaks) SHOULD run in pre-commit or CI. A dependency audit SHOULD run in CI. See `CICD-R01`.
- `SEC-R03 [D-45]` Multi-service JWT SHOULD use RS256 with PEM keys from env.
- `SEC-R04 [D-34]` HTTPS sites SHOULD send security headers. See `INFRA-R01`.
- `SEC-R05 [D-27]` Production containers SHOULD be hardened. See `DOCKER-R01`.

## 5. Optional practices

- `SEC-O01 [D-44]` An existing project MAY keep bcrypt hashes. New projects use argon2id.
- `SEC-O02 [D-45]` A single-service app MAY use HS256 instead of RS256 (with a long secret).
- `SEC-O03 [D-47]` Assumption: virus scanning of uploads MAY be added. No inspected repo does it.

## 6. Anti-patterns

| Anti-pattern | Seen in | Do instead |
|---|---|---|
| Tracked secret file `backend/.env` | poetry-site | Ignore, rotate, use `.env.example`. File contents were not read. |
| Tracked `project-administrator/credentials.json` | home-resource-consumption | Same. |
| `SECRET_KEY="super-secret-key"` default | budget-site, news-site, family-kitchen-recipes, movie-catalog | `SecretStr` with no default. |
| `VITE_KITCHEN_SERVICE_PASSWORD` in a public bundle | budget-site | Keep it server-side. |
| `password1` default users | budget-site | One-time seed command. |
| Plaintext password compare | family-admin-routine | argon2id plus `compare_digest`. |
| `python-jose` | budget-site, news-site, movie-catalog, google-timeline, home-resource-consumption, doc-forge, family-kitchen-recipes, family-admin-routine, ideal-city-finder | PyJWT. The claim about its maintenance is a judgement from release history. Verify it before a security audit. |
| Cookie without `Secure` | Cooking_course (fixed later in fitstars) | `Secure` flag. |
| `allow_origins=["*"]` with credentials | news-site, poetry-site, family-kitchen-recipes, label-system | Explicit list. |
| Public `/uploads` | budget-site, portuguese-expenses | Authenticated route. |
| Unauthenticated webhook | poetry-site | Signature check. |
| `docker.sock` mounted | family-admin-routine | Remove, or document. |
| pgweb on port 5433 | portuguese-expenses | Remove. |

## 7. Implementation examples

`.gitignore` block:

```gitignore
.env
.env.*
!.env.example
*.pem
*.key
*.keystore
*.jks
credentials.json
*.session
```

Passwords and comparison:

```python
import secrets

from argon2 import PasswordHasher

ph = PasswordHasher()
hashed = ph.hash(password)
ph.verify(hashed, password)  # raises on mismatch

if not secrets.compare_digest(received_token, expected_token):
    raise AppError("FORBIDDEN", 403)
```

JWT and cookie:

```python
import jwt

token = jwt.encode({"sub": user_id, "exp": expires}, secret, algorithm="HS256")
response.set_cookie("access_token", token, httponly=True, secure=True, samesite="lax")
```

CORS:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,  # explicit list, never ["*"]
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)
```

Upload check:

```python
import magic

data = await file.read(MAX_BYTES + 1)
if len(data) > MAX_BYTES:
    raise AppError("FILE_TOO_LARGE", 413)
if magic.from_buffer(data, mime=True) not in ALLOWED_MIME:
    raise AppError("FILE_TYPE_NOT_ALLOWED", 415)
stored_name = f"{uuid.uuid4().hex}.bin"  # generated, outside web root
```

Webhook secret:

```python
if not secrets.compare_digest(request.headers.get("X-Webhook-Secret", ""), settings.webhook_secret.get_secret_value()):
    raise HTTPException(status_code=401)
```

## 8. Validation requirements

- `git ls-files | grep -E '(^|/)(\.env|credentials\.json)$|\.(pem|key|jks|keystore|session)$'` returns nothing except `.env.example` (`SEC-M01`).
- `grep -nE '^(\.env|\*\.pem|\*\.key|credentials\.json|\*\.session)' .gitignore` finds each entry (`SEC-M01`).
- `gitleaks detect --no-banner` passes (`SEC-R02`).
- `grep -rn "python-jose\|from jose" pyproject.toml app/` returns nothing (`SEC-M08`).
- `grep -rn 'allow_origins=\["\*"\]' app/` returns nothing (`SEC-M10`).
- `grep -rn "docker.sock" docker-compose*.yml deploy/` returns nothing, or a documented reason exists (`SEC-M14`).
- `grep -rn "VITE_.*\(SECRET\|PASSWORD\|TOKEN\)" .` returns nothing (`SEC-M04`).
- `docker compose config` shows no published database or pgweb port (`SEC-M15`).
- A test confirms an upload with a wrong MIME type or oversize body is rejected (`SEC-M11`).

## 9. Source references

- family-archive, family-assistant: argon2, app rate limits, `SecretStr` and weak-secret refusal (family-assistant)
- portuguese-expenses: RS256 PyJWT, `python-magic`, secret echoed in SSH command (anti-pattern)
- math-racers, poetry-site: PyJWT. math-racers: Makefile trivy, `pip-audit`
- solfeo-exercises: `X-Accel-Redirect`, `pip-audit --strict`
- asmt_ase1_pdp: `allowed_hosts`
- home-resource-consumption: nginx `limit_req`
- fitstars: `Secure` cookie fix
- web-folders: VPS `.env` handling
- Decisions: D-06, D-09, D-27, D-34, D-40, D-42, D-43, D-44, D-45, D-46, D-47, D-48, D-49
