# Mission: Build a Personal Engineering Platform from Existing Repositories

You are acting as a Principal Software Architect, Staff Engineer, DevOps Engineer, QA Architect, and Technical Documentation Specialist.

Your mission is to research my existing software repositories, reverse-engineer the engineering practices shared between them, and build a reusable Personal Engineering Platform consisting of engineering standards, Claude Code Skills, project templates, automation scripts, and documentation.

The ultimate goal is to enable Claude Code to create new applications and Telegram bots that follow my established engineering practices automatically, without having to rediscover architectural and infrastructure decisions for every new project.

This is an implementation task, not a proposal-writing exercise.

Work autonomously and complete the implementation in one iteration. Do not stop after producing a plan.

---

# 1. Input locations

Existing repositories (read-only):

`<SOURCE_REPOSITORIES_DIRECTORY>`

Target directory:

`<OUTPUT_DIRECTORY>/personal-engineering-platform`

The source directory contains multiple cloned Git repositories.

You must inspect all relevant repositories recursively.

Do not modify, delete, rename, or reconfigure anything in the source repositories.

All generated files must be placed in the target directory.

If the target directory already contains files, inspect them before making changes. Never overwrite unrelated existing content.

---

# 2. Primary objectives

Build a reusable engineering platform that defines:

1. Software architecture conventions.
2. Python development standards.
3. Code quality and testing requirements.
4. Database integration conventions.
5. Docker and infrastructure conventions.
6. Shared VPS deployment conventions.
7. Nginx integration conventions.
8. CI/CD conventions.
9. Security and secrets management.
10. Internationalization (i18n).
11. Telegram bot development conventions.
12. Technical documentation standards based on ASD-STE100.

These standards must be reusable across different applications, including:

- Python applications.
- FastAPI services.
- Telegram bots.
- Applications with or without PostgreSQL.
- Applications with or without public internet access.
- Single-service and multi-service applications.

Do not assume that every project requires every infrastructure component.

---

# 3. Phase 1 — Repository discovery and analysis

First, discover and inventory all repositories in the source directory.

For each repository, inspect:

- README and existing documentation.
- CLAUDE.md and other AI instructions.
- Python dependency management files.
- pyproject.toml.
- Ruff configuration.
- pytest configuration.
- Source code structure.
- Dockerfiles.
- Docker Compose files.
- Nginx configuration.
- GitHub Actions workflows.
- Deployment scripts.
- Environment variable examples.
- Database configuration.
- SQLAlchemy models.
- Alembic migrations.
- Logging and monitoring configuration.
- Security-related configuration.
- i18n implementation.
- Telegram bot implementation, if present.
- Existing documentation and documentation generation processes.

Inspect actual implementation files, not just README descriptions.

Use Git history when useful to understand established conventions and distinguish intentional architecture from temporary implementation decisions.

Do not execute deployment scripts, destructive commands, migrations, or application startup commands against existing environments.

Do not read or reproduce actual secrets, tokens, private keys, passwords, or sensitive personal information.

You may inspect variable names and configuration structure, but never copy secret values into the generated platform.

## 3.1 Cross-repository comparison

Create a comparison matrix.

For each discovered practice, classify it as:

- COMMON: consistently used across multiple repositories.
- RECOMMENDED: a useful practice found in one or more repositories that should become a standard.
- PROJECT-SPECIFIC: relevant only to a particular application.
- CONFLICTING: different implementations exist and require a decision.
- ANTI-PATTERN: an implementation that should not be repeated.

Do not blindly standardize every existing implementation.

Evaluate practices based on:

- Maintainability.
- Security.
- Reliability.
- Simplicity.
- Operational cost.
- Ease of automation.
- Suitability for small personal projects.

When repositories disagree, propose a single default and document legitimate alternatives.

If evidence is insufficient, explicitly identify the assumption instead of presenting it as an established fact.

## 3.2 Evidence traceability

For every important standard, record its origin:

- Source repository.
- File path.
- Relevant configuration or implementation.
- Reason for adopting or changing the practice.

Create:

`research/repository-inventory.md`

`research/cross-repository-analysis.md`

