# Multi-image and multi-service apps

The platform template builds ONE image and deploys ONE service plus an optional `-migrate` job. An app can have more: a static frontend, a sidecar server, one-shot jobs. The rules do not change (D-37, D-38, D-39). Only the build matrix and the deploy service list grow.

## Decide first

1. List the compose services of the repository and the image each one uses (`docker compose config --services`, `grep image: docker-compose.yml`).
2. Count distinct Dockerfiles. Services that share an image (app, migrate, sidecar from the same image) need ONE build entry.
3. Keep ONE tag variable `<APP>_IMAGE_TAG` for the whole app. All images of one commit get `sha-<full sha>`. `deploy-web.sh` takes one tag variable, so this is also what the script supports.

## Build job: one matrix entry per image

```yaml
build:
  needs: [quality, test]
  permissions: {contents: read, packages: write}
  strategy:
    matrix:
      include:
        - {name: myapp, dockerfile: Dockerfile}
        - {name: myapp-frontend, dockerfile: docker/frontend/Dockerfile}
  steps:
    - uses: actions/checkout@v4
    - uses: docker/setup-buildx-action@v3
    - name: Log in to GHCR
      if: github.event_name == 'push' && github.ref == 'refs/heads/main'
      uses: docker/login-action@v3
      with: {registry: ghcr.io, username: "${{ github.actor }}", password: "${{ secrets.GITHUB_TOKEN }}"}
    - run: echo "IMAGE=ghcr.io/${GITHUB_REPOSITORY_OWNER,,}/${{ matrix.name }}" >> "$GITHUB_ENV"
    - uses: docker/build-push-action@v6
      with:
        context: .
        file: ${{ matrix.dockerfile }}
        push: ${{ github.event_name == 'push' && github.ref == 'refs/heads/main' }}
        tags: ${{ env.IMAGE }}:sha-${{ github.sha }}
        cache-from: type=gha,scope=${{ matrix.name }}
        cache-to: type=gha,mode=max,scope=${{ matrix.name }}
```

Give each matrix entry its own cache `scope`, or the images overwrite each other's cache.

## Deploy job: all services, in start order

Pass every service of the app to `deploy-web.sh`, in this order: one-shot jobs (migrate), backends and sidecars, then the service the proxy points at. The script uses `up -d --no-deps` per service, so order is the only dependency control.

```
bash -s -- "$VPS_WEB_FOLDERS_DIR" MYAPP_IMAGE_TAG "$GITHUB_SHA" "$IMAGE" \
  myapp-migrate myapp-sidecar myapp myapp-frontend < .github/scripts/deploy-web.sh
```

The `$IMAGE` argument is for log lines only. Pass the main image.

## Test job in a project with required settings

When settings have required values with no default (for example an API key), `alembic` and the app fail to start in CI. Set throwaway placeholder values in the job `env:`. They are not secrets, and the tests must not call the real service. Never copy the production secret into CI for this.

## Checks

- `yq '.jobs.build.strategy.matrix.include[].name' .github/workflows/ci-cd.yml` lists every image.
- Every service name in the deploy command exists in `deploy/web-folders/compose.snippet.yaml`.
- A pull-request run pushes nothing.
