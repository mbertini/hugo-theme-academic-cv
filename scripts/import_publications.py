#!/usr/bin/env python3
"""Generate HugoBlox publication pages from the project's BibTeX sources."""

from __future__ import annotations

import argparse
import re
import shutil
from pathlib import Path
from typing import Any

try:
    import bibtexparser
    from bibtexparser.bibdatabase import BibDatabase
    from bibtexparser.bwriter import BibTexWriter
    import yaml
except ImportError as error:
    raise SystemExit(
        "Missing publication-import dependencies. Run: python3 -m pip install -r scripts/requirements.txt"
    ) from error


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_BIB_DIR = ROOT / "sources" / "bib"
DEFAULT_OUT_DIR = ROOT / "_generated" / "publications"
MONTHS = {
    "jan": "01", "feb": "02", "mar": "03", "apr": "04", "may": "05", "jun": "06",
    "jul": "07", "aug": "08", "sep": "09", "oct": "10", "nov": "11", "dec": "12",
}
PUBLICATION_TYPES = {
    "article": "article-journal",
    "inproceedings": "paper-conference",
    "conference": "paper-conference",
    "incollection": "chapter",
    "inbook": "chapter",
    "book": "book",
    "phdthesis": "thesis",
    "mastersthesis": "thesis",
    "techreport": "report",
}
DEFAULT_OWNER_LAST = "Bertini"
DEFAULT_OWNER_FIRST_PREFIXES = {"marco", "m"}
LATEX_LIGATURES = {
    r"\ae": "æ", r"\AE": "Æ", r"\oe": "œ", r"\OE": "Œ", r"\aa": "å", r"\AA": "Å",
    r"\ss": "ß", r"\o": "ø", r"\O": "Ø", r"\l": "ł", r"\L": "Ł",
}
LATEX_ACCENTS = {
    "`": {"a": "à", "e": "è", "i": "ì", "o": "ò", "u": "ù", "A": "À", "E": "È", "I": "Ì", "O": "Ò", "U": "Ù"},
    "'": {"a": "á", "e": "é", "i": "í", "o": "ó", "u": "ú", "y": "ý", "A": "Á", "E": "É", "I": "Í", "O": "Ó", "U": "Ú", "Y": "Ý"},
    '"': {"a": "ä", "e": "ë", "i": "ï", "o": "ö", "u": "ü", "y": "ÿ", "A": "Ä", "E": "Ë", "I": "Ï", "O": "Ö", "U": "Ü", "Y": "Ÿ"},
    "^": {"a": "â", "e": "ê", "i": "î", "o": "ô", "u": "û", "A": "Â", "E": "Ê", "I": "Î", "O": "Ô", "U": "Û"},
    "~": {"a": "ã", "n": "ñ", "o": "õ", "A": "Ã", "N": "Ñ", "O": "Õ"},
    "c": {"c": "ç", "C": "Ç"}, "k": {"a": "ą", "e": "ę", "A": "Ą", "E": "Ę"},
    "H": {"o": "ő", "u": "ű", "O": "Ő", "U": "Ű"},
    "u": {"a": "ă", "e": "ĕ", "i": "ĭ", "o": "ŏ", "u": "ŭ", "A": "Ă", "E": "Ĕ", "I": "Ĭ", "O": "Ŏ", "U": "Ŭ"},
    "v": {"c": "č", "s": "š", "z": "ž", "n": "ň", "r": "ř", "C": "Č", "S": "Š", "Z": "Ž", "N": "Ň", "R": "Ř"},
    "=": {"a": "ā", "e": "ē", "i": "ī", "o": "ō", "u": "ū", "A": "Ā", "E": "Ē", "I": "Ī", "O": "Ō", "U": "Ū"},
    ".": {"z": "ż", "Z": "Ż"}, "r": {"a": "å", "u": "ů", "A": "Å", "U": "Ů"},
    "d": {"t": "ṭ", "d": "ḍ", "s": "ṣ", "n": "ṇ", "r": "ṛ", "l": "ḷ", "T": "Ṭ", "D": "Ḍ", "S": "Ṣ", "N": "Ṇ", "R": "Ṛ", "L": "Ḷ"},
}