`research/decisions-and-rationale.md`

These files must contain enough information to understand how the engineering standards were derived.

---

# 4. Phase 2 — Engineering standards

Create a centralized collection of standards.

At minimum:

`standards/architecture.md`

`standards/python.md`

`standards/testing.md`

`standards/database.md`

`standards/docker.md`

`standards/infrastructure.md`

`standards/cicd.md`

`standards/security.md`

`standards/internationalization.md`

`standards/telegram-bots.md`

`standards/documentation.md`

Each standard must contain:

1. Purpose.
2. Scope.
3. Mandatory requirements.
4. Recommended practices.
5. Optional practices.
6. Anti-patterns.
7. Implementation examples.
8. Validation requirements.
9. References to relevant source repositories where applicable.

Clearly distinguish mandatory requirements from recommendations.

Avoid duplicating detailed implementation instructions between standards. Use cross-references.

---

# 5. Phase 3 — Claude Code Skills

Create reusable Claude Code Skills.

Use the official Claude Code Skill format.

Each Skill must have:

- Its own directory.
- A valid SKILL.md.
- YAML frontmatter.
- A meaningful name.
- A precise description explaining both its capabilities and when it should be activated.

Follow progressive disclosure.

Keep SKILL.md focused on actionable instructions. Put detailed reference material in separate files under references/.

Do not create unnecessarily large Skills or duplicate the entire engineering standards inside each Skill.

## 5.1 Required Skills

Create the following Skills, adjusting the final list if research demonstrates a better decomposition.

### project-discovery

When starting work on an existing or new project:

- Discover the project structure.
- Identify its technology stack.
- Read existing instructions.
- Identify applicable engineering standards.
- Identify infrastructure dependencies.
- Identify missing or inconsistent configuration.
- Establish project-specific constraints.

### project-bootstrap

When creating a new application:

- Gather essential requirements.
- Determine the appropriate architecture.
- Select only necessary infrastructure components.
- Initialize the repository.
- Configure dependencies.
- Configure code quality and testing.
- Prepare Docker configuration.
- Prepare CI/CD.
- Prepare project documentation.
- Create project-specific CLAUDE.md.
- Validate the resulting project.

It must support both general Python applications and Telegram bots.

Do not introduce unnecessary microservices or infrastructure.

### python-development

Enforce the established Python conventions:

- Python version.
- Dependency management.
- Project structure.
- Type hints.
- Ruff.
- Formatting.
- Logging.
- Error handling.
- Configuration management.
- Async programming where appropriate.

### testing

Define and implement:

- pytest conventions.
- Unit tests.
- Integration tests.
- Critical business logic coverage.
- Database testing.
- Mocking external services.
- Fixtures.
- Test isolation.
- CI validation.

Do not introduce arbitrary coverage percentages without evidence or a documented rationale.

Focus on testing vital business logic and important integration boundaries.

### postgres-integration

Define:

- PostgreSQL integration.
- Database naming.
- Separate database/user per application.
- SQLAlchemy conventions where applicable.
- Alembic migrations.
- Connection management.
- Transactions.
- Health checks.
- Backup and restore considerations.
- Integration testing.

PostgreSQL must remain optional.

### docker-infrastructure

Define conventions for:

- Dockerfiles.
- Docker Compose.
- Networks.
- Volumes.
- Health checks.
- Environment variables.
- Container lifecycle.
- Resource isolation.
- Persistent storage.
- Service dependencies.

Applications must be independently deployable.

### nginx-integration

Define conventions for integrating applications with a shared Nginx instance:

- Reverse proxy configuration.
- Application-specific configuration files.
- Domain and subdomain routing.
- SSL/TLS.
- Certificate management.
- HTTP headers.
- WebSocket support where required.
- Configuration validation.
- Safe reloads.

Never overwrite or disrupt configurations belonging to other applications.

Nginx must be optional.

### cicd-setup

Define reusable CI/CD conventions using GitHub Actions where supported by repository evidence.

Include:

- Linting.
- Formatting checks.
- Unit tests.
- Integration tests where appropriate.
- Docker builds.
- Image management.
- Deployment.
- Environment separation.
- Failure handling.

