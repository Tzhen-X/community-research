#!/usr/bin/env python3
"""Validate Agent Skills compliance, Markdown links, license bundling, and hygiene."""

from __future__ import annotations

import re
import sys
import unicodedata
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL_NAME = "community-research"

NAME_PATTERN = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
FENCE_PATTERN = re.compile(r"^([ \t]{0,3})(`{3,}|~{3,})")
HEADING_PATTERN = re.compile(r"^[ \t]{0,3}#{1,6}[ \t]+(.+?)[ \t]*#*[ \t]*$")
INLINE_LINK_PATTERN = re.compile(r"(?<!!)\[([^\]]+)\]\(([^)\n]+)\)")
REF_DEF_PATTERN = re.compile(r"^[ \t]{0,3}\[([^\]]+)\]:[ \t]*(.+)$")
REF_USE_PATTERN = re.compile(r"(?<!!)\[([^\]]+)\]\[([^\]]*)\]")

# YAML 1.2 valid double-quoted escape sequences.
YAML_DQ_ESCAPE_RE = re.compile(
    r'\\(?:["\\/0abtnvfre N_LP]|x[0-9A-Fa-f]{2}|u[0-9A-Fa-f]{4}|U[0-9A-Fa-f]{8})'
)

# Portability and secret hygiene patterns (generic, no private project terms).
# Each pattern is intentionally written so its own regex literal never self-matches.
HYGIENE_PATTERNS: list[tuple[str, re.Pattern[str], bool]] = [
    ("macOS user absolute path", re.compile(r"/Users/[A-Za-z0-9._-]+/"), False),
    ("Linux user absolute path", re.compile(r"/home/[A-Za-z0-9._-]+/"), False),
    (
        "Windows drive path",
        re.compile(r"\b[A-Za-z]:[/\\](?:Users|Data|Projects|Program Files)"),
        False,
    ),
    ("GitHub classic token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"), True),
    ("GitHub fine-grained token", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b"), True),
    ("Private key header", re.compile(r"-----BEGIN [A-Z ]+PRIVATE KEY-----"), True),
]


def _redact_secrets(message: str) -> str:
    """Ensure no secret token or private key header is ever echoed in any diagnostic."""
    redacted = message
    for _, pattern, is_secret in HYGIENE_PATTERNS:
        if is_secret:
            redacted = pattern.sub("[REDACTED]", redacted)
    return redacted


def _validate_double_quoted_escapes(inner: str) -> None:
    idx = 0
    length = len(inner)
    while idx < length:
        if inner[idx] != "\\":
            idx += 1
            continue
        match = YAML_DQ_ESCAPE_RE.match(inner, idx)
        if not match:
            snippet = inner[idx : idx + 2]
            raise ValueError(f"Invalid YAML escape sequence in double-quoted string: {snippet!r}")
        idx = match.end()


def _validate_plain_scalar(val: str) -> str:
    if val.startswith(("*", "&", "!", "%", "@", "`")):
        raise ValueError(f"Unsupported or invalid leading YAML indicator in scalar: {val[0]!r}")
    if ": " in val or "\t:" in val or val.endswith(":"):
        raise ValueError("Unquoted mapping indicator (': ') is not allowed in plain YAML scalar")
    if " #" in val or "\t#" in val:
        raise ValueError("Inline comment or unquoted ' #' is not allowed in plain YAML scalar")
    return val


def _unquote_scalar(raw: str) -> str:
    val = raw.strip()
    if not val:
        return ""
    if val[0] == '"':
        if len(val) < 2 or not val.endswith('"'):
            raise ValueError("Unterminated double-quoted YAML scalar")
        inner = val[1:-1]
        _validate_double_quoted_escapes(inner)
        return inner
    if val[0] == "'":
        if len(val) < 2 or not val.endswith("'"):
            raise ValueError("Unterminated single-quoted YAML scalar")
        inner = val[1:-1]
        # Inside single-quoted YAML scalars, single quotes must be doubled ('')
        if re.search(r"(?<!')'(?!')", inner):
            raise ValueError("Unescaped single quote inside single-quoted YAML scalar")
        return inner.replace("''", "'")
    if val.startswith("[") or val.startswith("{"):
        raise ValueError("Flow collection not allowed for scalar field")
    return _validate_plain_scalar(val)


