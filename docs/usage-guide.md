# Usage guide

Prerequisites: bash, python3 with PyYAML, perl, git. For generated projects: uv and Docker.

## 1. Check the platform

```bash
scripts/validate.sh
scripts/lint.sh
scripts/test.sh          # add --full to run uv lock, uv sync and check.sh in every scaffold
```

`lint.sh` prints `SKIPPED` for a missing tool such as shellcheck. A skip is not a pass.

## 2. Install the Skills

```bash
scripts/install-skills.sh --dry-run              # show what would happen
scripts/install-skills.sh                        # symlinks in ~/.claude/skills/
scripts/install-skills.sh --project /path/to/app # symlinks in /path/to/app/.claude/skills/
scripts/install-skills.sh --project /path/to/app --copy   # copies, if the project commits its Skills
scripts/install-skills.sh --uninstall            # removes only entries the platform installed
```

- The script never overwrites. A name that already exists is a `CONFLICT`. Exit code 1.
- Run the script again at any time. Correct links print `ok`.
- A dangling link left by a moved platform checkout needs `--relink`.
- `CLAUDE_HOME` changes the global location. `--target DIR` sets any skills directory.
- A copy install in a project does not have the `<platform>/` paths. Prefer symlinks for Skills that read standards.

Restart Claude Code after you install.

## 3. Start a new project

Ask Claude Code, for example: "Start a new FastAPI service called `notes-api` with PostgreSQL, public HTTPS on `notes.example.com`." The `project-bootstrap` Skill asks only what it cannot decide, runs `scaffold.sh`, then hands off to the topic Skills.

By hand:

```bash
scripts/scaffold.sh python-service ~/code/notes-api --name notes-api --db --public --domain notes.example.com
scripts/scaffold.sh telegram-bot   ~/code/helper-bot --name helper-bot --db
cd ~/code/notes-api && uv lock && uv sync && ./scripts/check.sh
```

Flags: `--description`, `--python`, `--prefix`. The script refuses a non-empty target (exit 3).

## 4. Work on an existing project

1. Ask for `project-discovery`. It is read-only.
2. Ask for the topic Skill you need, for example `docker-infrastructure`.
3. Ask for `standards-code-review` before you merge.

## 5. Documents

Each app has three documents: user guide, deployment and administration guide, contribution guide. Ask for `technical-documentation`, then check:

```bash
scripts/validate-docs.sh --docs-dir path/to/app/docs
```

The checker tests a subset of rules. It does not prove ASD-STE100 compliance.

## 6. Deployment

Copy `config/infrastructure.example.yaml` to `config/infrastructure.yaml` and fill in your values. The file is git-ignored. Never put private keys in it. Deployment is done by the generated GitHub Actions workflow, with the secret names in `standards/cicd.md`. The `vps-deployment` Skill prepares the changes. It does not connect to the server.

## 7. Change a standard

1. Change or add the decision in `research/decisions-and-rationale.md`.
2. Change the rule in `standards/`. Cite the decision.
3. Add the rule to `docs/standards-catalog.md`.
4. Run `scripts/validate.sh`.
