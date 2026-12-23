# Multi-service apps in the shared stack

An application repository often has a compose file for local work with more services than the shared stack should run. Decide each service on purpose and write the decision into the project `docs/decision-log.md` (D-30, D-31).

## Which services go to the infra repository

| Local compose service | Shared VPS action |
|---|---|
| Own PostgreSQL container | Drop it. Use the shared cluster: `<APP>_POSTGRES_*` variables, `recipes-db` host, `db-password-sync`. |
| Backend / API | Keep as `<app>`. Env mapping `<APP>_X` to `X`. |
| One-shot migration job | Keep as `<app>-migrate`. The backend depends on `service_completed_successfully`. |
| Sidecar (for example a helper server) | Keep as `<app>-<role>`. Same image is fine. See the exposure note below. |
| Static frontend | Keep as `<app>-frontend` and route it in the nginx templates. |
| Dev-only service (mail catcher, admin UI) | Drop it. |

## Exposure on the shared network

Services in the shared compose file share one default network. A local `internal: true` network does not exist there. Therefore:

- A sidecar with no authentication can be reached by other apps. Allow this only for public or read-only data. Write it in the snippet comment and in the deployment guide.
- Never publish `ports:` for any service. Use `expose:` and let nginx route.

## Frontend and proxy rules

If the frontend image contains its own reverse proxy to the backend, the proxy target name differs in the shared stack (`<app>`, not `app`). Do not change the image for this. Route in the shared nginx templates instead:

- `/api/` and the health prefix go to the backend service.
- Everything else goes to `<app>-frontend`.
- Use dynamic resolution (`set $upstream ...`) for each upstream (INFRA-M05).
- The proxy rules inside the image stay for local and standalone mode. Say so in `deploy/web-folders/README.md`.

## Variables

- Required secrets use `${<APP>_X:?}` with no default, including the model or key of any external API.
- Non-secret constants that never differ per environment may be literal values in the snippet.
- Every `${VAR:?}` needs a placeholder line in the infra CI step `Validate docker-compose`, including `<APP>_IMAGE_TAG`.
- A third-party API key belongs in the VPS `.env`, not in GitHub secrets. CI tests must not need it.

## Files the app repository keeps in `deploy/web-folders/`

- `compose.snippet.yaml`: all kept services, extension anchors for the shared image and env, a comment block for the lines the infra file needs in `recipes-db`, `db-password-sync` and `nginx`.
- `sites.snippet.yaml`: `compose_services` lists every kept service. `health_path` is the real liveness path of the backend. If the infra scripts may treat it differently, say so as an assumption.
- `nginx/templates/<id>-http`, `-http-redirect`, `-https`: only for a public app.
- `README.md`: the steps, the differences from a one-image app, and the secret names.

## Validate without the infra repo

Merge the snippet with two stub services (`recipes-db`, `db-password-sync`) in a temporary directory and run `docker compose -f snippet.yaml -f stubs.yaml --env-file <dummy values> config -q`. It must pass with the dummy file and fail without it. Never use the real `.env`. Delete the temporary files.
