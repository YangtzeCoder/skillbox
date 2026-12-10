#!/usr/bin/env python3
"""Generate 00_INDEX.md for review-first confirmation drafts."""

from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path
import re
import sys

IGNORED_FILES = {"00_index.md", "readme.md"}
PENDING_STATUS = "待确认"
EXECUTED_STATUS = "已执行"
OTHER_STATUS = "其它"
PRIMARY_STATUSES = (PENDING_STATUS, EXECUTED_STATUS)
UNLABELED_STATUS = "未标注"

TIMESTAMP_PATTERNS = (
    # YYYYMMDD-HHMM-NN (same-minute sequence)
    (
        re.compile(
            r"^(?P<y>\d{4})(?P<m>\d{2})(?P<d>\d{2})-(?P<H>\d{2})(?P<M>\d{2})-(?P<seq>\d{2})(?=$|[\s_-])"
        ),
        lambda m: (
            f"{m['y']}-{m['m']}-{m['d']} {m['H']}:{m['M']}",
            int(f"{m['y']}{m['m']}{m['d']}"),
            1,
            int(f"{m['H']}{m['M']}00"),
            int(m["seq"]),
        ),
    ),
    # YYYYMMDD-HHMMSS
    (
        re.compile(
            r"^(?P<y>\d{4})(?P<m>\d{2})(?P<d>\d{2})-(?P<H>\d{2})(?P<M>\d{2})(?P<S>\d{2})(?=$|[\s_-])"
        ),
        lambda m: (
            f"{m['y']}-{m['m']}-{m['d']} {m['H']}:{m['M']}",
            int(f"{m['y']}{m['m']}{m['d']}"),
            1,
            int(f"{m['H']}{m['M']}{m['S']}"),
            1,
        ),
    ),
    # YYYYMMDD-HHMM
    (
        re.compile(
            r"^(?P<y>\d{4})(?P<m>\d{2})(?P<d>\d{2})-(?P<H>\d{2})(?P<M>\d{2})(?=$|[\s_-])"
        ),
        lambda m: (
            f"{m['y']}-{m['m']}-{m['d']} {m['H']}:{m['M']}",
            int(f"{m['y']}{m['m']}{m['d']}"),
            1,
            int(f"{m['H']}{m['M']}00"),
            1,
        ),
    ),
    # YYYYMMDD (legacy daily format)
    (
        re.compile(r"^(?P<y>\d{4})(?P<m>\d{2})(?P<d>\d{2})(?=$|[\s_-])"),
        lambda m: (
            f"{m['y']}-{m['m']}-{m['d']}",
            int(f"{m['y']}{m['m']}{m['d']}"),
            0,
            0,
            0,
        ),
    ),
)

FRONT_MATTER_KV = re.compile(r"^\s*([^:\s：]+)\s*[:：]\s*(.*?)\s*$")
DATE_VALUE_RE = re.compile(r"^(?P<y>\d{4})[-/]?(?P<m>\d{2})[-/]?(?P<d>\d{2})$")
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")
H1_RE = re.compile(r"^#\s+(.+?)\s*$")
STEM_PREFIX_RE = re.compile(
    r"^\d{8}(?:-\d{4}(?:-\d{2})?|-\d{6})?(?:[\s_-]+)?"
)