def load_yaml(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if not isinstance(data, dict):
        raise ValueError(f"Expected a YAML mapping in {path}")
    return data


def slugify(value: str) -> str:
    value = value.lower().strip()
    return re.sub(r"[^a-z0-9]+", "-", value).strip("-")


def latex_to_unicode(value: str) -> str:
    for latex, unicode_value in LATEX_LIGATURES.items():
        value = value.replace(f"{{{latex}}}", unicode_value).replace(latex, unicode_value)
    pattern = re.compile(r"\{?\\([`'\"^~=.uvHckrdb])\s*\{?([A-Za-z])\}?\}?")
    return pattern.sub(lambda match: LATEX_ACCENTS.get(match.group(1), {}).get(match.group(2), match.group(2)), value)


def parse_date(entry: dict[str, Any]) -> str:
    year_match = re.search(r"\d{4}", str(entry.get("year", "")))
    year = year_match.group(0) if year_match else "1900"
    month_raw = str(entry.get("month", "")).strip().lower()
    month = MONTHS.get(month_raw[:3], "01")
    if re.fullmatch(r"\d{1,2}", month_raw):
        month = f"{int(month_raw):02d}"
    return f"{year}-{month}-01T00:00:00Z"


def normalize_author(name: str, owner_last: str, owner_prefixes: set[str]) -> str:
    name = " ".join(name.split())
    if "," in name:
        last, first = [part.strip() for part in name.split(",", 1)]
    else:
        parts = name.split()
        if len(parts) == 1:
            return parts[0]
        first, last = " ".join(parts[:-1]), parts[-1]
    first_words = first.split()
    if last.lower() == owner_last.lower() and first_words and first_words[0].lower().rstrip(".") in owner_prefixes:
        return "me"
    return f"{first} {last}".strip()


def parse_authors(field: str, owner_last: str, owner_prefixes: set[str]) -> list[str]:
    return [
        author
        for raw in latex_to_unicode(field).split(" and ")
        if (author := normalize_author(raw.strip(), owner_last, owner_prefixes))
    ]


def publication_label(entry: dict[str, Any], entry_type: str) -> str:
    if entry_type == "article":
        label = entry.get("journal", "")
    elif entry_type in {"inproceedings", "conference", "incollection", "inbook"}:
        label = entry.get("booktitle", "")
    elif entry_type == "book":
        label = entry.get("publisher", "")
    elif entry_type in {"phdthesis", "mastersthesis"}:
        label = entry.get("school", entry.get("institution", ""))
    else:
        label = entry.get("howpublished", entry.get("journal", ""))
    return latex_to_unicode(str(label).strip())


def split_tags(value: Any) -> list[str]:
    if isinstance(value, list):
        values = value
    elif value is None:
        values = []
    else:
        values = re.split(r"[,;|]", str(value))
    return [str(tag).strip() for tag in values if str(tag).strip()]


def merge_tags(*values: Any) -> list[str]:
    tags: list[str] = []
    seen: set[str] = set()
    for value in values:
        for tag in split_tags(value):
            if tag.casefold() not in seen:
                seen.add(tag.casefold())
                tags.append(tag)
    return tags


def collect_entries(bib_dir: Path, config: dict[str, Any], overrides: dict[str, Any]) -> list[tuple[dict[str, Any], dict[str, Any], Path]]:
    bib_files = sorted(bib_dir.glob("*.bib"))
    if not bib_files:
        raise ValueError(f"No .bib files found in {bib_dir}")
    file_defaults = config.get("file_defaults", {})
    owner = config.get("owner", {})
    owner_last = str(owner.get("last", DEFAULT_OWNER_LAST))
    owner_prefixes = {str(item).lower().rstrip(".") for item in owner.get("first_prefixes", DEFAULT_OWNER_FIRST_PREFIXES)}
    entries: list[tuple[dict[str, Any], dict[str, Any], Path]] = []
    seen_keys: set[str] = set()
    for bib_file in bib_files:
        with bib_file.open(encoding="utf-8") as source:
            database = bibtexparser.load(source)
        file_default = file_defaults.get(bib_file.stem, {})
        for entry in database.entries:
            key = str(entry.get("ID", "")).strip()
            if not key:
                raise ValueError(f"BibTeX entry without an ID in {bib_file}")
            if key in seen_keys:
                raise ValueError(f"Duplicate BibTeX key {key!r} in {bib_file}")
            seen_keys.add(key)
            custom = overrides.get(key, {})
            if not isinstance(custom, dict):
                raise ValueError(f"Override for {key!r} must be a YAML mapping")
            defaults = dict(file_default) if isinstance(file_default, dict) else {}
            defaults.update(custom)
            defaults["_owner_last"] = owner_last
            defaults["_owner_prefixes"] = owner_prefixes
            entries.append((entry, defaults, bib_file))
    return entries


def output_slug(entry: dict[str, Any], metadata: dict[str, Any]) -> str:
    key = str(entry.get("ID", "")).strip()
    proposed = str(metadata.get("slug", "")).strip() or slugify(key or str(entry.get("title", "publication")))
    slug = slugify(proposed)
    if not slug:
        raise ValueError(f"Could not create a publication slug for {key!r}")
    return slug


def publication_front_matter(entry: dict[str, Any], custom: dict[str, Any]) -> dict[str, Any]:
    entry_type = str(entry.get("ENTRYTYPE", "misc")).lower()
    key = str(entry.get("ID", "")).strip()
    title = latex_to_unicode(str(entry.get("title", "Untitled"))).replace("{", "").replace("}", "").strip()
    date = parse_date(entry)
    publication_name = publication_label(entry, entry_type)
    pub_type = custom.get("publication_type", PUBLICATION_TYPES.get(entry_type, "manuscript"))
    publication_name = str(custom.get("publication", publication_name))
    metadata: dict[str, Any] = {
        "title": title,
        "date": date,
        "publishDate": date,
        "publication_types": [str(pub_type)],
        "publication": publication_name,
        "publication_short": str(custom.get("publication_short", "")),
        "summary": str(custom.get("summary", "")),
        "featured": bool(custom.get("featured", False)),
    }
    authors = parse_authors(
        str(entry.get("author", "")), custom["_owner_last"], custom["_owner_prefixes"]
    )
    if authors:
        metadata["authors"] = authors
    abstract = str(entry.get("abstract", "")).strip()
    if abstract:
        metadata["abstract"] = latex_to_unicode(abstract)
    tags = merge_tags(entry.get("keywords", ""), custom.get("tags", []))
    if tags:
        metadata["tags"] = tags
    for field in ("peer_reviewed", "open_access"):
        if field in custom:
            metadata[field] = bool(custom[field])
    doi = str(entry.get("doi", "")).strip()
    if doi:
        metadata["hugoblox"] = {"ids": {"doi": doi}}
    links = custom.get("links")
    if links is None:
        url = str(entry.get("url", "")).strip()
        links = [{"type": "pdf" if url.lower().split("?", 1)[0].endswith(".pdf") else "source", "url": url}] if url else []
    if links:
        metadata["links"] = links
    return metadata


def clear_default_output(output_dir: Path) -> None:
    expected = DEFAULT_OUT_DIR.resolve()
    if output_dir.resolve() != expected or output_dir.is_symlink():
        raise ValueError(f"Refusing to clean unexpected output directory: {output_dir}")
    output_dir.mkdir(parents=True, exist_ok=True)
    for child in output_dir.iterdir():
        if child.is_symlink() or child.is_file():
            child.unlink()
        elif child.is_dir():
            shutil.rmtree(child)


def write_publication(output_dir: Path, entry: dict[str, Any], custom: dict[str, Any], slug: str) -> None:
    target_dir = output_dir / slug
    target_dir.mkdir(parents=True, exist_ok=True)
    metadata = publication_front_matter(entry, custom)
    front_matter = yaml.safe_dump(metadata, allow_unicode=True, sort_keys=False).strip()
    (target_dir / "index.md").write_text(f"---\n{front_matter}\n---\n", encoding="utf-8")

    database = BibDatabase()
    database.entries = [entry]
    writer = BibTexWriter()
    writer.indent = "  "
    (target_dir / "cite.bib").write_text(writer.write(database), encoding="utf-8")


def resolve_path(path: Path) -> Path:
    return path if path.is_absolute() else ROOT / path


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate HugoBlox publication pages from BibTeX sources.")
    parser.add_argument("--bib-dir", type=Path, default=DEFAULT_BIB_DIR, help="Directory containing .bib sources")
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR, help="Generated output directory")
    parser.add_argument("--config", type=Path, default=ROOT / "scripts" / "import_publications.yaml")
    parser.add_argument("--overrides", type=Path, default=ROOT / "sources" / "publication_overrides.yaml")
    args = parser.parse_args()
    bib_dir = resolve_path(args.bib_dir)
    output_dir = resolve_path(args.out_dir)
    config = load_yaml(resolve_path(args.config))
    override_data = load_yaml(resolve_path(args.overrides)).get("overrides", {})
    if not isinstance(override_data, dict):
        raise SystemExit("The overrides YAML must contain an 'overrides' mapping")

    try:
        entries = collect_entries(bib_dir, config, override_data)
        planned: list[tuple[dict[str, Any], dict[str, Any], str]] = []
        slug_keys: dict[str, str] = {}
        for entry, custom, _source in entries:
            slug = output_slug(entry, custom)
            key = str(entry["ID"])
            if slug in slug_keys:
                raise ValueError(
                    f"Slug collision: BibTeX keys {slug_keys[slug]!r} and {key!r} both map to {slug!r}; "
                    "set a unique slug in sources/publication_overrides.yaml"
                )
            slug_keys[slug] = key
            planned.append((entry, custom, slug))

        if output_dir == DEFAULT_OUT_DIR.resolve():
            clear_default_output(output_dir)
        else:
            if output_dir.exists() and any(output_dir.iterdir()):
                raise ValueError(f"Custom output directory must be empty: {output_dir}")
            output_dir.mkdir(parents=True, exist_ok=True)
        for entry, custom, slug in planned:
            write_publication(output_dir, entry, custom, slug)
    except (OSError, ValueError, yaml.YAMLError) as error:
        raise SystemExit(str(error)) from error
    print(f"Generated {len(planned)} publication pages in {output_dir}")


if __name__ == "__main__":
    main()