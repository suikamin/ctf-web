#!/usr/bin/env python3
"""Scan top-level directories for index.html and append missing links to root index.html."""

from __future__ import annotations

import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INDEX_PATH = ROOT / "index.html"
IGNORED_DIRS = {".git", ".github", "node_modules"}
GENERIC_TITLES = {"", "document", "untitled", "index", "slides"}


def extract_linked_dirs(index_html: str) -> set[str]:
    """Return top-level directory names already linked from root index.html."""
    linked: set[str] = set()
    for href in re.findall(r'href=["\']([^"\']+)["\']', index_html):
        cleaned = href.strip()
        if not cleaned.startswith("./"):
            continue
        rel = cleaned[2:].lstrip("/")
        if not rel:
            continue
        top_dir = rel.split("/", 1)[0]
        if top_dir and top_dir not in {"styles.css", "index.html"}:
            linked.add(top_dir)
    return linked


def extract_title(target_html: Path, dir_name: str) -> str:
    """Extract a readable title from <title> or fall back to formatted directory name."""
    try:
        content = target_html.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        content = ""
    match = re.search(r"<title[^>]*>(.*?)</title>", content, flags=re.IGNORECASE | re.DOTALL)
    if match:
        raw_title = re.sub(r"\s+", " ", html.unescape(match.group(1))).strip()
        if raw_title.lower() not in GENERIC_TITLES:
            return raw_title
    return dir_name.replace("_", " ").replace("-", " ").strip().title() or dir_name


def build_step_item(step_num: int, dir_name: str, title: str) -> str:
    """Build a single <li class="step-item"> entry matching index.html markup."""
    safe_dir = html.escape(dir_name, quote=True)
    safe_title = html.escape(title, quote=False)
    return (
        f'          <li class="step-item flex items-center gap-3">\n'
        f'            <span\n'
        f'              aria-hidden="true"\n'
        f'              class="step-badge relative z-10 inline-flex shrink-0 items-center justify-center rounded-full font-mono text-sm font-bold"\n'
        f'            >\n'
        f'              {step_num}\n'
        f'            </span>\n'
        f'            <a\n'
        f'              href="./{safe_dir}/index.html"\n'
        f'              class="doc-link-btn flex flex-1 items-center justify-between gap-4 rounded-xl px-4 py-3"\n'
        f'            >\n'
        f'              <span class="doc-link-title min-w-0 truncate text-base font-bold">{safe_title}</span>\n'
        f'              <span class="shrink-0 font-mono text-xs font-semibold theme-text-muted">\n'
        f'                Open <span aria-hidden="true">→</span>\n'
        f'              </span>\n'
        f'            </a>\n'
        f'          </li>'
    )


def update_index(root: Path = ROOT) -> list[str]:
    """Update root/index.html with links to any unlinked top-level <dir>/index.html."""
    index_path = root / "index.html"
    if not index_path.is_file():
        raise FileNotFoundError(f"Root index.html not found at {index_path}")

    index_html = index_path.read_text(encoding="utf-8")
    linked_dirs = extract_linked_dirs(index_html)

    candidates = sorted(
        p.name
        for p in root.iterdir()
        if p.is_dir()
        and p.name not in IGNORED_DIRS
        and not p.name.startswith(".")
        and p.name not in linked_dirs
        and (p / "index.html").is_file()
    )

    if not candidates:
        return []

    existing_count = len(re.findall(r'<li\s+class="step-item\b', index_html))
    new_items = []
    for offset, dir_name in enumerate(candidates, start=1):
        step_num = existing_count + offset
        title = extract_title(root / dir_name / "index.html", dir_name)
        new_items.append(build_step_item(step_num, dir_name, title))

    ol_close_pattern = re.compile(
        r'(<section\s+id="documents"[^>]*>.*?<ol[^>]*>.*?)(</ol>)',
        flags=re.DOTALL,
    )
    if not ol_close_pattern.search(index_html):
        raise RuntimeError('Could not locate <ol> inside <section id="documents"> in index.html')

    insertion = "\n\n" + "\n\n".join(new_items) + "\n        "
    updated_html = ol_close_pattern.sub(rf"\1{insertion}\2", index_html, count=1)

    total_steps = existing_count + len(candidates)
    updated_html = re.sub(
        r"(STEP\s+1\s*(?:→|->)\s*)\d+",
        rf"\g<1>{total_steps}",
        updated_html,
        count=1,
    )

    index_path.write_text(updated_html, encoding="utf-8")
    return candidates


def main() -> int:
    added = update_index()
    if added:
        print(f"Added links for: {', '.join(added)}")
    else:
        print("No new directories with index.html found.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
