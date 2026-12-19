#!/usr/bin/env python3
"""Validate the structure and consistency of the platform repository.

Run through scripts/validate.sh. Requires PyYAML (frontmatter is parsed as real YAML).
Exit codes: 0 no failures, 1 failures found, 2 usage or environment error.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    print("validate: PyYAML is required (try: uv run --with pyyaml python ...)", file=sys.stderr)
    sys.exit(2)

ROOT = Path(__file__).resolve().parents[2]
failures: list[str] = []
warnings: list[str] = []
passes: list[str] = []

STANDARDS = ["architecture", "python", "testing", "database", "docker", "infrastructure", "cicd",
             "security", "internationalization", "telegram-bots", "documentation"]
SECTION_TITLES = ["Purpose", "Scope", "Mandatory requirements", "Recommended practices",
                  "Optional practices", "Anti-patterns", "Implementation examples",
                  "Validation requirements", "Source references"]
EXPECTED_SKILLS = ["project-discovery", "project-bootstrap", "python-development", "testing",
                   "postgres-integration", "docker-infrastructure", "nginx-integration", "cicd-setup",
                   "vps-deployment", "telegram-bot-development", "internationalization",
                   "technical-documentation", "standards-code-review"]
RULE_ID = re.compile(r"\b(ARCH|PY|TEST|DB|DOCKER|INFRA|CICD|SEC|I18N|TG|DOC)-([MRO])(\d{2})\b")
SECRET_PATTERNS = [
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bsk-[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b"),
    re.compile(r"\b\d{8,10}:[A-Za-z0-9_-]{35}\b"),
]
SECRET_NAME = re.compile(r"(?i)(secret|password|passwd|token|api[_-]?key|private[_-]?key)")
PLACEHOLDER_VALUE = re.compile(r"(?i)^(|<.*>|change[_-]?me.*|replace.*|\$\{.*\}|example.*|your[_-].*|todo.*|__.*__|true|false|\d+|.*example\.com.*)$")


def ok(msg: str) -> None:
    passes.append(msg)


def fail(msg: str) -> None:
    failures.append(msg)


def warn(msg: str) -> None:
    warnings.append(msg)


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def md_files(*dirs: str) -> list[Path]:
    out: list[Path] = []
    for d in dirs:
        p = ROOT / d
        if p.is_file():
            out.append(p)
        elif p.is_dir():
            out += sorted(p.rglob("*.md"))
    return out


def rel(p: Path) -> str:
    return str(p.relative_to(ROOT))


# --------------------------------------------------------------------------- skills
def check_skills() -> dict[str, set[str]]:
    sdir = ROOT / "skills"
    handoffs: dict[str, set[str]] = {}
    names = sorted(p.name for p in sdir.iterdir() if p.is_dir()) if sdir.is_dir() else []
    for exp in EXPECTED_SKILLS:
        if exp not in names:
            fail(f"skills: expected Skill missing: {exp}")
    for extra in set(names) - set(EXPECTED_SKILLS):
        warn(f"skills: unlisted Skill directory: {extra}")
    bodies: dict[str, str] = {}
    for n in names:
        sk = sdir / n / "SKILL.md"
        if not sk.is_file():
            fail(f"skills/{n}: SKILL.md missing")
            continue
        text = read(sk)
        m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
        if not m:
            fail(f"skills/{n}: no YAML frontmatter")
            continue
        try:
            fm = yaml.safe_load(m.group(1))
        except yaml.YAMLError as e:
            fail(f"skills/{n}: invalid YAML frontmatter: {e}")
            continue
        if not isinstance(fm, dict):
            fail(f"skills/{n}: frontmatter is not a mapping")
            continue
        body = m.group(2)
        bodies[n] = body
        name, desc = fm.get("name"), fm.get("description")
        if name != n:
            fail(f"skills/{n}: name '{name}' must equal directory name")
        if not isinstance(name, str) or not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name or "") or len(name) > 64:
            fail(f"skills/{n}: name violates naming rules (lowercase letters, digits, hyphens, max 64)")
        if isinstance(name, str) and re.search(r"anthropic|claude", name):
            fail(f"skills/{n}: name contains a reserved word")
        if not isinstance(desc, str) or not desc.strip():
            fail(f"skills/{n}: description missing")
        else:
            d = " ".join(desc.split())
            if len(d) > 1024:
                fail(f"skills/{n}: description is {len(d)} chars (max 1024)")
            if re.search(r"<[^>]+>", d):
                fail(f"skills/{n}: description contains XML-like tags")
            if not re.search(r"(?i)\buse (this )?(skill )?(when|for|to)\b|\bwhen\b", d):
                fail(f"skills/{n}: description does not say when to use the Skill")
            if len(d) < 80:
                warn(f"skills/{n}: description is short ({len(d)} chars); activation may be unreliable")
        unknown = set(fm) - {"name", "description", "allowed-tools", "license", "metadata"}
        if unknown:
            warn(f"skills/{n}: unusual frontmatter keys: {sorted(unknown)}")
        lines = body.count("\n")
        if lines > 500:
            fail(f"skills/{n}: body has {lines} lines (max 500)")
        elif lines > 160:
            warn(f"skills/{n}: body has {lines} lines; move detail to references/")
        # reference links
        for ref in set(re.findall(r"`?(references/[A-Za-z0-9_./-]+\.md)`?", text)):
            if not (sdir / n / ref).is_file():
                fail(f"skills/{n}: reference not found: {ref}")
        for p in set(re.findall(r"`<platform>/([^`\s<>{}*]*)`", text + "".join(read(f) for f in (sdir / n).rglob("*.md") if f.name != "SKILL.md"))):
            target = p.rstrip(".,;:)")
            if "…" in target or "..." in target:
                continue
            if target == "config/infrastructure.yaml":  # user-created, git-ignored on purpose (D-32)
                continue
            if not (ROOT / target).exists():
                fail(f"skills/{n}: <platform>/{target} does not exist")
        for f in (sdir / n).rglob("*.md"):
            if f.name != "SKILL.md" and f.parent.name == "references":
                if not read(f).strip():
                    fail(f"{rel(f)}: empty reference file")
        # hand-offs
        hm = re.search(r"(?im)^\**Hand-offs?:?\**\s*(.*(?:\n(?![#\n]).*)*)", body)
        if not hm:
            fail(f"skills/{n}: no 'Hand-offs:' line")
            handoffs[n] = set()
        else:
            handoffs[n] = {x for x in names if x != n and re.search(r"(?<![\w-])" + re.escape(x) + r"(?![\w-])", hm.group(1))}
    # acyclic and direction rules
    color: dict[str, int] = {}

    def dfs(u: str, stack: list[str]) -> None:
        color[u] = 1
        for v in handoffs.get(u, ()):
            if color.get(v) == 1:
                fail("skills: circular hand-off " + " -> ".join(stack + [u, v]))
            elif color.get(v) is None:
                dfs(v, stack + [u])
        color[u] = 2

    for n in handoffs:
        if color.get(n) is None:
            dfs(n, [])
    for n, hs in handoffs.items():
        if n != "project-bootstrap" and "project-bootstrap" in hs:
            fail(f"skills/{n}: only project-bootstrap may be an orchestrator; remove hand-off to project-bootstrap")
        if n != "standards-code-review" and "standards-code-review" in hs:
            fail(f"skills/{n}: hand-off to standards-code-review is not allowed")
    # duplication of long paragraphs between skills
    seen: dict[str, str] = {}
    for n, body in bodies.items():
        for para in re.split(r"\n\s*\n", body):
            norm = " ".join(para.split()).lower()
            if len(norm) > 250 and "platform root" not in norm:
                if norm in seen and seen[norm] != n:
                    warn(f"skills: duplicated paragraph in {seen[norm]} and {n}")
                seen.setdefault(norm, n)
    if not failures:
        ok(f"skills: {len(names)} Skills valid, hand-off graph acyclic")
    return handoffs


# ------------------------------------------------------------------------ standards
def decision_ids() -> set[str]:
    p = ROOT / "research" / "decisions-and-rationale.md"
    if not p.is_file():
        fail("research/decisions-and-rationale.md missing")
        return set()
    return set(re.findall(r"^\|\s*(D-\d{2})\s*\|", read(p), re.M))


def check_standards() -> set[str]:
    decisions = decision_ids()
    all_ids: set[str] = set()
    before = len(failures)
    for s in STANDARDS:
        p = ROOT / "standards" / f"{s}.md"
        if not p.is_file():
            fail(f"standards/{s}.md missing")
            continue
        text = read(p)
        heads = re.findall(r"^##\s+(?:\d+\.\s*)?(.*?)\s*$", text, re.M)
        want = list(SECTION_TITLES)
        got = [h for h in heads if any(h.lower().startswith(w.lower()) for w in want)]
        if [g.lower()[:12] for g in got[:9]] != [w.lower()[:12] for w in want]:
            fail(f"standards/{s}.md: sections 1-9 missing or out of order (found: {heads[:12]})")
            continue
        sections = re.split(r"^##\s+", text, flags=re.M)
        by_title: dict[str, str] = {}
        for sec in sections[1:]:
            title = sec.splitlines()[0]
            for w in SECTION_TITLES:
                if re.sub(r"^\d+\.\s*", "", title).lower().startswith(w.lower()):
                    by_title[w] = sec
        for w, level in (("Mandatory requirements", "M"), ("Recommended practices", "R"), ("Optional practices", "O")):
            ids = re.findall(r"(?m)^- `(ARCH|PY|TEST|DB|DOCKER|INFRA|CICD|SEC|I18N|TG|DOC)-([MRO])(\d{2})\b", by_title.get(w, ""))
            if not ids:
                fail(f"standards/{s}.md: no rule IDs in '{w}'")
            for pref, lv, num in ids:
                all_ids.add(f"{pref}-{lv}{num}")
                if lv != level:
                    fail(f"standards/{s}.md: rule {pref}-{lv}{num} is in the wrong section ('{w}')")
        for d in set(re.findall(r"\bD-\d{2}\b", text)):
            if decisions and d not in decisions:
                fail(f"standards/{s}.md: unknown decision {d}")
        if not re.search(r"(?i)repositor|\.md|pyproject|workflow", by_title.get("Source references", "")):
            warn(f"standards/{s}.md: 'Source references' has no repository reference")
    if (ROOT / "standards" / "README.md").is_file():
        if not re.search(r"(?i)security and safety", read(ROOT / "standards" / "README.md")):
            fail("standards/README.md: hierarchy not documented")
    else:
        fail("standards/README.md missing")
    cat = ROOT / "docs" / "standards-catalog.md"
    if cat.is_file():
        cat_ids = set(f"{a}-{b}{c}" for a, b, c in RULE_ID.findall(read(cat)))
        missing = sorted(all_ids - cat_ids)
        if missing:
            fail(f"docs/standards-catalog.md: rule IDs not indexed: {missing[:8]}{'...' if len(missing) > 8 else ''}")
    else:
        fail("docs/standards-catalog.md missing")
    if len(failures) == before:
        ok(f"standards: {len(STANDARDS)} standards, {len(all_ids)} rule IDs, classified and indexed")
    return all_ids


def check_rule_citations(rule_ids: set[str]) -> None:
    before = len(failures)
    for p in md_files("skills", "docs", "README.md", "CLAUDE.md"):
        for pref, lv, num in RULE_ID.findall(read(p)):
            rid = f"{pref}-{lv}{num}"
            if rule_ids and rid not in rule_ids:
                fail(f"{rel(p)}: cites unknown rule {rid}")
    if len(failures) == before:
        ok("rule citations in skills and docs resolve to existing rules")


# ------------------------------------------------------------------------ templates
REQUIRED = {
    "python-service": ["pyproject.toml", "Dockerfile", ".dockerignore", "docker-compose.yml", ".env.example",
                       ".gitignore", ".pre-commit-config.yaml", "CLAUDE.md", "README.md", "scripts/check.sh",
                       "app/main.py", "app/config.py", "app/logging.py", "tests/conftest.py"],
    "telegram-bot": ["pyproject.toml", "Dockerfile", ".dockerignore", "docker-compose.yml", ".env.example",
                     ".gitignore", ".pre-commit-config.yaml", "CLAUDE.md", "README.md", "scripts/check.sh",
                     "app/main.py", "app/config.py", "app/i18n.py", "app/errors.py"],
    "docker-compose": ["README.md"],
    "github-actions": ["ci-cd.yml", "deploy-web.sh", "dependabot.yml", "README.md"],
    "docs": ["user-guide.md", "deployment-administration-guide.md", "contribution-guide.md", "glossary.md",
             "decision-log.md", "README.md"],
}


def check_templates() -> None:
    before = len(failures)
    tdir = ROOT / "templates"
    for t, files in REQUIRED.items():
        if not (tdir / t).is_dir():
            fail(f"templates/{t} missing")
            continue
        for f in files:
            if not (tdir / t / f).is_file():
                fail(f"templates/{t}/{f} missing")
    for f in sorted(tdir.rglob("*")) if tdir.is_dir() else []:
        if not f.is_file() or f.name == ".DS_Store":
            continue
        if f.name.startswith(".env") and f.name != ".env.example":
            fail(f"{rel(f)}: environment file must not be in templates")
        try:
            text = read(f)
        except UnicodeDecodeError:
            continue
        for pat in SECRET_PATTERNS:
            if pat.search(text):
                fail(f"{rel(f)}: secret-like string")
        if f.name == ".env.example":
            for line in text.splitlines():
                m = re.match(r"^([A-Z0-9_]+)=(.*)$", re.sub(r"\s+#.*$", "", line.strip()))
                if m and SECRET_NAME.search(m.group(1)) and not PLACEHOLDER_VALUE.match(m.group(2).strip().strip("'\"")):
                    fail(f"{rel(f)}: {m.group(1)} has a non-placeholder value")
        if f.name in ("docker-compose.yml", "docker-compose.override.yml") or f.name.endswith((".compose.yaml", ".snippet.yaml")):
            if re.search(r"(?m)^version:", text):
                fail(f"{rel(f)}: obsolete 'version:' key")
            if re.search(r"change-me|changeme", text, re.I) and "${" in text:
                fail(f"{rel(f)}: insecure default secret in compose")
            if "docker.sock" in text:
                fail(f"{rel(f)}: docker.sock mount")
        if f.name == "Dockerfile":
            if not re.search(r"(?m)^USER\s+\S+", text):
                fail(f"{rel(f)}: no USER (non-root) instruction")
            if "HEALTHCHECK" not in text:
                fail(f"{rel(f)}: no HEALTHCHECK")
            if re.search(r"--reload|alembic upgrade", text):
                fail(f"{rel(f)}: --reload or migration in image command")
        if f.suffix in (".yml", ".yaml") and "{{" not in text:
            try:
                list(yaml.safe_load_all(re.sub(r"(?m)^(.*?)\s*# \[(db|public)\]\s*$", r"\1", text)))
            except yaml.YAMLError as e:
                if "__" not in text and "${" not in text:
                    fail(f"{rel(f)}: YAML parse error: {str(e).splitlines()[0]}")
    if len(failures) == before:
        ok("templates: required files present, no secrets, compose and Dockerfile rules hold")


# --------------------------------------------------------------------------- scripts
def check_scripts() -> None:
    before = len(failures)
    sdir = ROOT / "scripts"
    required = ["lint.sh", "test.sh", "validate.sh", "validate-docs.sh", "install-skills.sh", "scaffold.sh"]
    for r in required:
        if not (sdir / r).is_file():
            fail(f"scripts/{r} missing")
    for f in sorted(sdir.glob("*.sh")):
        if not os.access(f, os.X_OK):
            fail(f"{rel(f)}: not executable")
        first = read(f).splitlines()[0] if read(f) else ""
        if not first.startswith("#!"):
            fail(f"{rel(f)}: no shebang")
        r = subprocess.run(["bash", "-n", str(f)], capture_output=True, text=True)
        if r.returncode != 0:
            fail(f"{rel(f)}: bash -n failed: {r.stderr.strip()[:120]}")
        if not re.search(r"set -[a-z]*e[a-z]*u|set -euo pipefail|set -uo pipefail", read(f)):
            warn(f"{rel(f)}: no 'set -euo pipefail'")
    for f in sorted((ROOT / "templates").rglob("*.sh")):
        r = subprocess.run(["bash", "-n", str(f)], capture_output=True, text=True)
        if r.returncode != 0:
            fail(f"{rel(f)}: bash -n failed: {r.stderr.strip()[:120]}")
    for f in sorted(sdir.rglob("*.py")):
        r = subprocess.run([sys.executable, "-m", "py_compile", str(f)], capture_output=True, text=True)
        if r.returncode != 0:
            fail(f"{rel(f)}: py_compile failed")
    if len(failures) == before:
        ok("scripts: executable, valid shell syntax, Python compiles")


# ----------------------------------------------------------------------------- docs
def check_docs_and_links() -> None:
    before = len(failures)
    for r in ["README.md", "CLAUDE.md", "docs/architecture.md", "docs/skill-catalog.md", "docs/standards-catalog.md",
              "docs/decision-log.md", "docs/usage-guide.md", "research/repository-inventory.md",
              "research/cross-repository-analysis.md", "research/decisions-and-rationale.md"]:
        if not (ROOT / r).is_file():
            fail(f"{r} missing")
    anchors_cache: dict[Path, set[str]] = {}

    def anchors(p: Path) -> set[str]:
        if p not in anchors_cache:
            anchors_cache[p] = {re.sub(r"\s", "-", re.sub(r"[^\w\s-]", "", h.lower().strip()))
                                for h in re.findall(r"^#{1,6}\s+(.*?)\s*#*$", read(p), re.M)}
        return anchors_cache[p]

    for p in md_files("README.md", "CLAUDE.md", "docs", "standards", "research", "skills", "config"):
        if "evidence" in p.parts:
            continue
        text = re.sub(r"```.*?```", "", read(p), flags=re.S)
        text = re.sub(r"`[^`\n]*`", "", text)
        for m in re.finditer(r"(?<!\!)\[[^\]]*\]\(([^)\s]+)\)", text):
            t = m.group(1)
            if re.match(r"^(https?:|mailto:)", t) or "<" in t or "__" in t:
                continue
            fpart, _, anc = t.partition("#")
            dest = p if not fpart else (p.parent / fpart)
            if not dest.exists():
                fail(f"{rel(p)}: broken link {t}")
            elif anc and dest.suffix == ".md" and anc not in anchors(dest.resolve()):
                fail(f"{rel(p)}: broken anchor {t}")
    # secrets in the whole repo (excluding evidence which only holds names) and tracked junk
    for f in ROOT.rglob("*"):
        if not f.is_file() or ".git" in f.parts or f.name == ".DS_Store" or f.suffix in (".png", ".jpg", ".pyc"):
            continue
        if "validate_" in f.name or "evidence" in f.parts or f.name == "writing-block-spec.md":
            continue
        try:
            text = read(f)
        except (UnicodeDecodeError, OSError):
            continue
        for pat in SECRET_PATTERNS:
            if pat.search(text):
                fail(f"{rel(f)}: secret-like string")
    if len(failures) == before:
        ok("docs: required documents exist, links and anchors resolve, no secret-like strings")


def main() -> int:
    check_skills()
    ids = check_standards()
    check_rule_citations(ids)
    check_templates()
    check_scripts()
    check_docs_and_links()
    for p in passes:
        print(f"  PASS  {p}")
    for w in warnings:
        print(f"  WARN  {w}")
    for f in failures:
        print(f"  FAIL  {f}")
    print(f"validate: {len(passes)} group(s) passed, {len(warnings)} warning(s), {len(failures)} failure(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