Tests must pass before deployment.

### vps-deployment

Define deployment conventions for the shared VPS.

Centralize shared infrastructure parameters such as:

- VPS address.
- SSH username.
- SSH credentials.
- Deployment paths.
- Shared infrastructure configuration.

Use GitHub Secrets or GitHub Environments as appropriate.

Never hardcode credentials.

Never expose private keys in logs.

Never delete persistent volumes during normal deployments.

Never restart unrelated applications.

Include health verification and rollback considerations.

### telegram-bot-development

Analyze existing Telegram bot implementations and establish reusable conventions for:

- Bot framework selection.
- Command handlers.
- Callback handling.
- User state.
- Configuration.
- Database integration.
- Error handling.
- Logging.
- Telegram API interactions.
- Webhooks versus polling.
- Testing.
- Deployment.

Do not invent a framework preference if the existing repositories provide insufficient evidence. Document the selected default and alternatives.

### internationalization

Define conventions for optional i18n support:

- Translation file organization.
- Translation keys.
- Default language.
- Language detection.
- Fallback behavior.
- Pluralization.
- Date, time, number and currency formatting.
- Translation validation.
- User language preferences.

Do not hardcode user-facing strings when i18n is enabled.

### technical-documentation

This Skill is responsible for producing and maintaining exactly three logically separated documentation deliverables for each applicable application:

1. User Guide.
2. Deployment and Administration Guide.
3. Contribution Guide.

Follow the documentation requirements in Section 6.

### code-review

Review code against the engineering standards.

Check:

- Architecture.
- Code quality.
- Security.
- Error handling.
- Tests.
- Database changes.
- Deployment impact.
- Documentation completeness.
- Compatibility with existing projects.

Report findings by severity and provide actionable remediation.

---

# 6. Phase 4 — Technical documentation standard

Use ASD-STE100 Simplified Technical English, Issue 9 (January 15, 2025), as the language standard for all three documentation deliverables.

Official source:

https://www.asd-ste100.org/

If an official copy of Issue 9 is available locally, use it as the authoritative reference.

If it is not available, do not claim complete ASD-STE100 compliance. Record the limitation and use only verifiable STE principles until the official specification is available.

Do not reproduce copyrighted specification content unnecessarily.

## 6.1 General writing requirements

- Use clear and simple English.
- Prefer short sentences.
- Express one main idea per sentence.
- Prefer active voice.
- Use consistent terminology.
- Avoid ambiguous instructions.
- Avoid unnecessary adjectives and adverbs.
- Use consistent names for UI elements, commands, services and components.
- Explain technical terms when the target audience requires it.
- Use numbered procedures for sequential tasks.
- State prerequisites before procedures.
- Describe expected results.
- Include warnings where an operation can cause data loss or service interruption.

Create a terminology glossary and use it across all documentation.

## 6.2 User Guide

Audience: application users.

Include only information needed to use the application.

Possible sections:

- Overview.
- Main features.
- Getting started.
- Installation or account setup where applicable.
- User workflows.
- Commands and interface elements.
- Settings.
- Common errors.
- FAQ.

For Telegram bots, document available commands and interaction flows.

Do not include internal architecture, database schemas, SSH procedures, deployment instructions or developer workflows.

## 6.3 Deployment and Administration Guide

Audience: system administrators and operators.

Include:

- Architecture overview.
- System requirements.
- Dependencies.
- Installation.
- Environment configuration.
- Secrets management.
- Database setup.
- Docker deployment.
- Nginx integration.
- SSL configuration.
- CI/CD.
- Updates.
- Health checks.
- Logs.
- Monitoring.
- Backup and restore.
- Recovery procedures.
- Rollback.
- Troubleshooting.

Do not include end-user tutorials or detailed coding conventions.

Never include actual secrets or credentials.

## 6.4 Contribution Guide

Audience: developers contributing to the project.

Include:

