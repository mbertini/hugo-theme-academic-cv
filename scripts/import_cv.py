#!/usr/bin/env python3
"""Convert a reviewed public Word CV into Markdown for the Hugo site."""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any

import yaml


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = ROOT / "sources" / "cv" / "cv_en.docx"
DEFAULT_DRAFT = ROOT / "sources" / "cv" / "cv_en.md"
DEFAULT_TARGET = ROOT / "content" / "cv" / "index.md"
DEFAULT_MEDIA = ROOT / "static" / "cv-media"
CONFIG = ROOT / "sources" / "cv" / "import.yaml"


def load_config() -> dict[str, Any]:
    data = yaml.safe_load(CONFIG.read_text(encoding="utf-8")) or {}
    if not isinstance(data, dict):
        raise SystemExit(f"Expected a YAML mapping in {CONFIG}")
    return data


def filter_markdown(markdown: str, drop_headings: list[str], drop_lines: list[str]) -> str:
    dropped = {" ".join(str(heading).casefold().split()) for heading in drop_headings}
    omit_lines = [str(fragment).casefold() for fragment in drop_lines if str(fragment)]
    kept: list[str] = []
    skipped_level: int | None = None
    for line in markdown.splitlines():
        heading = re.match(r"^(#{1,6})\s+(.+?)\s*#*\s*$", line)
        if heading:
            level = len(heading.group(1))
            if skipped_level is not None and level <= skipped_level:
                skipped_level = None
            title = " ".join(heading.group(2).casefold().split())
            if title in dropped:
                skipped_level = level
                continue
        if skipped_level is not None:
            continue
        if any(fragment in line.casefold() for fragment in omit_lines):
            continue
        kept.append(line)
    return "\n".join(kept).strip() + "\n"


def rewrite_media_paths(markdown: str) -> str:
    markdown = re.sub(r"(!?\[[^\]]*\]\()media/", r"\1../cv-media/media/", markdown)
    return re.sub(r"(<)media/", r"\1../cv-media/media/", markdown)


def replace_body(target: Path, body: str) -> None:
    original = target.read_text(encoding="utf-8")
    if not original.startswith("---\n"):
        raise SystemExit(f"Target page has no YAML front matter: {target}")
    end = original.find("\n---\n", 4)
    if end == -1:
        raise SystemExit(f"Could not find the closing front-matter delimiter in {target}")
    target.write_text(original[: end + 5] + "\n" + body, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Convert a public DOCX CV to a reviewable Markdown draft.")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_DRAFT, help="Review draft destination")
    parser.add_argument("--target", type=Path, default=DEFAULT_TARGET, help="Hugo CV page updated by --apply")
    parser.add_argument("--media-dir", type=Path, default=DEFAULT_MEDIA)
    parser.add_argument("--apply", action="store_true", help="Replace the target page body after conversion")
    args = parser.parse_args()
    input_path = args.input if args.input.is_absolute() else ROOT / args.input
    output_path = args.output if args.output.is_absolute() else ROOT / args.output
    target_path = args.target if args.target.is_absolute() else ROOT / args.target
    media_path = args.media_dir if args.media_dir.is_absolute() else ROOT / args.media_dir

    if args.apply:
        if not output_path.is_file():
            raise SystemExit(f"Reviewed Markdown draft not found: {output_path}. Run make cv first.")
        replace_body(target_path, output_path.read_text(encoding="utf-8"))
        print(f"Applied the reviewed draft to {target_path}; front matter was retained.")
        return

    if not input_path.is_file():
        raise SystemExit(f"Word CV not found: {input_path}. Add a public English DOCX there first.")
    if shutil.which("pandoc") is None:
        raise SystemExit("Pandoc is required; install it with: brew install pandoc")

    config = load_config()
    with tempfile.TemporaryDirectory(prefix="cv-import-", dir=ROOT) as temporary:
        work_dir = Path(temporary)
        command = [
            "pandoc", str(input_path), "--from", "docx", "--to", "gfm", "--wrap=none",
            "--extract-media=media", "--output", "converted.md",
        ]
        subprocess.run(command, cwd=work_dir, check=True)
        markdown = (work_dir / "converted.md").read_text(encoding="utf-8")
        markdown = filter_markdown(markdown, config.get("drop_headings", []), config.get("drop_lines", []))
        markdown = rewrite_media_paths(markdown)

        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(markdown, encoding="utf-8")
        extracted_media = work_dir / "media"
        if extracted_media.exists():
            shutil.copytree(extracted_media, media_path / "media", dirs_exist_ok=True)

    print(f"Review the converted CV at {output_path} before applying it to the site.")
    print("Check the draft manually for personal data and publication lists before publishing.")


if __name__ == "__main__":
    main()