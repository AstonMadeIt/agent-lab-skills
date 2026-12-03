#!/usr/bin/env python3
"""skillctl — skill manager for the agent-lab canonical skills repo.

Standard library only. Run from anywhere:

    python3 bin/skillctl.py <command> [options]

Commands
  new NAME            scaffold a skill into incoming/ (provenance fields required)
  validate            check format, required sections, secrets (canonical + incoming)
  list                list skills with status
  manifest            write skills.lock.json (sha256 per skill)          [WRITE]
  drift               compare files to the lock and check every link target
  link                wire canonical skills into consumer dirs (targets.json)  [WRITE]
  promote NAME        move incoming/NAME into skills/ (owner only)       [WRITE]

Exit codes: 0 ok, 1 findings/validation errors, 2 usage or refusal.
Rules: R28 (skill provenance), R18 (commands tell the truth: nothing is swallowed).
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CANON = ROOT / "skills"
INCOMING = ROOT / "incoming"
ARCHIVE = ROOT / "archive"
LOCK = ROOT / "skills.lock.json"
TARGETS = ROOT / "targets.json"
TEMPLATE = ROOT / "templates" / "SKILL.template.md"

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
REQUIRED_SECTIONS = [
    "when to use",
    "when not to use",
    "procedure",
    "gotchas",
    "acceptance",
    "commands",
]
SECRET_PATTERNS = [
    (re.compile(r"AKIA[0-9A-Z]{16}"), "AWS access key id"),
    (re.compile(r"-----BEGIN (RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"), "private key"),
    (re.compile(r"\bghp_[A-Za-z0-9]{30,}"), "GitHub token"),
    (re.compile(r"\bgithub_pat_[A-Za-z0-9_]{30,}"), "GitHub fine-grained token"),
    (re.compile(r"\bxai-[A-Za-z0-9]{20,}"), "xAI API key"),
    (re.compile(r"\bsk-[A-Za-z0-9_-]{20,}"), "API secret key"),
    (re.compile(r"\b\d{8,10}:[A-Za-z0-9_-]{35}\b"), "Telegram bot token"),
]
MAX_LINES_WARN = 500
BOT_ENV = "AGENT_LAB_BOT"  # set in every bot's environment; bots cannot promote


# ---------------------------------------------------------------- helpers
def die(msg: str, code: int = 2) -> None:
    print(f"skillctl: {msg}", file=sys.stderr)
    sys.exit(code)


def now_utc() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def parse_frontmatter(text: str) -> tuple[dict, str]:
    """Parse a small YAML subset: scalars, [a, b] lists, one level of nesting."""
    if not text.startswith("---"):
        raise ValueError("missing YAML frontmatter (file must start with ---)")
    lines = text.splitlines()
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        raise ValueError("frontmatter not closed with ---")
    data: dict = {}
    parent = None
    for raw in lines[1:end]:
        if not raw.strip() or raw.strip().startswith("#"):
            continue
        indented = raw.startswith("  ") or raw.startswith("\t")
        if ":" not in raw:
            raise ValueError(f"unparseable frontmatter line: {raw!r}")
        key, _, val = raw.strip().partition(":")
        key, val = key.strip(), val.strip()
        parsed = _scalar(val)
        if indented and parent is not None:
            data[parent][key] = parsed
        elif val == "":
            data[key] = {}
            parent = key
        else:
            data[key] = parsed
            parent = None
    body = "\n".join(lines[end + 1:])
    return data, body


def _scalar(val: str):
    if val.startswith("[") and val.endswith("]"):
        inner = val[1:-1].strip()
        return [_unquote(x.strip()) for x in inner.split(",") if x.strip()] if inner else []
    return _unquote(val)


def _unquote(v: str) -> str:
    if len(v) >= 2 and v[0] == v[-1] == '"':
        return v[1:-1].replace('\\"', '"').replace("\\\\", "\\")
    if len(v) >= 2 and v[0] == v[-1] == "'":
        return v[1:-1].replace("''", "'")
    return v


YAML_INDICATORS = tuple("*&!%@`|>{")


def yaml_safety_issues(text: str) -> list[str]:
    """Flag plain (unquoted) scalars that real YAML parsers reject or misread."""
    issues = []
    lines = text.splitlines()
    for raw in lines[1:]:
        if raw.strip() == "---":
            break
        if ":" not in raw or raw.strip().startswith("#"):
            continue
        key, _, val = raw.strip().partition(":")
        val = val.strip()
        if not val or val[0] in "\"'[":
            continue
        if ": " in val or val.endswith(":"):
            issues.append(f"value of '{key.strip()}' contains ': ' unquoted; wrap it in double quotes")
        elif val.startswith(YAML_INDICATORS) or " #" in val:
            issues.append(f"value of '{key.strip()}' starts with a YAML indicator or has ' #'; wrap it in double quotes")
    return issues


def dump_frontmatter(data: dict) -> str:
    out = ["---"]
    for k, v in data.items():
        if isinstance(v, dict):
            out.append(f"{k}:")
            for k2, v2 in v.items():
                out.append(f"  {k2}: {_fmt(v2)}")
        else:
            out.append(f"{k}: {_fmt(v)}")
    out.append("---")
    return "\n".join(out)


def _fmt(v) -> str:
    if isinstance(v, list):
        return "[" + ", ".join(str(x) for x in v) + "]"
    s = str(v)
    if any(c in s for c in ":#\"'") or s != s.strip() or s.startswith(YAML_INDICATORS) or s == "":
        return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'
    return s


def skill_dirs(base: Path) -> list[Path]:
    if not base.exists():
        return []
    return sorted(p for p in base.iterdir() if p.is_dir() and not p.name.startswith("."))


def dir_hash(path: Path) -> tuple[str, int]:
    h = hashlib.sha256()
    files = sorted(
        p for p in path.rglob("*")
        if p.is_file() and p.name != ".DS_Store" and "__pycache__" not in p.parts
    )
    for f in files:
        h.update(str(f.relative_to(path)).encode())
        h.update(b"\0")
        h.update(f.read_bytes())
        h.update(b"\0")
    return h.hexdigest(), len(files)


def load_targets() -> dict:
    if not TARGETS.exists():
        die(f"missing {TARGETS.name}")
    return json.loads(TARGETS.read_text())


def resolve_target_path(p: str) -> Path:
    # normpath, not resolve(): the target itself is usually a symlink, and
    # resolving it would make the link look like the directory it points to.
    path = Path(os.path.expanduser(p))
    return Path(os.path.normpath(path if path.is_absolute() else ROOT / path))


# ---------------------------------------------------------------- validate
def validate_skill(path: Path, incoming: bool) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warns: list[str] = []
    md = path / "SKILL.md"
    if not md.exists():
        return [f"{path.name}: SKILL.md missing (must be spelled in capitals)"], warns
    text = md.read_text(encoding="utf-8")
    try:
        fm, body = parse_frontmatter(text)
    except ValueError as e:
        return [f"{path.name}: {e}"], warns
    for issue in yaml_safety_issues(text):
        errors.append(f"{path.name}: {issue}")

    name = fm.get("name", "")
    desc = fm.get("description", "")
    if not name:
        errors.append(f"{path.name}: frontmatter 'name' missing")
    elif not NAME_RE.match(name) or len(name) > 64:
        errors.append(f"{path.name}: name {name!r} must be 1-64 chars, lowercase, single hyphens")
    elif name != path.name:
        errors.append(f"{path.name}: name {name!r} must equal folder name")
    if not desc:
        errors.append(f"{path.name}: frontmatter 'description' missing")
    elif not (1 <= len(desc) <= 1024):
        errors.append(f"{path.name}: description must be 1-1024 chars (is {len(desc)})")
    elif len(desc) < 40:
        warns.append(f"{path.name}: description is short; say when to use it so agents can choose it")

    meta = fm.get("metadata", {}) if isinstance(fm.get("metadata"), dict) else {}
    if incoming:
        for k in ("author", "model", "created"):
            if not meta.get(k):
                errors.append(f"{path.name}: incoming skills need metadata.{k} (R28 provenance)")
    status = meta.get("status", "")
    if status and status not in ("draft", "canonical", "deprecated"):
        warns.append(f"{path.name}: unknown metadata.status {status!r}")

    headings = [h.strip().lower() for h in re.findall(r"^##\s+(.+)$", body, flags=re.M)]
    for sec in REQUIRED_SECTIONS:
        if not any(h.startswith(sec) for h in headings):
            errors.append(f"{path.name}: missing section '## {sec.title()}'")

    for f in path.rglob("*"):
        if f.is_file() and f.suffix in (".md", ".py", ".sh", ".txt", ".json", ".yaml", ".yml"):
            content = f.read_text(encoding="utf-8", errors="replace")
            for rx, label in SECRET_PATTERNS:
                if rx.search(content):
                    errors.append(f"{path.name}: possible {label} in {f.relative_to(path)}")

    n_lines = text.count("\n") + 1
    if n_lines > MAX_LINES_WARN:
        warns.append(f"{path.name}: SKILL.md has {n_lines} lines; move detail into references/")
    return errors, warns


def cmd_validate(args) -> int:
    targets = []
    if args.name:
        for base, inc in ((CANON, False), (INCOMING, True)):
            if (base / args.name).is_dir():
                targets.append((base / args.name, inc))
        if not targets:
            die(f"no skill named {args.name!r} in skills/ or incoming/")
    else:
        targets = [(p, False) for p in skill_dirs(CANON)] + [(p, True) for p in skill_dirs(INCOMING)]
    names: dict[str, Path] = {}
    all_err, all_warn = [], []
    for path, inc in targets:
        e, w = validate_skill(path, inc)
        all_err += e
        all_warn += w
        if path.name in names and not args.name:
            all_err.append(f"{path.name}: duplicate name in {names[path.name].parent.name}/ and {path.parent.name}/")
        names[path.name] = path
    for w in all_warn:
        print(f"WARN  {w}")
    for e in all_err:
        print(f"ERROR {e}")
    print(f"validate: {len(targets)} skill(s), {len(all_err)} error(s), {len(all_warn)} warning(s)")
    return 1 if all_err else 0


# ---------------------------------------------------------------- list
def cmd_list(args) -> int:
    rows = []
    for base, where in ((CANON, "canonical"), (INCOMING, "incoming")):
        for p in skill_dirs(base):
            try:
                fm, _ = parse_frontmatter((p / "SKILL.md").read_text(encoding="utf-8"))
            except Exception as e:  # noqa: BLE001 - reported, not swallowed
                fm = {"description": f"<unreadable: {e}>"}
            meta = fm.get("metadata", {}) if isinstance(fm.get("metadata"), dict) else {}
            rows.append({
                "name": p.name,
                "where": where,
                "status": meta.get("status", ""),
                "labs": meta.get("labs", ""),
                "description": fm.get("description", ""),
            })
    if args.json:
        print(json.dumps(rows, indent=2))
    else:
        for r in rows:
            d = r["description"]
            print(f"{r['where']:<10} {r['name']:<32} {str(r['status']):<10} {d[:70]}{'...' if len(d) > 70 else ''}")
        print(f"{len(rows)} skill(s)")
    return 0


# ---------------------------------------------------------------- manifest
def build_manifest() -> dict:
    skills = {}
    for p in skill_dirs(CANON):
        digest, n = dir_hash(p)
        version = ""
        try:
            fm, _ = parse_frontmatter((p / "SKILL.md").read_text(encoding="utf-8"))
            meta = fm.get("metadata", {}) if isinstance(fm.get("metadata"), dict) else {}
            version = meta.get("version", "")
        except Exception:  # noqa: BLE001 - validate reports format problems
            pass
        skills[p.name] = {"sha256": digest, "files": n, "version": version}
    return {"generated_at": now_utc(), "skills": skills}


def cmd_manifest(args) -> int:
    m = build_manifest()
    if args.dry_run:
        print(json.dumps(m, indent=2))
        return 0
    LOCK.write_text(json.dumps(m, indent=2) + "\n")
    print(f"[WRITE] {LOCK.name}: {len(m['skills'])} skill(s) pinned")
    return 0


# ---------------------------------------------------------------- drift
def cmd_drift(args) -> int:
    findings: list[str] = []
    if not LOCK.exists():
        findings.append("skills.lock.json missing: run `skillctl manifest`")
        locked = {}
    else:
        locked = json.loads(LOCK.read_text()).get("skills", {})
    current = build_manifest()["skills"]
    for name, info in current.items():
        if name not in locked:
            findings.append(f"{name}: in skills/ but not in the lock (promoted without manifest?)")
        elif info["sha256"] != locked[name]["sha256"]:
            findings.append(f"{name}: changed since the lock (edited in place? R28)")
    for name in locked:
        if name not in current:
            findings.append(f"{name}: in the lock but missing from skills/")

    cfg = load_targets()
    for t in ([] if args.lock_only else cfg.get("targets", [])):
        if not t.get("enabled"):
            continue
        tp = resolve_target_path(t["path"])
        if t.get("mode") == "dir":
            if not tp.is_symlink():
                findings.append(f"target {t['name']}: {tp} is {'a real directory (copy!)' if tp.exists() else 'missing'}; expected a symlink to skills/")
            elif tp.resolve() != CANON.resolve():
                findings.append(f"target {t['name']}: {tp} points to {tp.resolve()}, not skills/")
        else:
            for name in current:
                link = tp / name
                if not link.exists() and not link.is_symlink():
                    findings.append(f"target {t['name']}: {name} not linked at {link}")
                elif not link.is_symlink():
                    findings.append(f"target {t['name']}: {link} is a copy, not a symlink")
                elif link.resolve() != (CANON / name).resolve():
                    findings.append(f"target {t['name']}: {link} points elsewhere ({link.resolve()})")
    for f in findings:
        print(f"DRIFT {f}")
    print(f"drift: {len(findings)} finding(s)")
    return 1 if findings else 0


# ---------------------------------------------------------------- link
def cmd_link(args) -> int:
    cfg = load_targets()
    targets = cfg.get("targets", [])
    if args.target:
        targets = [t for t in targets if t["name"] in args.target]
        missing = set(args.target) - {t["name"] for t in targets}
        if missing:
            die(f"unknown target(s): {', '.join(sorted(missing))}")
    else:
        targets = [t for t in targets if t.get("enabled")]
    problems = 0
    for t in targets:
        tp = resolve_target_path(t["path"])
        pairs = [(tp, CANON)] if t.get("mode") == "dir" else [(tp / p.name, p) for p in skill_dirs(CANON)]
        for link, src in pairs:
            label = "[dry-run]" if args.dry_run else "[WRITE]"
            if link.is_symlink():
                if link.resolve() == src.resolve():
                    print(f"ok      {t['name']}: {link}")
                    continue
                if not args.force:
                    print(f"SKIP    {t['name']}: {link} points elsewhere; rerun with --force to repoint")
                    problems += 1
                    continue
                if not args.dry_run:
                    link.unlink()
            elif link.exists():
                print(f"REFUSE  {t['name']}: {link} is a real file/dir (a copy?). Move it aside yourself; skillctl never deletes data.")
                problems += 1
                continue
            print(f"{label} {t['name']}: {link} -> {src}")
            if not args.dry_run:
                link.parent.mkdir(parents=True, exist_ok=True)
                link.symlink_to(src, target_is_directory=True)
    return 1 if problems else 0


# ---------------------------------------------------------------- new
def cmd_new(args) -> int:
    name = args.name
    if not NAME_RE.match(name) or len(name) > 64:
        die("name must be 1-64 chars, lowercase alphanumeric, single hyphens")
    for base in (CANON, INCOMING):
        if (base / name).exists():
            die(f"{base.name}/{name} already exists")
    if not TEMPLATE.exists():
        die(f"template missing: {TEMPLATE}")
    author = args.author or os.environ.get(BOT_ENV) or os.environ.get("USER", "unknown")
    tpl = TEMPLATE.read_text(encoding="utf-8")
    desc = args.description or f"TODO - say when to use {name} and what it produces."
    desc = desc.replace("\\", "\\\\").replace('"', '\\"')
    text = (tpl.replace("{{name}}", name)
               .replace("{{description}}", desc)
               .replace("{{author}}", author)
               .replace("{{model}}", args.model or os.environ.get("AGENT_LAB_MODEL", "human"))
               .replace("{{created}}", dt.date.today().isoformat()))
    dest = INCOMING / name
    dest.mkdir(parents=True)
    (dest / "SKILL.md").write_text(text, encoding="utf-8")
    print(f"[WRITE] incoming/{name}/SKILL.md (draft; promote with an owner review)")
    return 0


# ---------------------------------------------------------------- promote
def cmd_promote(args) -> int:
    if os.environ.get(BOT_ENV):
        die(f"refused: {BOT_ENV}={os.environ[BOT_ENV]} is set. Bots propose; only the owner promotes (R25, R28).")
    owners = load_targets().get("owners", [])
    if args.approved_by not in owners:
        die(f"refused: --approved-by must be one of the owners in targets.json ({', '.join(owners) or 'none set'})")
    src = INCOMING / args.name
    if not src.is_dir():
        die(f"incoming/{args.name} not found")
    errors, warns = validate_skill(src, incoming=True)
    for w in warns:
        print(f"WARN  {w}")
    if errors:
        for e in errors:
            print(f"ERROR {e}")
        die("refused: fix validation errors first", 1)
    dest = CANON / args.name
    if dest.exists():
        if not args.replace:
            die(f"skills/{args.name} exists; rerun with --replace to archive the old version")
        stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
        ARCHIVE.mkdir(exist_ok=True)
        shutil.move(str(dest), str(ARCHIVE / f"{args.name}-{stamp}"))
        print(f"[WRITE] archived old skills/{args.name} -> archive/{args.name}-{stamp}")
    shutil.move(str(src), str(dest))
    md = dest / "SKILL.md"
    fm, body = parse_frontmatter(md.read_text(encoding="utf-8"))
    meta = fm.get("metadata") if isinstance(fm.get("metadata"), dict) else {}
    meta.update({"status": "canonical", "promoted_by": args.approved_by, "promoted": dt.date.today().isoformat()})
    fm["metadata"] = meta
    md.write_text(dump_frontmatter(fm) + "\n" + body.lstrip("\n"), encoding="utf-8")
    print(f"[WRITE] promoted incoming/{args.name} -> skills/{args.name}")
    m = build_manifest()
    LOCK.write_text(json.dumps(m, indent=2) + "\n")
    print(f"[WRITE] {LOCK.name} regenerated ({len(m['skills'])} skills). Commit both changes in one PR.")
    return 0


# ---------------------------------------------------------------- main
def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="skillctl", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("new", help="scaffold a skill into incoming/")
    p.add_argument("name")
    p.add_argument("--description")
    p.add_argument("--author")
    p.add_argument("--model")
    p.set_defaults(fn=cmd_new)

    p = sub.add_parser("validate", help="validate skills")
    p.add_argument("name", nargs="?")
    p.set_defaults(fn=cmd_validate)

    p = sub.add_parser("list", help="list skills")
    p.add_argument("--json", action="store_true")
    p.set_defaults(fn=cmd_list)

    p = sub.add_parser("manifest", help="write skills.lock.json [WRITE]")
    p.add_argument("--dry-run", action="store_true")
    p.set_defaults(fn=cmd_manifest)

    p = sub.add_parser("drift", help="check lock and link targets")
    p.add_argument("--lock-only", action="store_true", help="skip link targets (CI has no sibling repos)")
    p.set_defaults(fn=cmd_drift)

    p = sub.add_parser("link", help="symlink canonical skills into consumers [WRITE]")
    p.add_argument("--target", action="append", help="target name from targets.json (repeatable); default: enabled targets")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--force", action="store_true", help="repoint symlinks that point elsewhere (never deletes real dirs)")
    p.set_defaults(fn=cmd_link)

    p = sub.add_parser("promote", help="move incoming/NAME to skills/ (owner only) [WRITE]")
    p.add_argument("name")
    p.add_argument("--approved-by", required=True)
    p.add_argument("--replace", action="store_true")
    p.set_defaults(fn=cmd_promote)

    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