- Development environment setup.
- Repository structure.
- Architecture and module boundaries.
- Coding conventions.
- Dependency management.
- Git workflow.
- Branch conventions.
- Commit conventions.
- Pull request requirements.
- Testing requirements.
- Ruff and linting.
- Database migration development.
- Adding features.
- Adding integrations.
- Updating documentation.
- Code review requirements.

Do not duplicate production deployment procedures or user-facing tutorials.

## 6.5 Documentation separation

Create a documentation ownership matrix that identifies which document owns each topic.

When a topic belongs to another document, provide a link instead of duplicating its explanation.

All three documents must use consistent terminology and must not contradict each other.

Recommended default output:

`docs/user-guide.md`

`docs/deployment-administration-guide.md`

`docs/contribution-guide.md`

The exact paths can be adapted to project conventions.

## 6.6 Documentation validation

Create a documentation checklist or validation script.

Validate:

- Required documents exist.
- Required sections exist.
- Internal links are valid.
- No actual secrets are present.
- Terminology is consistent.
- The three documents have distinct responsibilities.
- Writing follows available ASD-STE100 rules.

Do not claim automated full STE compliance unless a suitable validator and authoritative linguistic resources are actually available.

---

# 7. Phase 5 — Templates

Create reusable templates based on the patterns discovered in the repositories.

At minimum:

`templates/python-service/`

`templates/telegram-bot/`

`templates/docker-compose/`

`templates/github-actions/`

Templates should be functional starting points, not merely empty directory structures.

Include relevant:

- Configuration.
- Dependency files.
- Dockerfiles.
- Docker Compose examples.
- Ruff configuration.
- pytest configuration.
- Example tests.
- Environment variable examples.
- CLAUDE.md.
- Documentation skeletons.

Use placeholders for project-specific values.

Do not include secrets.

Avoid introducing unnecessary dependencies.

Do not blindly copy entire existing applications into templates.

---

# 8. Phase 6 — Automation scripts

Create practical scripts where they provide measurable value.

Suggested scripts:

`scripts/lint.sh`

`scripts/test.sh`

`scripts/validate.sh`

`scripts/validate-docs.sh`

`scripts/install-skills.sh`

The installation script should make the Skills available globally to Claude Code.

Prefer symlinks from the platform's canonical Skill directories to the user's Claude Code Skills directory where supported.

Do not overwrite existing Skills.

Detect conflicts and report them.

Support safe reinstallation.

Scripts must:

- Be executable where appropriate.
- Have clear error handling.
- Return meaningful exit codes.
- Avoid destructive operations.
- Document prerequisites.

Do not create scripts merely to wrap a single command without adding value.

---

# 9. Phase 7 — Claude Code integration

Create a root CLAUDE.md for the platform itself.

It should explain:

- Purpose of the platform.
- How to navigate the standards.
- Available Skills.
- How to install and update Skills.
- How to extend the platform.
- How to validate changes.

Keep this file concise.

Do not place the full engineering standards inside CLAUDE.md.

Ensure that Skills can be installed into:

`~/.claude/skills/`

For local project use, ensure the same Skills can also be used from:

`.claude/skills/`

Use the official Claude Code Skill format and verify frontmatter requirements.

Ensure that Skill descriptions are sufficiently specific for automatic activation.

Do not make every Skill globally mandatory. Skills should activate when relevant to the task.

The project-bootstrap Skill should orchestrate the other relevant Skills rather than duplicating their instructions.

---

# 10. Phase 8 — Platform architecture and governance

Create:

`README.md`

`docs/architecture.md`

`docs/skill-catalog.md`

`docs/standards-catalog.md`

`docs/decision-log.md`

`docs/usage-guide.md`

Document:

- Platform architecture.
- Skill responsibilities.
- Relationships between Skills.
- Standards hierarchy.
- Installation.
- Updating.
- Extension.
- Validation.

Define a clear hierarchy:

1. Security and safety requirements.
2. Mandatory engineering standards.
3. Project-specific requirements.
4. Recommended practices.
5. Optional implementation choices.

Project-specific requirements may override general implementation preferences, but must not silently override mandatory security requirements.

Avoid circular dependencies between Skills.

Avoid duplicate rules with potentially conflicting versions.

---