def _parse_yaml_mapping(lines: list[str]) -> dict[str, Any]:
    """Strict YAML frontmatter parser (zero external deps, supports mappings/blocks/lists)."""
    result: dict[str, Any] = {}
    idx = 0
    total = len(lines)

    while idx < total:
        line = lines[idx]
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            idx += 1
            continue
        if line[0] in (" ", "\t"):
            raise ValueError(f"Unexpected indentation at frontmatter line {idx + 2}")
        if ":" not in line:
            raise ValueError(f"Invalid YAML syntax at frontmatter line {idx + 2}")

        key, rest = line.split(":", 1)
        key = key.strip()
        if not key or not re.match(r"^[A-Za-z0-9_-]+$", key):
            raise ValueError(f"Invalid YAML key at frontmatter line {idx + 2}: {key!r}")
        if key in result:
            raise ValueError(f"Duplicate YAML key in frontmatter: {key!r}")

        val_str = rest.strip()
        idx += 1

        # Block scalar (|, |-, |+, >, >-, >+)
        if re.match(r"^[|>][+-]?$", val_str):
            style = val_str[0]
            chomp = val_str[1:] if len(val_str) > 1 else ""
            block_lines: list[str] = []
            block_indent: int | None = None
            while idx < total:
                next_line = lines[idx]
                if not next_line.strip():
                    block_lines.append("")
                    idx += 1
                    continue
                indent = len(next_line) - len(next_line.lstrip(" "))
                if indent == 0:
                    break
                if "\t" in next_line[:indent]:
                    raise ValueError(f"Tab indentation not allowed in YAML at line {idx + 2}")
                if block_indent is None:
                    block_indent = indent
                if indent < block_indent:
                    break
                block_lines.append(next_line[block_indent:])
                idx += 1
            if not block_lines:
                raise ValueError(f"Empty block scalar for key {key!r}")
            while block_lines and block_lines[-1] == "" and chomp != "+":
                block_lines.pop()
            if style == ">":
                joined = " ".join(part.strip() if part.strip() else "\n" for part in block_lines)
                joined = re.sub(r" ?\n ?", "\n", joined).strip()
            else:
                joined = "\n".join(block_lines)
            result[key] = joined
            continue

        # Nested block (mapping or sequence)
        if val_str == "":
            nested_lines: list[tuple[int, str, int]] = []
            while idx < total:
                next_line = lines[idx]
                if not next_line.strip() or next_line.strip().startswith("#"):
                    idx += 1
                    continue
                indent = len(next_line) - len(next_line.lstrip(" "))
                if indent == 0:
                    break
                if "\t" in next_line[:indent]:
                    raise ValueError(f"Tab indentation not allowed in YAML at line {idx + 2}")
                nested_lines.append((indent, next_line[indent:], idx + 2))
                idx += 1
            if not nested_lines:
                result[key] = ""
                continue
            first_content = nested_lines[0][1]
            if first_content.startswith("- ") or first_content == "-":
                items: list[str] = []
                for _, content, lno in nested_lines:
                    if not (content.startswith("- ") or content == "-"):
                        raise ValueError(f"Invalid YAML sequence item at line {lno}")
                    items.append(_unquote_scalar(content[1:]))
                result[key] = items
            else:
                nested_map: dict[str, str] = {}
                base_indent = nested_lines[0][0]
                for indent, content, lno in nested_lines:
                    if indent != base_indent or ":" not in content:
                        raise ValueError(f"Invalid nested YAML mapping at line {lno}")
                    nk, nv = content.split(":", 1)
                    nk = nk.strip()
                    if not nk:
                        raise ValueError(f"Empty nested YAML key at line {lno}")
                    nested_map[nk] = _unquote_scalar(nv)
                result[key] = nested_map
            continue

        # Single-line scalar (may be followed by plain multiline continuation)
        if val_str.startswith("- "):
            raise ValueError(f"Unexpected sequence marker on scalar line for key {key!r}")
        scalar = _unquote_scalar(val_str)
        if not val_str.startswith(("'", '"')):
            cont_parts = [scalar]
            while idx < total:
                next_line = lines[idx]
                if not next_line.strip():
                    break
                indent = len(next_line) - len(next_line.lstrip(" "))
                if indent == 0:
                    break
                if "\t" in next_line[:indent]:
                    raise ValueError(f"Tab indentation not allowed in YAML at line {idx + 2}")
                cont_parts.append(_validate_plain_scalar(next_line.strip()))
                idx += 1
            scalar = " ".join(cont_parts)
        result[key] = scalar

    return result


def parse_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("SKILL.md must start with YAML frontmatter '---'")
    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        raise ValueError("SKILL.md frontmatter is missing closing '---'")

    fm_lines = lines[1:end_idx]
    try:
        import yaml  # type: ignore

        loaded = yaml.safe_load("\n".join(fm_lines))
        if not isinstance(loaded, dict):
            raise ValueError("SKILL.md frontmatter must parse as a YAML mapping")
        fm: dict[str, Any] = loaded
    except ImportError:
        fm = _parse_yaml_mapping(fm_lines)
    except Exception as exc:
        raise ValueError(f"Invalid YAML frontmatter: {exc}") from exc

    body = "\n".join(lines[end_idx + 1 :])
    return fm, body