def configure_stdio() -> None:
    """Use UTF-8 for stdout/stderr when supported to avoid Windows encoding errors."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def strip_quotes(value: str) -> str:
    """Remove matching single or double quotes around a scalar value."""
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        return value[1:-1].strip()
    return value


def parse_front_matter(lines: list[str]) -> tuple[dict[str, str], int]:
    """Extract key/value metadata from leading YAML front matter and return body start index."""
    if not lines or lines[0].strip() != "---":
        return {}, 0

    meta: dict[str, str] = {}
    for idx in range(1, len(lines)):
        stripped = lines[idx].strip()
        if stripped in ("---", "..."):
            return meta, idx + 1
        match = FRONT_MATTER_KV.match(lines[idx])
        if match:
            key = match.group(1).strip()
            meta[key] = strip_quotes(match.group(2))
    return {}, 0


def extract_title(lines: list[str], body_start: int, stem: str) -> str:
    """Extract the draft title from the first H1 heading outside code fences, or fallback to filename."""
    fence_char: str | None = None
    fence_len = 0

    for line in lines[body_start:]:
        fence_match = FENCE_RE.match(line)
        if fence_match:
            marker = fence_match.group(1)
            if fence_char is None:
                fence_char = marker[0]
                fence_len = len(marker)
            elif marker[0] == fence_char and len(marker) >= fence_len:
                fence_char = None
                fence_len = 0
            continue

        if fence_char is not None:
            continue

        h1_match = H1_RE.match(line)
        if h1_match:
            title = re.sub(r"\s+#+\s*$", "", h1_match.group(1)).strip()
            title = re.sub(r"(?:——|--)\s*修改确认稿\s*$", "", title).strip()
            if title:
                return title

    cleaned = STEM_PREFIX_RE.sub("", stem)
    cleaned = re.sub(r"_确认稿$", "", cleaned).strip()
    return cleaned or stem


def parse_time_and_sort_key(
    path: Path, front_matter_date: str, mtime_ns: int
) -> tuple[str, tuple[int, int, int, int, int, str]]:
    """Resolve display timestamp and descending sort key for a draft file."""
    stem = path.stem
    for pattern, builder in TIMESTAMP_PATTERNS:
        match = pattern.match(stem)
        if match:
            display_time, date_int, has_time, time_int, seq_int = builder(match)
            return display_time, (date_int, has_time, time_int, seq_int, mtime_ns, path.name)

    date_match = DATE_VALUE_RE.match(front_matter_date.strip())
    if date_match:
        y, m, d = date_match["y"], date_match["m"], date_match["d"]
        return (
            f"{y}-{m}-{d}",
            (int(f"{y}{m}{d}"), 0, 0, 0, mtime_ns, path.name),
        )

    dt = datetime.fromtimestamp(mtime_ns / 1_000_000_000)
    return (
        dt.strftime("%Y-%m-%d %H:%M"),
        (int(dt.strftime("%Y%m%d")), 1, int(dt.strftime("%H%M%S")), 0, mtime_ns, path.name),
    )


def escape_markdown_text(text: str) -> str:
    """Escape characters that would break Markdown table cells or link labels."""
    text = re.sub(r"[\r\n\t]+", " ", text).strip()
    return (
        text.replace("\\", "\\\\")
        .replace("|", "\\|")
        .replace("[", "\\[")
        .replace("]", "\\]")
    )


def encode_link_target(filename: str) -> str:
    """Encode angle brackets so <./filename> remains valid even with spaces or brackets."""
    return filename.replace("<", "%3C").replace(">", "%3E")


def collect_entries(review_dir: Path) -> dict[str, list[dict[str, object]]]:
    """Scan direct Markdown drafts in review_dir and group them by status."""
    groups: dict[str, list[dict[str, object]]] = {
        PENDING_STATUS: [],
        EXECUTED_STATUS: [],
        OTHER_STATUS: [],
    }

    for entry in review_dir.iterdir():
        if not entry.is_file():
            continue
        if entry.suffix.lower() != ".md":
            continue
        if entry.name.lower() in IGNORED_FILES:
            continue

        content = entry.read_text(encoding="utf-8-sig", errors="replace")
        lines = content.splitlines()
        meta, body_start = parse_front_matter(lines)

        raw_status = meta.get("状态", "").strip()
        status_label = raw_status if raw_status else UNLABELED_STATUS
        group_key = raw_status if raw_status in PRIMARY_STATUSES else OTHER_STATUS

        title = extract_title(lines, body_start, entry.stem)
        mtime_ns = entry.stat().st_mtime_ns
        display_time, sort_key = parse_time_and_sort_key(
            entry, meta.get("日期", ""), mtime_ns
        )

        groups[group_key].append(
            {
                "time": display_time,
                "status": status_label,
                "title": title,
                "filename": entry.name,
                "sort_key": sort_key,
            }
        )

    for entries in groups.values():
        entries.sort(key=lambda item: item["sort_key"], reverse=True)

    return groups


def append_status_table(lines: list[str], items: list[dict[str, object]]) -> None:
    """Append a Markdown table of draft entries for a status section."""
    lines.extend(["| 时间 | 确认稿 |", "| --- | --- |"])
    for item in items:
        link = f"[{escape_markdown_text(str(item['title']))}](<./{encode_link_target(str(item['filename']))}>)"
        lines.append(f"| {item['time']} | {link} |")


def render_index(groups: dict[str, list[dict[str, object]]]) -> str:
    """Render the grouped Markdown content for 00_INDEX.md."""
    lines = [
        "# 修改确认稿索引",
        "",
        "> 按状态分段（待确认置顶），各分段内按时间倒序排列（最新在最前）。由脚本自动生成。",
        "",
        f"## {PENDING_STATUS}",
        "",
    ]

    pending = groups[PENDING_STATUS]
    if pending:
        append_status_table(lines, pending)
    else:
        lines.append("暂无待确认的修改确认稿。")

    executed = groups[EXECUTED_STATUS]
    if executed:
        lines.extend(["", f"## {EXECUTED_STATUS}", ""])
        append_status_table(lines, executed)

    others = groups[OTHER_STATUS]
    if others:
        lines.extend(["", f"## {OTHER_STATUS}", "", "| 时间 | 状态 | 确认稿 |", "| --- | --- | --- |"])
        for item in others:
            status_cell = escape_markdown_text(str(item["status"]))
            link = f"[{escape_markdown_text(str(item['title']))}](<./{encode_link_target(str(item['filename']))}>)"
            lines.append(f"| {item['time']} | {status_cell} | {link} |")

    lines.append("")
    return "\n".join(lines)


def main() -> int:
    configure_stdio()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dir",
        required=True,
        help="Directory containing review-first Markdown drafts",
    )
    args = parser.parse_args()

    review_dir = Path(args.dir).resolve()
    if not review_dir.exists() or not review_dir.is_dir():
        parser.error(f"review directory does not exist or is not a directory: {review_dir}")

    groups = collect_entries(review_dir)
    index_path = review_dir / "00_INDEX.md"
    index_path.write_text(render_index(groups), encoding="utf-8", newline="\n")
    print(index_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