# 11. Phase 9 — Validation and quality assurance

Before finishing, perform a complete validation of the generated platform.

## Skills

- Every Skill has a valid SKILL.md.
- YAML frontmatter is valid.
- Names follow the official naming rules.
- Descriptions explain when to use the Skill.
- References point to existing files.
- No circular dependencies.
- No unnecessary duplication.
- Skills are discoverable by Claude Code.

## Standards

- Every important rule is classified as mandatory, recommended or optional.
- Rules are consistent.
- Conflicting decisions are documented.
- Evidence traceability is available.

## Templates

- Required files exist.
- Configuration is internally consistent.
- No secrets are included.
- Templates do not contain unnecessary infrastructure.

## Scripts

- Shell syntax is valid.
- Scripts have correct permissions.
- Validation scripts work.
- Installation scripts do not overwrite existing user data.

## Documentation

- All three document templates exist.
- Their scopes do not overlap unnecessarily.
- Documentation requirements are explicit.
- ASD-STE100 limitations are documented accurately.

## Self-review

Simulate three scenarios using the generated platform:

### Scenario A: New Python web application

A user requests a new Python application with FastAPI, PostgreSQL, Docker Compose and public HTTPS access through the shared Nginx.

Determine which Skills should activate and whether the platform contains enough instructions to implement it.

### Scenario B: New Telegram bot

A user requests a Telegram bot with polling, PostgreSQL and a shared VPS deployment.

Determine which Skills should activate and whether the platform provides a complete implementation workflow.

### Scenario C: Existing application without a database

A user requests a small Python application that does not require PostgreSQL or public internet access.

Verify that the platform does not introduce unnecessary infrastructure.

For each scenario, document:

- Expected Skills.
- Expected standards.
- Required configuration.
- Validation steps.
- Potential gaps.

Fix any problems found during validation.

Do not modify the source repositories during these simulations.

---

# 12. Execution rules

Follow these rules throughout the task:

1. Work autonomously.
2. Do not stop after producing a plan.
3. Do not ask for confirmation for routine implementation decisions.
4. Ask a question only when an essential decision cannot be inferred safely.
5. Prefer evidence from existing repositories over arbitrary preferences.
6. Never invent implementation details or claim that something was tested if it was not.
7. Do not copy secrets or private information.
8. Do not modify source repositories.
9. Do not introduce unnecessary dependencies.
10. Do not create excessive numbers of Skills.
11. Avoid duplicating instructions across Skills and standards.
12. Use clear, maintainable Markdown.
13. Prefer executable validation over subjective claims.
14. Preserve all pre-existing files in the target directory.
15. If an operation cannot be completed, document the reason and provide a safe alternative.

If a task is too large for one uninterrupted context window, prioritize completing the platform rather than producing an incomplete collection of files. Maintain a progress checklist and continue from it.

---

# 13. Definition of Done

The mission is complete only when:

- All source repositories have been inventoried.
- Cross-repository analysis has been completed.
- Common engineering standards have been extracted.
- Conflicting practices have been resolved or documented.
- Reusable Claude Code Skills have been created.
- Skills are organized and discoverable.
- Project templates have been created.
- Validation scripts have been implemented.
- Global Skill installation is supported.
- ASD-STE100-based documentation standards have been defined.
- Three separate documentation templates have been created.
- All three simulation scenarios have been evaluated.
- Internal references and links have been checked.
- The platform's own documentation is complete.

---

# 14. Final report

At the end, provide a concise but informative report containing:

1. Number of repositories inspected.
2. Technologies and architectural patterns discovered.
3. Major common standards extracted.
4. Conflicting practices and how they were resolved.
5. List of created Skills and their responsibilities.
6. List of created templates.
7. List of automation scripts.
8. Documentation architecture.
9. ASD-STE100 compliance status and limitations.
10. Validation commands executed and their results.
11. Remaining gaps or assumptions.
12. Exact instructions for installing and using the platform.

Do not report successful validation unless the corresponding checks were actually executed.

The final result should be a practical, maintainable and reusable Personal Engineering Platform that can serve as the engineering foundation for all my future software projects.