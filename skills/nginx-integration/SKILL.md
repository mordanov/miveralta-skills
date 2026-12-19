---
name: nginx-integration
description: Exposes an app through the shared nginx of the web-folders infrastructure - sites.yaml entry, the three templates (http, http-redirect, https), dynamic upstream resolution, Let's Encrypt certbot webroot, security headers, per-site body size, WebSocket headers, and nginx -t before reload, without touching other apps' files. Optional, only for public apps. Use when the user says "make it public", "add a domain", "add nginx config", "enable HTTPS", "websocket through nginx", or "nginx returns 502".
---

# nginx-integration

**Platform root.** Find the platform root: resolve the real path of this skill directory (`readlink -f` of the directory that contains this SKILL.md) and go up two levels; paths written as `<platform>/…` are relative to that root.

Rules: `<platform>/standards/infrastructure.md` and `security.md`. Snippets: `references/nginx-snippets.md`. Config source: `<platform>/config/infrastructure.yaml` (copy of `infrastructure.example.yaml`).

## When to use
- The app must be reachable from the internet over HTTPS through the shared nginx.

## When NOT to use
- The app is private, a polling bot, or runs standalone with no domain. Nginx is optional (D-33): do not add it.

## Inputs to collect
- Domain(s), app service name and port, max upload size, WebSocket needed?, login endpoint for rate limiting, infra repo path (from `config/infrastructure.yaml`).

## Procedure
1. Confirm the answer "public: yes". Use `<platform>/templates/docker-compose/` and `<platform>/templates/python-service/deploy/web-folders/` (created by `scaffold.sh --public`) as the source.
2. Work in the infra repo (D-31): ADD a new `sites.yaml` entry and three new templates `<id>-http`, `<id>-http-redirect`, `<id>-https`. Edit no other app's entry, template, volume or service.
3. Upstream: dynamic resolution with `resolver 127.0.0.11` and `set $upstream` so nginx starts even when the app is down (D-33).
4. TLS (D-35): certbot webroot, TLS 1.2 and 1.3 only. Site serves HTTP until the certificate exists, then redirects. First issuance uses the infra repo script, not hand edits.
5. Headers (D-34): HSTS, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY` (or CSP `frame-ancestors`), `Referrer-Policy`; `limit_req` on login; per-site `client_max_body_size`; `Upgrade`/`Connection` only when WebSocket is needed. Pass `X-Request-ID` (D-08).
6. Validate, then reload: `nginx -t` first; reload only when it passes. Never `nginx -t || true` (D-33).
7. Propose the infra change as a reviewable diff or pull request in the infra repo; do not push it unasked.
8. Add the domain and DNS step to the deployment guide.

## Decision points
- Several domains or www alias: add them to the same entry; do not create a second entry.
- Webhook bots (untested assumption, D-54): need a dedicated location with secret-token check; ask the user first.

## Rules that matter most
- D-31, D-33, D-34, D-35. Never print or copy certificates or private keys.
- A failed `nginx -t` means STOP; do not reload.

## Validation
```
docker compose exec nginx nginx -t          # in the infra repo environment
curl -sSI https://<domain>/health/live
<platform>/scripts/validate.sh <project>
```
State which of these ran. Do not run SSH commands unless the user asked.

## Hand-offs
Hand-offs: none (leaf skill).