def _strip_code_from_markdown(text: str) -> list[tuple[int, str]]:
    """Return (1-based line_no, line_without_inline_code) skipping fenced code blocks."""
    out: list[tuple[int, str]] = []
    in_fence = False
    fence_char = ""
    fence_len = 0

    for lineno, line in enumerate(text.splitlines(), start=1):
        match = FENCE_PATTERN.match(line)
        if match:
            marker = match.group(2)
            if not in_fence:
                in_fence = True
                fence_char = marker[0]
                fence_len = len(marker)
                continue
            if marker[0] == fence_char and len(marker) >= fence_len and line[match.end() :].strip() == "":
                in_fence = False
                fence_char = ""
                fence_len = 0
                continue
        if in_fence:
            continue
        cleaned = re.sub(r"(`+)([^`]|(?<!`)(?=`))*\1", "", line)
        out.append((lineno, cleaned))
    return out


def _github_heading_slug(heading: str) -> str:
    text = re.sub(r"`([^`]*)`", r"\1", heading)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = text.strip().lower()
    chars: list[str] = []
    for ch in text:
        if ch == " " or ch == "-":
            chars.append("-")
        elif ch == "_":
            chars.append("_")
        else:
            cat = unicodedata.category(ch)
            if cat[0] in ("L", "N"):
                chars.append(ch)
    return "".join(chars)


def _extract_heading_slugs(md_file: Path) -> set[str]:
    slugs: set[str] = set()
    counts: dict[str, int] = {}
    for _, line in _strip_code_from_markdown(md_file.read_text(encoding="utf-8")):
        m = HEADING_PATTERN.match(line)
        if not m:
            continue
        base = _github_heading_slug(m.group(1))
        if not base:
            continue
        if base in counts:
            counts[base] += 1
            slugs.add(f"{base}-{counts[base]}")
        else:
            counts[base] = 0
            slugs.add(base)
    return slugs


def _extract_link_target(raw_dest: str) -> str:
    dest = raw_dest.strip()
    if dest.startswith("<"):
        end = dest.find(">")
        if end != -1:
            return dest[1:end].strip()
    parts = dest.split(None, 1)
    return parts[0] if parts else ""


def validate_skill_md(repo_root: Path, skill_dir: Path, errors: list[str]) -> None:
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        errors.append(f"Missing required skill file: {skill_md}")
        return

    text = skill_md.read_text(encoding="utf-8")
    line_count = len(text.splitlines())
    if line_count > 500:
        errors.append(f"SKILL.md has {line_count} lines (recommended <= 500)")

    try:
        fm, _ = parse_frontmatter(text)
    except ValueError as exc:
        errors.append(str(exc))
        return

    name = fm.get("name")
    if not isinstance(name, str) or not name.strip():
        errors.append("Frontmatter 'name' must be a non-empty string")
    else:
        if len(name) > 64:
            errors.append(f"Frontmatter 'name' exceeds 64 chars: {len(name)}")
        if not NAME_PATTERN.match(name):
            errors.append(f"Frontmatter 'name' violates Agent Skills format: {name!r}")
        if name != skill_dir.name:
            errors.append(
                f"Frontmatter 'name' ({name!r}) does not match parent directory ({skill_dir.name!r})"
            )

    description = fm.get("description")
    if not isinstance(description, str) or not description.strip():
        errors.append("Frontmatter 'description' must be a non-empty string")
    elif len(description) > 1024:
        errors.append(f"Frontmatter 'description' exceeds 1024 chars: {len(description)}")

    lic = fm.get("license")
    if not isinstance(lic, str) or not lic.strip():
        errors.append("Frontmatter 'license' must be a non-empty string")

    if "metadata" in fm:
        meta = fm["metadata"]
        if not isinstance(meta, dict):
            errors.append("Frontmatter 'metadata' must be a string-to-string mapping")
        else:
            for mk, mv in meta.items():
                if not isinstance(mk, str) or not isinstance(mv, str):
                    errors.append(
                        f"Frontmatter 'metadata' entry {mk!r} must map string to string"
                    )

    root_license = repo_root / "LICENSE"
    skill_license = skill_dir / "LICENSE"
    if not root_license.is_file():
        errors.append("Missing root LICENSE file")
    if not skill_license.is_file():
        errors.append("Missing bundled LICENSE inside skill directory")
    elif root_license.is_file():
        if root_license.read_text(encoding="utf-8") != skill_license.read_text(encoding="utf-8"):
            errors.append("Bundled skill LICENSE differs from repository root LICENSE")


