# Nginx snippets

Illustrative fragments. The authoritative templates are in the infra repo and `<platform>/templates/`. Replace `<id>`, `<domain>`, `<service>`, `<port>`.

## sites.yaml entry (new entry only; keys follow the infra repo schema)
```yaml
- id: <id>
  domains: [<domain>]
  upstream: <service>:<port>
  # db block only when the app uses PostgreSQL (see database standard)
```

## HTTPS location with dynamic upstream
```nginx
resolver 127.0.0.11 valid=10s;
set $upstream http://<service>:<port>;
location / {
    proxy_pass $upstream;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
    proxy_set_header X-Request-ID $request_id;
}
```

## Headers and limits (D-34)
```nginx
add_header Strict-Transport-Security "max-age=31536000" always;
add_header X-Content-Type-Options "nosniff" always;
add_header X-Frame-Options "DENY" always;
add_header Referrer-Policy "strict-origin-when-cross-origin" always;
client_max_body_size 10m;          # per site, not the global value
limit_req_zone $binary_remote_addr zone=<id>_login:10m rate=5r/m;   # http block
location = /api/login { limit_req zone=<id>_login burst=5; proxy_pass $upstream; }
```

## WebSocket (only when needed)
```nginx
proxy_http_version 1.1;
proxy_set_header Upgrade $http_upgrade;
proxy_set_header Connection "upgrade";
```

## Reload rule
`nginx -t` must pass before `nginx -s reload`. Never hide its exit code.
