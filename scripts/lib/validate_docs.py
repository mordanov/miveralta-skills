#!/usr/bin/env python3
"""Validate the three project documents (user guide, admin guide, contribution guide).

Checks (all mechanical):
  1. The three required documents and the glossary exist.
  2. Required H2 sections exist in each document.
  3. Relative links and in-file anchors resolve.
  4. No secret-like strings.
  5. Glossary "Avoid" terms are not used.
  6. Each document stays inside its topic (forbidden keyword lists) and no long paragraph is duplicated.
  7. A STE-style SUBSET: sentence length (procedure <= 20 words, other <= 25), contractions,
     banned words. Passive voice and TODO markers are reported as warnings.

This is NOT a full ASD-STE100 check. The official Issue 9 specification and dictionary were not
available when this validator was written. Do not report a pass as "STE compliant".

Exit codes: 0 no failures, 1 failures found, 2 usage error.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

DOCS = {
    "user-guide.md": [
        "Overview", "Main features", "Getting started", "Installation or account setup",
        "User workflows", "Commands and interface elements", "Settings", "Common errors",
        "FAQ", "Topics owned by other documents",
    ],
    "deployment-administration-guide.md": [
        "Architecture overview", "System requirements", "Dependencies", "Installation",
        "Environment configuration", "Secrets management", "Database setup", "Docker deployment",
        "Nginx integration", "SSL configuration", "CI/CD", "Updates", "Health checks", "Logs",
        "Monitoring", "Backup and restore", "Recovery procedures", "Rollback", "Troubleshooting",
        "Topics owned by other documents",
    ],
    "contribution-guide.md": [
        "Development environment setup", "Repository structure", "Architecture and module boundaries",
        "Coding conventions", "Dependency management", "Git workflow", "Branch conventions",
        "Commit conventions", "Pull request requirements", "Testing requirements",
        "Ruff and linting", "Database migration development", "Adding features",
        "Adding integrations", "Updating documentation", "Code review requirements",
        "Topics owned by other documents",
    ],
}
OWNERSHIP_SECTION = "Topics owned by other documents"
# Keywords that signal content that belongs to another document (matched outside code and outside
# the ownership section).
FORBIDDEN = {
    "user-guide.md": ["ssh", "docker compose", "alembic", "nginx", "certbot", "github actions",
                      "database schema", "pull request", "known_hosts"],
    "deployment-administration-guide.md": ["ruff", "mypy", "pull request", "commit message",
                                           "coding convention"],
    "contribution-guide.md": ["certbot", "known_hosts", "ssh key", "production server",
                              "getting started as a user"],
}
WARNING_REQUIRED_SECTIONS = {
    "deployment-administration-guide.md": ["Updates", "Database setup", "Backup and restore",
                                           "Recovery procedures", "Rollback"],
}
BANNED = {  # word or phrase -> suggestion
    "utilize": "use", "utilise": "use", "initiate": "start", "ensure": "make sure",
    "leverage": "use", "in order to": "to", "prior to": "before", "commence": "start",
    "terminate": "stop", "subsequently": "then", "additionally": "also",
}
CONTRACTION = re.compile(
    r"\b(?:\w+n't|\w+'re|\w+'ve|\w+'ll|\w+'m|\w+'d|it's|that's|there's|let's|what's|here's)\b", re.I)
PASSIVE = re.compile(r"\b(?:is|are|was|were|be|been|being)\s+\w+ed\b", re.I)
SECRET_PATTERNS = [
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bsk-[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b"),
    re.compile(r"\b\d{8,10}:[A-Za-z0-9_-]{35}\b"),  # Telegram bot token shape
    re.compile(r"(?i)\b(?:password|secret|token|api[_-]?key)\s*[:=]\s*['\"]?(?!<|\$|\{|your|example|changeme|change-me|xxx|\.\.\.|\*+|none|null|empty|required|name)[A-Za-z0-9/+_-]{12,}"),
]

failures: list[str] = []
warnings: list[str] = []


def fail(msg: str) -> None:
    failures.append(msg)


def warn(msg: str) -> None:
    warnings.append(msg)


def slug(heading: str) -> str:
    s = re.sub(r"[^\w\s-]", "", heading.strip().lower())
    return re.sub(r"\s", "-", s)


def split_blocks(text: str):
    """Yield (kind, content) with kind in prose|code|heading|table|list|other, skipping fences."""
    in_code = False
    para: list[str] = []
    for raw in text.splitlines():
        if raw.strip().startswith("```"):
            if para:
                yield "prose", "\n".join(para)
                para = []
            in_code = not in_code
            continue
        if in_code:
            continue
        if not raw.strip():
            if para:
                yield "prose", "\n".join(para)
                para = []
            continue
        para.append(raw)
    if para:
        yield "prose", "\n".join(para)


def strip_inline(s: str) -> str:
    s = re.sub(r"`[^`]*`", "X", s)
    s = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", s)
    s = re.sub(r"<[^>]+>", "", s)
    return s


def sentences(line: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(])", line.strip())
    return [p for p in parts if p.strip()]


def sections(text: str) -> dict[str, str]:
    out: dict[str, list[str]] = {}
    cur = ""
    in_code = False
    for line in text.splitlines():
        if line.strip().startswith("```"):
            in_code = not in_code
        m = None if in_code else re.match(r"^##\s+(.*?)\s*#*$", line)
        if m:
            cur = m.group(1).strip()
            out.setdefault(cur, [])
        elif cur:
            out[cur].append(line)
    return {k: "\n".join(v) for k, v in out.items()}


def prose_without_code(text: str) -> str:
    return "\n\n".join(c for _, c in split_blocks(text))


def check_links(path: Path, text: str, root: Path) -> None:
    anchors = {slug(m.group(1)) for m in re.finditer(r"^#{1,6}\s+(.*?)\s*#*$", text, re.M)}
    body = re.sub(r"```.*?```", "", text, flags=re.S)
    for m in re.finditer(r"(?<!\!)\[[^\]]*\]\(([^)\s]+)\)", body):
        target = m.group(1)
        if re.match(r"^(https?:|mailto:|tel:)", target):
            continue
        if "__" in target or "<" in target:
            continue
        if target.startswith("#"):
            if target[1:] not in anchors:
                fail(f"{path.name}: broken anchor {target}")
            continue
        file_part, _, anchor = target.partition("#")
        dest = (path.parent / file_part).resolve()
        if not dest.exists():
            fail(f"{path.name}: broken link {target}")
        elif anchor and dest.suffix == ".md":
            heads = {slug(h.group(1)) for h in re.finditer(r"^#{1,6}\s+(.*?)\s*#*$", dest.read_text(), re.M)}
            if anchor not in heads:
                fail(f"{path.name}: broken anchor {target}")


def load_avoid_terms(glossary: Path) -> dict[str, str]:
    terms: dict[str, str] = {}
    for line in glossary.read_text().splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 3 and not set(cells[0]) <= set("-: ") and cells[0].lower() != "term":
            for bad in re.split(r"[;,]", cells[2]):
                bad = bad.strip().strip("`*_ ").strip()
                if bad and bad.lower() not in ("none", "-", "n/a", "—"):
                    terms[bad.lower()] = cells[0]
    return terms


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", nargs="?", default=".", help="project root (default: current directory)")
    ap.add_argument("--docs-dir", default="docs", help="directory with the documents (default: docs)")
    ap.add_argument("--allow-placeholders", action="store_true", help="accept __APP_NAME__ tokens (for templates)")
    ap.add_argument("--max-warnings", type=int, default=-1, help="fail when warnings exceed this number")
    args = ap.parse_args()

    root = Path(args.project).resolve()
    docs_dir = root / args.docs_dir
    if not docs_dir.is_dir():
        print(f"validate-docs: docs directory not found: {docs_dir}", file=sys.stderr)
        return 2

    texts: dict[str, str] = {}
    for name in DOCS:
        p = docs_dir / name
        if not p.is_file():
            fail(f"missing required document: {args.docs_dir}/{name}")
        else:
            texts[name] = p.read_text()
    glossary = docs_dir / "glossary.md"
    avoid: dict[str, str] = {}
    if glossary.is_file():
        avoid = load_avoid_terms(glossary)
    else:
        fail(f"missing glossary: {args.docs_dir}/glossary.md")

    for name, text in texts.items():
        path = docs_dir / name
        secs = sections(text)
        for req in DOCS[name]:
            if req not in secs:
                fail(f"{name}: missing section '## {req}'")
        if "Prerequisites:" not in text:
            fail(f"{name}: no 'Prerequisites:' list found")
        if not args.allow_placeholders and re.search(r"__[A-Z_]+__", text):
            fail(f"{name}: unreplaced placeholder token")
        if re.search(r"\bTODO\b", text):
            warn(f"{name}: contains TODO")
        check_links(path, text, root)
        for pat in SECRET_PATTERNS:
            for m in pat.finditer(text):
                fail(f"{name}: secret-like string near '{m.group(0)[:12]}...'")

        owned = {k: v for k, v in secs.items() if k != OWNERSHIP_SECTION}
        body_text = "\n".join(owned.values())
        scan = prose_without_code(body_text).lower()
        scan = re.sub(r"\(([^)]*\.md[^)]*)\)", "", scan)
        for kw in FORBIDDEN.get(name, []):
            if re.search(r"(?<![\w-])" + re.escape(kw) + r"(?![\w-])", scan):
                fail(f"{name}: topic '{kw}' belongs to another document; link to it instead")
        for sec in WARNING_REQUIRED_SECTIONS.get(name, []):
            content = secs.get(sec, "")
            if content.strip() and not re.search(r"not applicable", content, re.I) and "warning" not in content.lower():
                fail(f"{name}: section '{sec}' needs a Warning before risky steps")

        # STE subset
        for _, block in split_blocks(body_text):
            for line in block.splitlines():
                stripped = line.strip()
                if stripped.startswith("|") or stripped.startswith("#"):
                    continue
                is_step = bool(re.match(r"^\d+\.\s", stripped))
                content = re.sub(r"^(\d+\.|[-*>]+)\s*", "", stripped)
                content = re.sub(r"^\*\*[^*]+:\*\*\s*", "", content)
                clean = strip_inline(content)
                for sent in sentences(clean):
                    words = re.findall(r"[A-Za-z0-9][\w'./-]*", sent)
                    limit = 20 if is_step else 25
                    if len(words) > limit:
                        fail(f"{name}: sentence has {len(words)} words (limit {limit}): '{sent[:70]}...'")
                    m = CONTRACTION.search(sent)
                    if m:
                        fail(f"{name}: contraction '{m.group(0)}'")
                    low = sent.lower()
                    for bad, good in BANNED.items():
                        if re.search(r"\b" + re.escape(bad) + r"\b", low):
                            fail(f"{name}: avoid '{bad}', use '{good}'")
                    for bad, good in avoid.items():
                        if re.search(r"(?<![\w-])" + re.escape(bad) + r"(?![\w-])", low):
                            fail(f"{name}: glossary says avoid '{bad}', use '{good}'")
                    if PASSIVE.search(sent):
                        warn(f"{name}: possible passive voice: '{sent[:60]}...'")

    # Distinct responsibilities: no long duplicated paragraph across documents.
    seen: dict[str, str] = {}
    for name, text in texts.items():
        for _, block in split_blocks(text):
            norm = re.sub(r"\s+", " ", block.strip().lower())
            if len(norm) >= 120 and not norm.startswith("|"):
                if norm in seen and seen[norm] != name:
                    fail(f"{name}: paragraph duplicated from {seen[norm]}; link to the owner instead")
                seen.setdefault(norm, name)

    print(f"validate-docs: {len(texts)}/3 documents read, {len(failures)} failure(s), {len(warnings)} warning(s)")
    for w in warnings[:40]:
        print(f"  WARN  {w}")
    for f in failures:
        print(f"  FAIL  {f}")
    if args.max_warnings >= 0 and len(warnings) > args.max_warnings:
        print(f"  FAIL  warnings exceed limit {args.max_warnings}")
        return 1
    print("validate-docs: checked a SUBSET of STE rules only (sentence length, contractions, banned words, "
          "glossary, structure). This is not ASD-STE100 compliance.")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