def validate_markdown_links(repo_root: Path, skill_dir: Path, errors: list[str]) -> None:
    md_files = sorted(repo_root.rglob("*.md"))
    slug_cache: dict[Path, set[str]] = {}

    def get_slugs(path: Path) -> set[str]:
        if path not in slug_cache:
            slug_cache[path] = _extract_heading_slugs(path)
        return slug_cache[path]

    def check_target(md_file: Path, lineno: int, raw_target: str) -> None:
        target = _extract_link_target(raw_target)
        if not target or target.startswith(("http://", "https://", "mailto:")):
            return
        rel = md_file.relative_to(repo_root)
        if target.startswith("#"):
            anchor = target[1:].lower()
            if anchor and anchor not in get_slugs(md_file):
                errors.append(f"Broken anchor in {rel}:{lineno}: {target}")
            return

        path_part, _, anchor = target.partition("#")
        resolved = (md_file.parent / path_part).resolve()
        if not resolved.exists():
            errors.append(f"Broken relative link in {rel}:{lineno}: {target}")
            return
        if skill_dir in md_file.parents and skill_dir not in (resolved, *resolved.parents):
            errors.append(f"Skill-internal link escapes skill directory in {rel}:{lineno}: {target}")
            return
        if anchor and resolved.is_file() and resolved.suffix.lower() == ".md":
            if anchor.lower() not in get_slugs(resolved):
                errors.append(f"Broken anchor in {rel}:{lineno}: {target}")

    for md_file in md_files:
        if ".git" in md_file.parts:
            continue
        stripped_lines = _strip_code_from_markdown(md_file.read_text(encoding="utf-8"))
        ref_defs: dict[str, tuple[int, str]] = {}
        for lineno, line in stripped_lines:
            ref_m = REF_DEF_PATTERN.match(line)
            if ref_m:
                ref_id = ref_m.group(1).strip().lower()
                ref_defs[ref_id] = (lineno, ref_m.group(2).strip())

        for lineno, line in stripped_lines:
            if REF_DEF_PATTERN.match(line):
                continue
            for m in INLINE_LINK_PATTERN.finditer(line):
                check_target(md_file, lineno, m.group(2))
            for m in REF_USE_PATTERN.finditer(line):
                ref_id = (m.group(2) or m.group(1)).strip().lower()
                rel = md_file.relative_to(repo_root)
                if ref_id not in ref_defs:
                    errors.append(f"Undefined reference link in {rel}:{lineno}: [{ref_id}]")
                else:
                    _, raw_dest = ref_defs[ref_id]
                    check_target(md_file, lineno, raw_dest)

        for _, (lineno, raw_dest) in ref_defs.items():
            check_target(md_file, lineno, raw_dest)


def validate_hygiene(repo_root: Path, errors: list[str]) -> None:
    text_exts = {".md", ".py", ".yml", ".yaml", ".json", ".txt"}
    for path in sorted(repo_root.rglob("*")):
        if not path.is_file() or ".git" in path.parts:
            continue
        if path.suffix.lower() not in text_exts and path.name not in {"LICENSE", ".gitignore"}:
            continue
        rel = path.relative_to(repo_root)
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            for label, pattern, is_secret in HYGIENE_PATTERNS:
                match = pattern.search(line)
                if match:
                    if is_secret:
                        errors.append(f"Hygiene issue ({label}) in {rel}:{lineno} [REDACTED]")
                    else:
                        errors.append(f"Hygiene issue ({label}) in {rel}:{lineno}: {match.group(0)!r}")


def validate_repo(repo_root: Path = REPO_ROOT, skill_name: str = SKILL_NAME) -> list[str]:
    skill_dir = (repo_root / "skills" / skill_name).resolve()
    errors: list[str] = []
    validate_skill_md(repo_root.resolve(), skill_dir, errors)
    validate_markdown_links(repo_root.resolve(), skill_dir, errors)
    validate_hygiene(repo_root.resolve(), errors)
    return [_redact_secrets(err) for err in errors]


def main() -> int:
    errors = validate_repo(REPO_ROOT, SKILL_NAME)
    if errors:
        print("VALIDATION FAILED:")
        for err in errors:
            print(f"  - {err}")
        return 1

    skill_dir = REPO_ROOT / "skills" / SKILL_NAME
    skill_lines = len((skill_dir / "SKILL.md").read_text(encoding="utf-8").splitlines())
    ref_count = len(list((skill_dir / "references").glob("*.md")))
    print(f"VALIDATION PASSED: SKILL.md ({skill_lines} lines), {ref_count} reference manuals, 0 errors.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
